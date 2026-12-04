"""Telegram bot round 3 (4 Dec 2026): /selftest, Nova-served lead-magnet
links, the Sunday scorecard, plain-text owner reports, owner reports under the
kill switch, and the "back online" note."""
import asyncio
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.core import dm_templates, event_log
from app.core.database import DatabaseManager


@pytest.fixture
def db(monkeypatch):
    conn = sqlite3.connect(":memory:", check_same_thread=False)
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
    monkeypatch.setattr(DatabaseManager, "aget_metrics",
                        AsyncMock(return_value={"leads_found": 3, "replies_received": 0, "meetings_booked": 0,
                                                "emails_sent": 0}))
    asyncio.run(event_log.ensure_events_table())
    yield conn
    conn.close()


def _log(conn, kind, handle, days_ago):
    ts = (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("INSERT INTO events (ts, prospect_id, agent, event_type, payload) VALUES (?, 0, 'desk', ?, ?)",
                 (ts, kind, json.dumps({"handle": handle})))
    conn.commit()


def test_comment_links_are_short_nova_links(monkeypatch):
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://orova-nova.onrender.com/")
    out = dm_templates.comment_reply("leak")
    assert "https://orova-nova.onrender.com/get/leak" in out
    assert "githubusercontent" not in out


def test_get_route_serves_allowlisted_pdfs_only():
    from app.main import app
    client = TestClient(app)
    for key in dm_templates.LEAD_MAGNET_FILES:
        r = client.get(f"/get/{key}")
        assert r.status_code == 200, key
        assert r.headers["content-type"] == "application/pdf"
        assert r.content[:4] == b"%PDF"
    assert client.get("/get/LEAK").status_code == 200
    assert client.get("/get/..%2F..%2Fapp%2Fmain.py").status_code == 404
    assert client.get("/get/nope").status_code == 404


def test_dockerfile_ships_the_pdfs():
    from pathlib import Path
    docker = (Path(__file__).resolve().parents[1] / "Dockerfile").read_text()
    assert "COPY social/lead_magnet/*.pdf social/lead_magnet/" in docker


def test_weekly_scorecard_counts(db):
    _log(db, "dm_sent", "a", 2)
    _log(db, "dm_sent", "b", 3)
    _log(db, "dm_sent", "a", 1)       # follow-up
    _log(db, "dm_reply", "b", 1)
    _log(db, "dm_sent", "old", 20)    # outside the week
    from app.core.nova_chat import weekly_scorecard
    with patch("app.core.hardening.kill_switch_engaged", return_value=False):
        out = asyncio.run(weekly_scorecard())
    assert "First DMs: 2 · Follow-ups: 1" in out
    assert "Replies: 1 · Said no: 0" in out
    assert "1 of 3 people (33%)" in out


def test_selftest_passes_and_writes_nothing(db, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "s")
    import app.worker  # noqa: F401 - registers the schedule
    from app.core.selftest import run_selftest
    with patch("app.core.hardening.kill_switch_engaged", return_value=False):
        out = asyncio.run(run_selftest())
    assert "All checks passed" in out, out
    assert db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0


def test_selftest_reports_a_broken_db(monkeypatch):
    async def broken(*a, **k):
        raise RuntimeError("down")
    monkeypatch.setattr(DatabaseManager, "query", broken)
    from app.core.selftest import run_selftest
    with patch("app.core.hardening.kill_switch_engaged", return_value=True):
        out = asyncio.run(run_selftest())
    assert "❌ Database and DM log" in out


def test_selftest_is_a_router_command(monkeypatch):
    monkeypatch.setenv("ADMIN_CHAT_ID", "42")
    from app.core.router import Router
    with patch("app.core.selftest.run_selftest", AsyncMock(return_value="Self-test: ok")):
        assert asyncio.run(Router().route("/selftest", chat_id=42)) == "Self-test: ok"


def test_owner_reports_are_plain_text(monkeypatch):
    import app.worker as w
    monkeypatch.setattr(w, "_TG_TOKEN", "t")
    monkeypatch.setattr(w, "_TG_CHAT_ID", "1")
    sent = {}

    class _Resp:
        status_code = 200
        text = ""

    class _Client:
        def __init__(self, *a, **k): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, url, data=None):
            sent.update(data)
            return _Resp()

    monkeypatch.setattr(w.httpx, "AsyncClient", _Client)
    asyncio.run(w.send_telegram_report("follow up @under_score", parse_mode=None))
    assert "parse_mode" not in sent
    asyncio.run(w.send_telegram_report("*old style*"))
    assert sent["parse_mode"] == "Markdown"
