"""Two silent background failures found in the live logs, 21 Dec 2026."""
import asyncio
import logging
from unittest.mock import patch

import httpx

from app import worker


class _Resp:
    def __init__(self, status=200):
        self.status_code, self.text = status, "body"


def _send(monkeypatch, outcomes):
    posts = []

    class _Client:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def post(self, url, data=None):
            posts.append(dict(data))
            out = outcomes[len(posts) - 1]
            if isinstance(out, Exception):
                raise out
            return out

    monkeypatch.setattr(worker, "_TG_TOKEN", "test-token")
    monkeypatch.setattr(worker, "_TG_CHAT_ID", "1")
    monkeypatch.setattr(worker, "_TG_RETRY_WAITS", (0, 0, 0))
    with patch.object(worker.httpx, "AsyncClient", _Client):
        asyncio.run(worker.send_telegram_report("weekly plan"))
    return posts


def test_report_is_sent_again_when_telegram_is_unreachable(monkeypatch):
    posts = _send(monkeypatch, [httpx.ConnectTimeout(""), httpx.ConnectError(""), _Resp()])
    assert len(posts) == 3 and posts[-1]["text"] == "weekly plan"


def test_read_timeout_gets_only_one_more_try(monkeypatch):
    """The first message may have arrived, so don't send it four times."""
    assert len(_send(monkeypatch, [httpx.ReadTimeout("")] * 5)) == 2


def test_failure_names_the_error_and_not_the_token(monkeypatch, caplog):
    with caplog.at_level(logging.ERROR):
        posts = _send(monkeypatch, [httpx.ConnectTimeout("")] * 4)
    assert len(posts) == 4
    assert "ConnectTimeout" in caplog.text and "test-token" not in caplog.text


def test_markdown_rejection_still_falls_back_to_plain_text(monkeypatch):
    posts = _send(monkeypatch, [_Resp(400), _Resp()])
    assert "parse_mode" in posts[0] and "parse_mode" not in posts[1]


def test_learning_cycle_is_scheduled_as_a_coroutine():
    """A sync wrapper runs in a thread with no event loop and crashed every 6 hours."""
    import inspect
    from pathlib import Path
    from app.core.pattern_reinforcer import reinforcer
    assert inspect.iscoroutinefunction(reinforcer.run_cycle)
    src = (Path(__file__).resolve().parents[1] / "app" / "main.py").read_text(encoding="utf-8")
    assert "scheduler.add_job(reinforcer.run_cycle," in src


def test_enrichment_client_is_not_reused_on_a_dead_loop():
    from app.skills import light_enrich

    async def twice():
        return await light_enrich._get_shared_client(), await light_enrich._get_shared_client()

    def in_new_loop():
        # Explicit loops: nest_asyncio (pulled in by seo_audit) makes
        # asyncio.run() reuse one loop across calls.
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(twice())
        finally:
            loop.close()

    a, b = in_new_loop()
    c, _ = in_new_loop()
    assert a is b and c is not a
