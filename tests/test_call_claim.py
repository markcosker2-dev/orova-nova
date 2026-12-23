"""Audit A2: a call lane must never re-dial a lead after a crash or restart.

Before the fix both lanes wrote 'Cold Call Initiated' only AFTER Retell
returned, so a crash (or a failed status write) between the dial and that
UPDATE left the lead in its eligible status, and the next run dialled it again.
An exception raised after Retell had placed the call reverted the lead to
'Ready for Call'.

These tests run the real lane code, the real selection queries and the real
`DatabaseManager.query` against a throwaway SQLite file. Only Retell, the
consent/approval gates, Telegram and the clock are faked. A "crash" is a
BaseException raised from the dialler AFTER it counts a dial: it escapes every
`except Exception` in the lane, exactly like the process dying mid-call.
"""
import asyncio
import contextlib
import os
import sqlite3
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import app.worker as worker


class Crash(BaseException):
    """The process dies here. Not an Exception, so no lane handler catches it."""


_SCHEMA = """
CREATE TABLE leads (
    id INTEGER PRIMARY KEY, client_id INTEGER DEFAULT 0, business TEXT,
    owner TEXT, owner_title TEXT, owner_confidence INTEGER, phone TEXT,
    phone_verified INTEGER, email TEXT, website TEXT, url TEXT, vertical TEXT,
    status TEXT, score INTEGER, state TEXT, icebreaker TEXT,
    call_count INTEGER DEFAULT 0, updated_at TEXT
)"""

_LEAD = dict(
    id=7, client_id=0, business="MAPLE RIDGE REMODELING LLC",
    owner="Dmitrii Rychagov", owner_title="Licence Principal",
    owner_confidence=90, phone="+12535550102", phone_verified=1, email="",
    website="", url="", vertical="", score=45, state="WA", icebreaker="",
)
_INSERT = """
INSERT INTO leads (id, client_id, business, owner, owner_title, owner_confidence,
    phone, phone_verified, email, website, url, vertical, status, score, state,
    icebreaker, updated_at)
VALUES (:id, :client_id, :business, :owner, :owner_title, :owner_confidence,
    :phone, :phone_verified, :email, :website, :url, :vertical, :status, :score,
    :state, :icebreaker, :updated_at)"""
_OLD = "2026-01-01 00:00:00"   # old enough for the cold-lead age window


@pytest.fixture
def db(tmp_path, monkeypatch):
    path = str(tmp_path / "leads.db")
    setup = sqlite3.connect(path)
    setup.execute(_SCHEMA)
    setup.commit()
    setup.close()

    @contextlib.contextmanager
    def _connection(cls):
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    monkeypatch.setattr(worker.DatabaseManager, "connection", classmethod(_connection))

    class DB:
        def add(self, status):
            row = dict(_LEAD, status=status, updated_at=_OLD)
            with sqlite3.connect(path) as c:
                c.execute(_INSERT, row)

        def row(self):
            with sqlite3.connect(path) as c:
                c.row_factory = sqlite3.Row
                return dict(c.execute("SELECT * FROM leads WHERE id = 7").fetchone())

        def set_status(self, status):
            with sqlite3.connect(path) as c:
                c.execute("UPDATE leads SET status = ? WHERE id = 7", (status,))

    return DB()


def _run(lane, dialer, *, hour=11, counter=0):
    fake_now = MagicMock(hour=hour)
    fake_now.strftime = MagicMock(return_value="11:00 AM")
    worker.daily_call_counter = counter
    with patch.object(worker, "trigger_retell_call", dialer), \
         patch.object(worker, "send_telegram_report", AsyncMock()), \
         patch("app.core.approval_gate.gate_allows", AsyncMock(return_value=True)), \
         patch("app.core.call_consent.ai_call_allowed",
               AsyncMock(return_value=(True, "consent on record"))), \
         patch.object(worker, "datetime", MagicMock(now=MagicMock(return_value=fake_now))), \
         patch.object(worker.asyncio, "sleep", AsyncMock()), \
         patch.dict(os.environ, {"PHONE_FIRST_ENABLED": "1"}):
        if lane == "phone_first":
            asyncio.run(worker.run_phone_first_lane(client_id=0))
        else:
            asyncio.run(worker.run_cold_lead_escalation(client_id=0))
    return worker.daily_call_counter


# Each lane, with the status its selection query picks up.
LANES = [("phone_first", "New"), ("cold", "Email Sent")]


def _ok():
    return AsyncMock(return_value={"success": True, "call_id": "call_abc"})


