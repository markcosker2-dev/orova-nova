"""Global kill switch (program 2026-12, Phase 1, slice 2).

One flag stops every outward action: worker lanes (except the backup lane),
Retell calls, AgentMail outreach and Gmail sends. Env var or runtime flag;
fails closed when the runtime flag can't be read.
"""
import asyncio
import contextlib

import pytest

from app.core import hardening


class _FakeConn:
    def __init__(self, row=None, store=None):
        self._row = row
        self.store = store if store is not None else {}

    def execute(self, sql, params=()):
        if sql.lstrip().upper().startswith("INSERT"):
            self.store[params[0]] = params[1]
            return self
        key = params[0]
        self._row = (self.store[key],) if key in self.store else self._row
        return self

    def fetchone(self):
        return self._row

    def commit(self):
        pass


def _patch_db(monkeypatch, conn=None, raises=False):
    from app.core.database import DatabaseManager

    @contextlib.contextmanager
    def fake_connection():
        if raises:
            raise RuntimeError("db down")
        yield conn

    monkeypatch.setattr(DatabaseManager, "connection", classmethod(lambda cls: fake_connection()))


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv("OROVA_KILL_SWITCH", raising=False)


def test_off_by_default(monkeypatch):
    _patch_db(monkeypatch, _FakeConn(row=None))
    assert hardening.kill_switch_engaged() is False


@pytest.mark.parametrize("value", ["1", "true", "ON", " yes "])
def test_env_engages(monkeypatch, value):
    monkeypatch.setenv("OROVA_KILL_SWITCH", value)
    _patch_db(monkeypatch, raises=True)  # env wins without touching the DB
    assert hardening.kill_switch_engaged() is True


def test_env_zero_does_not_engage(monkeypatch):
    monkeypatch.setenv("OROVA_KILL_SWITCH", "0")
    _patch_db(monkeypatch, _FakeConn(row=None))
    assert hardening.kill_switch_engaged() is False


def test_runtime_flag_roundtrip(monkeypatch):
    conn = _FakeConn()
    _patch_db(monkeypatch, conn)
    hardening.set_kill_switch(True)
    assert hardening.kill_switch_engaged() is True
    hardening.set_kill_switch(False)
    assert hardening.kill_switch_engaged() is False


def test_json_quoted_flag_engages(monkeypatch):
    _patch_db(monkeypatch, _FakeConn(row=('"1"',)))
    assert hardening.kill_switch_engaged() is True


def test_fails_closed_when_flag_unreadable(monkeypatch):
    _patch_db(monkeypatch, raises=True)
    assert hardening.kill_switch_engaged() is True


def test_safe_job_skips_lanes_but_keeps_backup(monkeypatch):
    from app import worker

    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: True)
    calls = []
    monkeypatch.setattr(worker, "cloud_backup_job", lambda: calls.append("backup"))
    worker._safe_job(lambda: calls.append("lane"))
    worker._safe_job(worker.cloud_backup_job)
    assert calls == ["backup"]


def test_retell_call_blocked(monkeypatch):
    from app.skills import outbound_dialer

    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: True)
    res = asyncio.run(outbound_dialer.trigger_retell_call("+15555550100", {}))
    assert res["skipped"] is True and "Kill switch" in res["error"]


def test_gmail_send_blocked(monkeypatch):
    from app.skills import gmail_skill

    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: True)
    monkeypatch.setattr(gmail_skill, "get_gmail_service",
                        lambda: pytest.fail("must not reach Gmail"))
    res = gmail_skill.send_email("a@example.com", "s", "b")
    assert res["success"] is False and "Kill switch" in res["error"]


def test_agentmail_outreach_blocked_by_kill_switch_first(monkeypatch):
    from app.skills import agentmail_skill

    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: True)
    res = asyncio.run(agentmail_skill.send_outreach(
        to="owner@example.com", subject="s", body="b"))
    assert res["status"] == "blocked" and "Kill switch" in res["error"]
