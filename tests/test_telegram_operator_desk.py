"""Telegram operator desk (4 Dec 2026): hand-sent DM log, /kill + /resume,
and the morning brief in Mark's own time zone. Nothing here sends anything
outward; these tests pin that the commands only record and report."""
import asyncio
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import pytest

from app.core import event_log, hardening
from app.core.database import DatabaseManager


@pytest.fixture
def db(monkeypatch):
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    async def query(sql, params=(), fetchone=False, fetchall=False):
        cur = conn.execute(sql, params)
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
        conn.commit()
        return {"status": "ok", "rows_affected": cur.rowcount}

    monkeypatch.setattr(DatabaseManager, "query", query)
    asyncio.run(event_log.ensure_events_table())
    yield conn
    conn.close()


def _run(text):
    return asyncio.run(event_log.handle_dm_command(text))


def _insert(conn, event_type, handle, days_ago):
    ts = (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("INSERT INTO events (ts, prospect_id, agent, event_type, payload) VALUES (?, 0, 'desk', ?, ?)",
                 (ts, event_type, json.dumps({"handle": handle})))
    conn.commit()


def test_non_dm_text_passes_through(db):
    assert _run("hello there") is None
    assert _run("/outcome 12 held") is None


def test_dm_logs_and_counts(db):
    assert "Today: 1 of 5" in _run("/dm @SeattleHVAC first touch")
    assert "Today: 2 of 5" in _run("/dm other_co")
    rows = asyncio.run(event_log.aget_events(event_type="dm_sent"))
    assert {json.loads(r["payload"])["handle"] for r in rows} == {"seattlehvac", "other_co"}


def test_over_cap_warns(db):
    for i in range(5):
        _run(f"/dm @shop{i}")
    assert "over your 5-a-day limit" in _run("/dm @shop5")


def test_bad_handle_logs_nothing(db):
    assert "doesn't look like a handle" in _run("/dm @bad!handle")
    assert asyncio.run(event_log.aget_events(event_type="dm_sent")) == []


def test_usage_without_handle(db):
    assert "/dm @handle" in _run("/dm")


def test_followup_due_after_three_days_and_cleared_by_reply(db):
    _insert(db, "dm_sent", "oldshop", 4)
    _insert(db, "dm_sent", "freshshop", 1)
    st = asyncio.run(event_log.dm_status())
    assert st["followups_due"] == ["oldshop"]
    assert "Logged reply from @oldshop" in _run("/reply @oldshop wants numbers")
    assert asyncio.run(event_log.dm_status())["followups_due"] == []


def test_decline_is_final(db):
    _insert(db, "dm_sent", "noshop", 5)
    assert "said no" in _run("/reply @noshop stop not interested")
    st = asyncio.run(event_log.dm_status())
    assert st["followups_due"] == []
    assert "already said no" in _run("/dm @noshop")


def test_second_followup_warns(db):
    _insert(db, "dm_sent", "pushy", 8)
    _insert(db, "dm_sent", "pushy", 4)
    assert "One follow-up is the limit" in _run("/dm @pushy")


def test_dms_summary(db):
    _insert(db, "dm_sent", "a", 0)
    out = _run("/dms")
    assert "DMs today: 1 of 5" in out


def test_unreadable_log_says_unknown(monkeypatch):
    async def broken(*a, **k):
        raise RuntimeError("db down")
    monkeypatch.setattr(DatabaseManager, "query", broken)
    assert "unknown" in _run("/dms")


# ── kill switch over Telegram ────────────────────────────────────────────────

@pytest.fixture
def switch(monkeypatch):
    state = {"on": False}
    monkeypatch.delenv("OROVA_KILL_SWITCH", raising=False)
    monkeypatch.setattr(hardening, "set_kill_switch", lambda v: state.__setitem__("on", v))
    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: state["on"])
    monkeypatch.setenv("ADMIN_CHAT_ID", "42")
    return state


def _route(text):
    from app.core.router import Router
    return asyncio.run(Router().route(text, chat_id=42))


def test_kill_then_resume_needs_yes(switch):
    assert "Kill switch ON" in _route("/kill")
    assert switch["on"] is True
    assert "/resume yes" in _route("/resume")
    assert switch["on"] is True  # bare /resume only explains
    assert "Kill switch off" in _route("/resume yes")
    assert switch["on"] is False


def test_resume_cannot_override_render_env(switch, monkeypatch):
    switch["on"] = True
    monkeypatch.setenv("OROVA_KILL_SWITCH", "1")
    assert "set in Render" in _route("/resume yes")
    assert switch["on"] is True


def test_kill_requires_operator_chat(switch):
    from app.core.router import Router
    assert asyncio.run(Router().route("/kill", chat_id=999)) == "Admin access required."
    assert switch["on"] is False


# ── morning brief ────────────────────────────────────────────────────────────

def test_brief_lists_todos_and_safety(db, switch):
    _insert(db, "dm_sent", "dueshop", 4)
    _insert(db, "dm_sent", "y1", 1)
    with patch.object(DatabaseManager, "aget_metrics",
                      AsyncMock(return_value={"leads_found": 384, "replies_received": 0,
                                              "meetings_booked": 0})):
        from app.core.nova_chat import operator_brief
        out = asyncio.run(operator_brief())
    assert "Good morning, Mark" in out
    assert "@dueshop" in out
    assert "7:47 PM" in out
    assert "Safety: kill switch off" in out
    assert "384 stored leads" in out


def test_brief_scheduled_at_8am_operator_time():
    import schedule
    import app.worker  # noqa: F401 - registers the jobs
    times = {(str(j.at_time), str(j.at_time_zone)) for j in schedule.get_jobs()
             if getattr(j.job_func, "args", None)
             and getattr(j.job_func.args[0], "__name__", "") in ("ceo_brain_job", "engagement_reminder_job")}
    from app.core.nova_chat import operator_zone
    zone = operator_zone().key
    assert ("08:00:00", zone) in times
    assert ("19:47:00", zone) in times
