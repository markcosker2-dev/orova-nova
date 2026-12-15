"""Dashboard "Today" snapshot (4 Dec 2026): read-only, projections of existing
owners, and "unknown" (None) instead of a false zero when a part can't be read."""
import asyncio
import json
import sqlite3
from datetime import datetime, timedelta, timezone

import pytest

from app.core import dashboard_today, event_log, hardening
from app.core.database import DatabaseManager


@pytest.fixture
def db(monkeypatch):
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE leads (id INTEGER PRIMARY KEY, business TEXT, status TEXT, "
                 "client_id INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")

    async def query(sql, params=(), fetchone=False, fetchall=False):
        cur = conn.execute(sql, params or ())
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
        conn.commit()
        return {"status": "ok"}

    monkeypatch.setattr(DatabaseManager, "query", query)
    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: False)
    for var in ("OUTREACH_AUTOPILOT", "REPLIES_AUTOPILOT", "CALLS_AUTOPILOT", "ZERO_BUDGET_MODE"):
        monkeypatch.delenv(var, raising=False)
    asyncio.run(event_log.ensure_events_table())
    yield conn
    conn.close()


def _dm(conn, kind, handle, days_ago=0):
    ts = (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("INSERT INTO events (ts, prospect_id, agent, event_type, payload) "
                 "VALUES (?, 0, 'desk', ?, ?)", (ts, kind, json.dumps({"handle": handle})))
    conn.commit()


def test_snapshot_counts_and_stuck_leads(db):
    db.executemany("INSERT INTO leads (business, status) VALUES (?, ?)",
                   [("A", "Recovery Hold"), ("B", "Recovery Hold"), ("C", "Calling"),
                    ("D", "Call Outcome Unknown"), ("E", "")])
    db.execute("INSERT INTO leads (business, status, client_id) VALUES ('X', 'Calling', 3)")
    _dm(db, "dm_sent", "acmehvac", 4)
    _dm(db, "dm_reply", "acmehvac", 1)
    db.commit()

    snap = asyncio.run(dashboard_today.snapshot())
    leads = snap["leads"]
    assert leads["by_status"] == {"Recovery Hold": 2, "Calling": 1, "Call Outcome Unknown": 1, "New": 1}
    assert {r["business"] for r in leads["stuck"]} == {"C", "D"}  # client 3 is not OROVA's
    assert snap["dms"]["cap"] == 5
    assert snap["dms"]["week"] == {"dm_sent": 1, "dm_reply": 1}
    s = snap["safety"]
    assert s["zero_budget"] and not s["kill_switch"]
    assert not (s["email_autopilot"] or s["reply_autopilot"] or s["calls_autopilot"])


def test_unreadable_parts_are_none_not_zero(monkeypatch):
    async def broken(*a, **k):
        raise sqlite3.OperationalError("no such table")
    monkeypatch.setattr(DatabaseManager, "query", broken)
    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: True)
    snap = asyncio.run(dashboard_today.snapshot())
    assert snap["leads"] is None
    assert snap["dms"] is None
    assert snap["safety"]["kill_switch"] is True


def test_offers_come_from_knowledge_facts():
    facts = json.loads(dashboard_today._FACTS_PATH.read_text(encoding="utf-8"))["pricing"]
    offers = dashboard_today.offers()
    assert f"${facts['founding_client_offer']['fee_monthly_usd']:,}" in offers[0]["price"]


def test_never_miss_a_job_is_hidden_while_paused():
    # Paused 2026-12-15 (Mark): the dashboard shows Line 1 only.
    facts = json.loads(dashboard_today._FACTS_PATH.read_text(encoding="utf-8"))["pricing"]
    assert facts["never_miss_a_job"]["active"] is False
    offers = dashboard_today.offers()
    assert len(offers) == 1
    assert all("Never-Miss-A-Job" not in o["name"] for o in offers)


def test_never_miss_a_job_shows_when_switched_back_on(tmp_path):
    facts = json.loads(dashboard_today._FACTS_PATH.read_text(encoding="utf-8"))
    facts["pricing"]["never_miss_a_job"]["active"] = True
    path = tmp_path / "company.json"
    path.write_text(json.dumps(facts), encoding="utf-8")
    offers = dashboard_today.offers(path)
    assert len(offers) == 2
    nmaj = facts["pricing"]["never_miss_a_job"]
    for plan in ("starter", "growth", "pro"):
        assert f"${nmaj[plan]['monthly_usd']:,}" in offers[1]["price"]
    assert f"${nmaj['founding_offer']['monthly_usd']:,}" in offers[1]["detail"]


def test_offers_missing_file_is_none(tmp_path):
    assert dashboard_today.offers(tmp_path / "missing.json") is None


def test_route_is_registered_behind_the_dashboard_key():
    from app.core.hermesclaw_endpoints import router
    route = next(r for r in router.routes if r.path == "/api/dashboard/today")
    assert route.methods == {"GET"}
    assert router.dependencies  # the router-wide API-key dependency
