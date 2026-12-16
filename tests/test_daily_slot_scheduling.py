"""Daily `.at(time, tz)` lanes run once a day, in their slot, never at boot.

Regression for the 2026-12-15 OOM kills: with schedule 1.2.1 and Mark's
Asia/Manila zone (ahead of UTC), the 07:30 new-shop pick fired at boot and
then re-fired on every 1-second tick through its slot minute, each run pulling
registry and permit data and crawling sites, until the 512 MB instance died.
"""
import datetime as dt
import time

import pytest
import schedule


def _fake_clock(monkeypatch, instant_utc: dt.datetime):
    """Point schedule's clock at `instant_utc` (aware), in local time."""
    state = {"now": instant_utc}

    class _FakeDateTime(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            aware = state["now"]
            if tz is not None:
                return aware.astimezone(tz)
            local = dt.datetime.fromtimestamp(aware.timestamp())
            return cls(local.year, local.month, local.day, local.hour,
                       local.minute, local.second, local.microsecond)

    monkeypatch.setattr(schedule.datetime, "datetime", _FakeDateTime)
    return state


UTC = dt.timezone.utc


def test_installed_schedule_is_the_fixed_release():
    from importlib.metadata import version
    assert tuple(int(x) for x in version("schedule").split(".")[:3]) >= (1, 2, 2)


def test_manila_morning_job_is_not_due_at_boot(monkeypatch):
    # 12:19:43 UTC = 20:19 in Manila: the boot time of the first crash.
    _fake_clock(monkeypatch, dt.datetime(2026, 12, 15, 12, 19, 43, tzinfo=UTC))
    s = schedule.Scheduler()
    job = s.every().day.at("07:30", "Asia/Manila").do(lambda: None)
    assert not job.should_run
    assert job.next_run > schedule.datetime.datetime.now()


def test_manila_morning_job_runs_once_in_its_slot(monkeypatch):
    clock = _fake_clock(monkeypatch, dt.datetime(2026, 12, 15, 23, 29, 50, tzinfo=UTC))
    runs = []
    s = schedule.Scheduler()
    s.every().day.at("07:30", "Asia/Manila").do(lambda: runs.append(1))
    start = clock["now"]
    for second in range(200):  # the scheduler thread ticks once a second
        clock["now"] = start + dt.timedelta(seconds=second)
        s.run_pending()
    assert len(runs) == 1


# ── worker's own daily-slot guard (belt and braces over the library) ────────

@pytest.fixture
def worker(monkeypatch):
    from app import worker as w
    monkeypatch.setattr(w, "_daily_last_run", {})
    return w


MANILA = dt.timezone(dt.timedelta(hours=8))


def test_guard_allows_one_run_inside_the_slot_hour(worker):
    at = dt.datetime(2026, 12, 16, 7, 30, 0, tzinfo=MANILA)
    assert worker._daily_slot_allows("new_shop_job", "07:30", at)
    for s in (1, 2, 30, 59 * 60):
        assert not worker._daily_slot_allows(
            "new_shop_job", "07:30", at + dt.timedelta(seconds=s))


def test_guard_refuses_outside_the_slot_hour(worker):
    boot = dt.datetime(2026, 12, 15, 20, 19, 43, tzinfo=MANILA)
    assert not worker._daily_slot_allows("new_shop_job", "07:30", boot)
    early = dt.datetime(2026, 12, 16, 7, 29, 59, tzinfo=MANILA)
    assert not worker._daily_slot_allows("new_shop_job", "07:30", early)
    late = dt.datetime(2026, 12, 16, 8, 30, 0, tzinfo=MANILA)
    assert not worker._daily_slot_allows("new_shop_job", "07:30", late)


def test_guard_runs_again_the_next_day(worker):
    day1 = dt.datetime(2026, 12, 16, 7, 30, 5, tzinfo=MANILA)
    assert worker._daily_slot_allows("new_shop_job", "07:30", day1)
    assert worker._daily_slot_allows("new_shop_job", "07:30", day1 + dt.timedelta(days=1))


def test_guard_tracks_each_job_separately(worker):
    at = dt.datetime(2026, 12, 16, 8, 0, 1, tzinfo=MANILA)
    assert worker._daily_slot_allows("ceo_brain_job", "08:00", at)
    assert worker._daily_slot_allows("new_shop_job", "07:30", at)  # 07:30 hour still open


def test_safe_daily_job_calls_the_job_once(worker, monkeypatch):
    calls = []
    monkeypatch.setattr(worker, "_safe_job", lambda fn: calls.append(fn.__name__))

    def new_shop_job():
        pass

    class _Zone(dt.tzinfo):
        def utcoffset(self, d):
            return dt.timedelta(hours=8)

        def dst(self, d):
            return dt.timedelta(0)

    fixed = dt.datetime(2026, 12, 16, 7, 30, 0, tzinfo=MANILA)

    class _DT(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    monkeypatch.setattr(worker, "datetime", _DT)
    monkeypatch.setattr(worker, "_operator_zone", lambda: _Zone())
    for _ in range(5):
        worker._safe_daily_job(new_shop_job, "07:30")
    assert calls == ["new_shop_job"]


def test_every_at_lane_is_registered_behind_the_guard(worker):
    at_jobs = [j for j in schedule.jobs if j.at_time is not None]
    assert at_jobs, "expected the worker's daily lanes to be registered"
    for j in at_jobs:
        assert j.job_func.func is worker._safe_daily_job, j