@pytest.mark.parametrize("lane,eligible", LANES)
class TestNoRedialAfterCrash:
    def test_crash_after_dial_leaves_lead_claimed_and_next_run_does_not_redial(self, db, lane, eligible):
        db.add(eligible)
        dials = []

        async def dial_then_die(phone, ctx):
            dials.append(phone)
            raise Crash()

        with pytest.raises(Crash):
            _run(lane, AsyncMock(side_effect=dial_then_die))
        assert db.row()["status"] == worker.CALL_CLAIM_STATUS

        # The service restarts and the lane runs again.
        second = _ok()
        _run(lane, second)
        second.assert_not_awaited()
        assert dials == ["+12535550102"]

    def test_failed_status_write_after_a_placed_call_does_not_redial(self, db, lane, eligible):
        """The settle UPDATE fails after Retell accepted the call."""
        db.add(eligible)
        real_query = worker.DatabaseManager.query

        async def flaky_query(sql, params=None, **kw):
            if params and params[0] == worker.CALL_PLACED_STATUS:
                raise sqlite3.OperationalError("database is locked")
            return await real_query(sql, params, **kw)

        with patch.object(worker.DatabaseManager, "query", flaky_query):
            _run(lane, _ok())
        assert db.row()["status"] == worker.CALL_CLAIM_STATUS

        second = _ok()
        _run(lane, second)
        second.assert_not_awaited()

    def test_exception_after_dial_goes_to_review_not_back_to_ready(self, db, lane, eligible):
        db.add(eligible)
        counter = _run(lane, AsyncMock(side_effect=RuntimeError("socket closed mid-response")))
        assert db.row()["status"] == worker.CALL_UNKNOWN_STATUS
        assert counter == 1                # may have rung: slot stays spent

        second = _ok()
        _run(lane, second)
        second.assert_not_awaited()

    def test_success_marks_lead_called(self, db, lane, eligible):
        db.add(eligible)
        dialer = _ok()
        _run(lane, dialer)
        dialer.assert_awaited_once()
        assert db.row()["status"] == worker.CALL_PLACED_STATUS

    def test_retell_refusal_is_a_failed_call(self, db, lane, eligible):
        db.add(eligible)
        counter = _run(lane, AsyncMock(return_value={
            "success": False, "error": "invalid number", "status_code": 400, "skipped": False}))
        assert db.row()["status"] == worker.CALL_FAILED_STATUS
        assert counter == 0                # nothing rang: slot released

    @pytest.mark.parametrize("result", [
        {"success": False, "error": "retell 500", "status_code": 500, "skipped": False},
        {"success": False, "error": "ReadTimeout", "skipped": False},
    ])
    def test_ambiguous_failure_goes_to_review(self, db, lane, eligible, result):
        """A 5xx or a timeout may have rung the phone."""
        db.add(eligible)
        counter = _run(lane, AsyncMock(return_value=result))
        assert db.row()["status"] == worker.CALL_UNKNOWN_STATUS
        assert counter == 1                # may have rung: slot stays spent

    def test_skipped_dial_hands_lead_back_unchanged(self, db, lane, eligible):
        """Retell unconfigured or DNC: nothing rang, so the lead returns to its
        status, with updated_at untouched so the cold-lead age window holds."""
        db.add(eligible)
        counter = _run(lane, AsyncMock(return_value={
            "success": False, "skipped": True, "error": "Missing env vars"}))
        row = db.row()
        assert row["status"] == eligible
        assert row["updated_at"] == _OLD
        assert counter == 0

    def test_settle_never_overwrites_a_webhook_outcome(self, db, lane, eligible):
        """If Retell's post-call webhook lands first, its outcome stands."""
        db.add(eligible)

        async def call_ends_fast(phone, ctx):
            db.set_status("Booked")
            return {"success": True, "call_id": "call_abc"}

        _run(lane, AsyncMock(side_effect=call_ends_fast))
        assert db.row()["status"] == "Booked"

    def test_lead_claimed_elsewhere_is_not_dialled(self, db, lane, eligible):
        """Two overlapping runs select the same lead; only one may dial."""
        db.add(eligible)
        stale = [dict(db.row())]          # what the selection query returned
        db.set_status(worker.CALL_CLAIM_STATUS)   # the other run claimed it
        dialer = _ok()
        target = ("aget_uncontacted_callable_leads" if lane == "phone_first"
                  else "aget_cold_leads")
        with patch.object(worker.DatabaseManager, target, AsyncMock(return_value=stale)):
            counter = _run(lane, dialer)
        dialer.assert_not_awaited()
        assert counter == 0                # reserved slot released

    def test_claim_error_fails_closed(self, db, lane, eligible):
        db.add(eligible)
        dialer = _ok()

        async def broken(sql, params=None, **kw):
            raise sqlite3.OperationalError("disk I/O error")

        with patch.object(worker.DatabaseManager, "query", broken):
            counter = _run(lane, dialer)
        dialer.assert_not_awaited()
        assert counter == 0


def test_approved_rows_are_dialled_once_however_many_clients_exist(monkeypatch):
    """The fast lane reads OROVA's own sheet, so a pass per client double-dials."""
    from app import worker
    passes = []

    async def lane(client_id=0):
        passes.append(client_id)
    monkeypatch.setattr(worker, "run_ceo_fast_lane", lane)
    monkeypatch.setattr(worker.DatabaseManager, "get_clients", lambda: [{"id": 1}, {"id": 2}])
    worker.fast_lane_job()
    assert passes == [0]
