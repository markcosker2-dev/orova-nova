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
    handles = ["primahomes", "mogovolt", "benchmark.remodeling", "spacemethod", "shop4", ""]
    for h in handles:
        yield dm_templates.followup(h)
        for trade in dm_templates.TRADE_ALIASES:
            yield dm_templates.opener(trade, "Something they posted", h)
            yield dm_templates.opener(trade, "Something they posted", h, shift=1)


def _all_comment_replies():
    for h in ["a", "b", "c", "d", ""]:
        for key in dm_templates.COMMENT_ASSETS:
            yield dm_templates.comment_reply(key, h)


def test_every_draft_is_signed_and_has_no_number_or_price():
    for d in list(_all_drafts()) + list(_all_comment_replies()):
        assert d.endswith("— Mark, OROVA")
        assert "$" not in d
        assert not re.search(r"\d{3}[\s.-]?\d{3}[\s.-]?\d{4}", d), d


def test_every_template_passes_the_playbook_check():
    for d in _all_drafts():
        assert dm_templates.review_draft(d) == [], d
    for d in _all_comment_replies():
        assert dm_templates.review_draft(d, allow_link=True) == [], d


def test_every_question_bank_has_variety_and_one_question_each():
    for trade, qs in dm_templates.TRADE_QUESTIONS.items():
        assert len(qs) >= 3, trade
        assert len(set(qs)) == len(qs), trade
        for q in qs:
            assert q.count("?") == 1, q
    assert set(dm_templates.TRADE_ALIASES.values()) == set(dm_templates.TRADE_QUESTIONS)


def test_a_batch_of_five_is_not_all_the_same():
    batch = [dm_templates.opener("hvac", "the heat pump post", h)
             for h in ["shop1", "shop2", "shop3", "shop4", "shop5"]]
    assert len(set(batch)) >= 3
    # Some, not all, carry a takeaway (playbook: a third to half of a batch).
    takeaways = [d for d in (dm_templates.opener(t, "x y", f"h{i}")
                             for t in dm_templates.TRADE_QUESTIONS for i in range(30))
                 if "no worries" in d or "all good" in d]
    assert 0 < len(takeaways) < 6 * 30


def test_same_handle_gives_same_draft():
    assert dm_templates.opener("pool", "your new pool build", "aquashop") == \
        dm_templates.opener("pool", "your new pool build", "aquashop")


def test_review_catches_what_the_playbook_bans():
    sign = " — Mark, OROVA"
    assert dm_templates.review_draft("hey, see orova.com" + sign) == ["has a link"]
    assert "has a phone number" in dm_templates.review_draft("call 206-555-0100" + sign)
    assert "has a price" in dm_templates.review_draft("only $1,500" + sign)
    assert "more than one question" in dm_templates.review_draft("why? how?" + sign)
    assert "has an exclamation mark" in dm_templates.review_draft("hey!" + sign)
    assert any("quick call" in p for p in dm_templates.review_draft("got time for a quick call?" + sign))
    assert any("too long" in p for p in dm_templates.review_draft("word " * 70 + sign))
    assert "not signed '— Mark, OROVA'" in dm_templates.review_draft("hey there")


def test_followup_has_opt_out_and_no_bump():
    for h in ["a", "b", "c", "d"]:
        d = dm_templates.followup(h)
        assert "won't message again" in d
        assert "bumping" not in d


def test_other_text_passes_through(db):
    assert _run("/dm @x") is None
    assert _run("hello") is None


def test_opener_fills_in_and_says_draft_only(db):
    out = _run("/opener @SeattleHeat hvac Heat pump work up north lately.")
    first = out.split("\n")[0]
    assert "heat pump work up north lately." in first and first.startswith("hey, ")
    assert first.endswith("— Mark, OROVA")
    assert "Another angle:" in out
    assert "Warm up first" in out
    assert "nothing was sent" in out and "/dm @seattleheat" in out
    assert asyncio.run(event_log.aget_events(event_type="dm_sent")) == []  # drafting logs nothing


def test_opener_takes_new_trades_and_old_words(db):
    for trade in ["remodel", "builder", "pool", "homes", "custom", "roofer", "plumbing", "gc"]:
        out = _run(f"/opener @shop {trade} the kitchen you posted last week")
        assert "kitchen you posted last week" in out, trade


def test_opener_needs_trade_and_detail(db):
    assert "/opener @handle" in _run("/opener @x hvac")
    assert "/opener @handle" in _run("/opener @x painting nice trucks")


def test_opener_refuses_links_numbers_and_prices_in_the_detail(db):
    assert "link" in _run("/opener @x hvac your site primahomesnw.com")
    assert "phone number" in _run("/opener @x hvac your number 206-555-0100")
    assert "price" in _run("/opener @x hvac your $99 tune-up")


def test_opener_warns_on_a_generic_detail(db):
    assert "could fit any business" in _run("/opener @x hvac your page")


def test_opener_warns_at_the_daily_cap(db):
    for i in range(5):
        _log(db, "dm_sent", f"today{i}", 0)
    assert "Keep this one for tomorrow" in _run("/opener @fresh hvac the new van wrap")


def test_followup_rules(db):
    assert "nothing to follow up" in _run("/followup @new")
    _log(db, "dm_sent", "one")
    out = _run("/followup @one")
    assert "won't message again" in out and "Instagram" in out
    _log(db, "dm_sent", "one", 1)
    assert "One is the limit" in _run("/followup @one")
    _log(db, "dm_sent", "talker")
    _log(db, "dm_reply", "talker", 1)
    assert "already replied" in _run("/followup @talker")


def test_followup_waits_until_it_is_due(db):
    _log(db, "dm_sent", "recent", 1)
    assert "Too soon" in _run("/followup @recent")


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
