"""Fixed DM drafts (/opener, /followup, /comment): no AI, no demo number, no
prices, and they respect the DM log (one follow-up, a 'no' is final)."""
import asyncio
import json
import re
import sqlite3
from datetime import datetime, timedelta, timezone

import pytest

from app.core import dm_templates, event_log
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


def _log(conn, event_type, handle, days_ago=4):
    ts = (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("INSERT INTO events (ts, prospect_id, agent, event_type, payload) VALUES (?, 0, 'desk', ?, ?)",
                 (ts, event_type, json.dumps({"handle": handle})))
    conn.commit()


def _run(text):
    return asyncio.run(dm_templates.handle_template_command(text))


def _all_drafts():
    yield dm_templates.followup()
    for trade in dm_templates.TRADE_ENQUIRY:
        yield dm_templates.opener(trade, "Something")
    for key in dm_templates.COMMENT_ASSETS:
        yield dm_templates.comment_reply(key)


def test_every_draft_is_signed_and_has_no_number_or_price():
    for d in _all_drafts():
        assert d.endswith("— Mark, OROVA")
        assert "$" not in d
        assert not re.search(r"\d{3}[\s.-]?\d{3}[\s.-]?\d{4}", d), d


def test_followup_has_opt_out():
    assert "won't message again" in dm_templates.followup()


def test_other_text_passes_through(db):
    assert _run("/dm @x") is None
    assert _run("hello") is None


def test_opener_fills_in_and_says_draft_only(db):
    out = _run("/opener @SeattleHeat hvac Heat pump work up north lately.")
    assert out.startswith("hey, noticed heat pump work up north lately. curious, when a service call")
    assert "nothing was sent" in out and "/dm @seattleheat" in out
    assert asyncio.run(event_log.aget_events(event_type="dm_sent")) == []  # drafting logs nothing


def test_opener_needs_trade_and_detail(db):
    assert "/opener @handle" in _run("/opener @x hvac")
    assert "/opener @handle" in _run("/opener @x painting nice trucks")


def test_followup_rules(db):
    assert "nothing to follow up" in _run("/followup @new")
    _log(db, "dm_sent", "one")
    assert "just bumping" in _run("/followup @one")
    _log(db, "dm_sent", "one", 1)
    assert "One is the limit" in _run("/followup @one")
    _log(db, "dm_sent", "talker")
    _log(db, "dm_reply", "talker", 1)
    assert "already replied" in _run("/followup @talker")


def test_declined_gets_no_draft(db):
    _log(db, "dm_sent", "nope")
    _log(db, "dm_declined", "nope", 1)
    assert "already said no" in _run("/followup @nope")
    assert "already said no" in _run("/opener @nope roofing new trucks")


def test_comment_keywords(db):
    assert "/get/checklist" in _run("/comment @fan CHECKLIST")
    assert "/get/texts" in _run("/comment @fan texts")
    assert "/get/leak" in _run("/comment @fan LEAK")
    assert "personal reply" in _run("/comment @fan SETUP")
    assert "Unknown keyword" in _run("/comment @fan BOGUS")


def test_comment_links_point_at_files_in_repo():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "social" / "lead_magnet"
    assert set(dm_templates.LEAD_MAGNET_FILES) == set(dm_templates.COMMENT_ASSETS)
    for fname in dm_templates.LEAD_MAGNET_FILES.values():
        assert (root / fname).is_file(), fname
