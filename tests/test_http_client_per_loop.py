"""The shared lead-gen HTTP client never crosses event loops.

Worker lanes run each job in a fresh asyncio.run() loop. One module-wide
client handed from a finished loop to the next raised "Event loop is closed"
on every new-shop run (2026-12-15) and leaked its connection pool.
"""
import asyncio

import pytest

from app.skills import lead_gen_v3 as lg


class _FakeClient:
    """Stands in for httpx.AsyncClient: no SSL context, no sockets."""

    def __init__(self, *a, **kw):
        self.is_closed = False

    async def aclose(self):
        self.is_closed = True


@pytest.fixture(autouse=True)
def _fake_httpx(monkeypatch):
    monkeypatch.setattr(lg.httpx, "AsyncClient", _FakeClient)
    monkeypatch.setattr(lg, "_loop_clients", {})
    monkeypatch.setattr(lg, "_shared_http_client", None)


def _get():
    """Get a client on a brand-new loop, then close that loop.

    Uses an explicit loop rather than asyncio.run(), which nest_asyncio (pulled
    in by other modules during the full suite) patches to reuse one loop."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(lg._get_http_client())
    finally:
        loop.close()


def test_each_loop_gets_its_own_open_client():
    first = _get()
    second = _get()
    assert first is not second
    assert not second.is_closed


def test_same_loop_reuses_one_client():
    async def twice():
        a = await lg._get_http_client()
        b = await lg._get_http_client()
        await lg._close_http_client()
        return a, b
    a, b = asyncio.run(twice())
    assert a is b
    assert a.is_closed


def test_clients_of_closed_loops_are_dropped():
    _get()
    _get()

    async def count():
        await lg._get_http_client()
        n = len(lg._loop_clients)
        await lg._close_http_client()
        return n
    loop = asyncio.new_event_loop()
    try:
        n = loop.run_until_complete(count())
    finally:
        loop.close()
    assert n == 1  # only the live loop's client is kept
    assert lg._loop_clients == {}


def test_worker_job_runner_releases_the_client():
    from app import worker
    seen = {}

    async def job():
        seen["client"] = await lg._get_http_client()
        return "done"

    assert worker._run_async(job()) == "done"
    assert seen["client"].is_closed
    assert not any(c is seen["client"] for _l, c in lg._loop_clients.values())
