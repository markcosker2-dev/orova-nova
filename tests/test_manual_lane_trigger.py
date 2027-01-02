"""Audit B-06: the manual "run lane" button must not freeze the web server.

The endpoint used to block the server's event loop while waiting for work
scheduled on that same loop, so every request stalled for 120 seconds."""
import asyncio
import threading
import time

import pytest

from app import worker
from app.core import hardening
from app.core.hermesclaw_endpoints import api_trigger_lane


def _wait_idle(timeout=5):
    deadline = time.monotonic() + timeout
    while worker._manual_lanes_running and time.monotonic() < deadline:
        time.sleep(0.01)
    assert not worker._manual_lanes_running


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: False)
    worker._manual_lanes_running.clear()
    yield
    _wait_idle()


@pytest.mark.parametrize("lane,name", [
    (1, "run_ceo_fast_lane"), (2, "run_lead_hunt_slow_lane"),
    (3, "run_reply_monitor"), (4, "run_cold_lead_escalation"),
    (10, "run_phone_first_lane"),
])
def test_async_lane_returns_while_the_job_is_still_running(monkeypatch, lane, name):
    release, finished, seen = threading.Event(), threading.Event(), []

    async def slow_lane(client_id):
        seen.append(client_id)
        release.wait(5)
        finished.set()

    monkeypatch.setattr(worker, name, slow_lane)

    async def scenario():
        result = await asyncio.wait_for(api_trigger_lane(lane, client_id=7), 2)
        assert not finished.is_set()
        release.set()
        return result

    assert asyncio.run(scenario())["status"] == "ok"
    assert finished.wait(5)
    assert seen == [7]


@pytest.mark.parametrize("lane,name", [
    (5, "cloud_backup_job"), (6, "ceo_brain_job"), (7, "health_check_job"),
    (8, "self_improvement_job"), (9, "sequence_drip_job"),
])
def test_sync_lane_job_can_run_its_coroutine(monkeypatch, lane, name):
    monkeypatch.setenv("ZERO_BUDGET_MODE", "0")
    done = threading.Event()

    async def work():
        done.set()

    monkeypatch.setattr(worker, name, lambda: worker._run_async(work()))
    assert asyncio.run(api_trigger_lane(lane))["status"] == "ok"
    assert done.wait(5)


def test_second_press_does_not_start_a_second_run(monkeypatch):
    release, runs = threading.Event(), []

    def job():
        runs.append(1)
        release.wait(5)

    monkeypatch.setattr(worker, "cloud_backup_job", job)
    assert asyncio.run(api_trigger_lane(5))["status"] == "ok"
    assert asyncio.run(api_trigger_lane(5))["status"] == "busy"
    release.set()
    _wait_idle()
    assert asyncio.run(api_trigger_lane(5))["status"] == "ok"
    _wait_idle()
    assert len(runs) == 2


def test_failed_run_frees_the_lane(monkeypatch):
    def job():
        raise ValueError("boom")

    monkeypatch.setattr(worker, "cloud_backup_job", job)
    assert asyncio.run(api_trigger_lane(5))["status"] == "ok"
    _wait_idle()
    assert asyncio.run(api_trigger_lane(5))["status"] == "ok"


def test_kill_switch_blocks_manual_lanes_but_not_backup(monkeypatch):
    monkeypatch.setattr(hardening, "kill_switch_engaged", lambda: True)
    ran = []
    monkeypatch.setattr(worker, "sequence_drip_job", lambda: ran.append("drip"))
    monkeypatch.setattr(worker, "cloud_backup_job", lambda: ran.append("backup"))
    assert asyncio.run(api_trigger_lane(9))["status"] == "blocked"
    assert asyncio.run(api_trigger_lane(5))["status"] == "ok"
    _wait_idle()
    assert ran == ["backup"]


def test_run_async_refuses_to_block_a_running_loop():
    async def job():
        return None

    async def scenario():
        with pytest.raises(RuntimeError, match="running event loop"):
            worker._run_async(job())

    asyncio.run(asyncio.wait_for(scenario(), 2))
