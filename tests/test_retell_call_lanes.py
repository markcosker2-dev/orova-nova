"""A finished Retell call is written only where it belongs.

Before 2026-12-23 every call counted as an OROVA cold call. A client's booked
visit would have landed in OROVA's calendar and numbers, someone ringing the
demo line counted as a cold call, and a resent webhook counted twice.
"""
import asyncio
import hashlib
import hmac
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import app.main as main

OURS, OTHER_LINE, CALLER = "+15550100001", "+15550100002", "+14085550101"


@pytest.fixture
def hook(monkeypatch):
    monkeypatch.setenv("RETELL_FROM_NUMBER", OURS)
    monkeypatch.setenv("DASHBOARD_API_KEY", "test-dashboard-key")
    state = {}

    async def get_state(key, default=None):
        return state.get(key, default)

    async def set_state(key, value):
        state[key] = value

    class Hook:
        query = AsyncMock(return_value=None)
        outcome = AsyncMock()
        event = MagicMock(return_value={"success": True})
        telegram = AsyncMock()
        opt_out = AsyncMock(return_value=True)

        def send(self, **call):
            analysis = call.pop("custom", {})
            body = {"event": "call_analyzed", "call": {
                "direction": "outbound", "to_number": CALLER, "from_number": OURS,
                "call_analysis": {"call_summary": "Summary.", "call_successful": True,
                                  "custom_analysis_data": analysis}, **call}}
            return post(main.retell_webhook, body, {"x-api-key": "test-dashboard-key"})

    h = Hook()
    with patch.object(main.DatabaseManager, "query", h.query), \
         patch.object(main.DatabaseManager, "get_state", get_state), \
         patch.object(main.DatabaseManager, "set_state", set_state), \
         patch("app.core.self_improvement.OutcomeTracker.record_outcome", h.outcome), \
         patch("app.skills.calendar_skill.create_event", h.event), \
         patch("app.worker.send_telegram_report", h.telegram), \
         patch("app.core.dnc.add_suppression", AsyncMock(return_value=True)), \
         patch("app.client_engine.pipeline.record_opt_out", h.opt_out):
        yield h


def post(handler, body, headers):
    raw = json.dumps(body).encode()

    class Req:
        query_params = {}

        async def body(self):
            return raw

        async def json(self):
            return body
    Req.headers = headers
    return asyncio.run(handler(Req()))


BOOKED = {"appointment booked": True, "appointment date and time": "2027-01-05T10:00:00"}


def test_an_outbound_booking_still_reaches_calendar_and_pipeline(hook):
    hook.send(call_id="c1", custom=BOOKED, metadata={"lead_id": 5, "client_id": 0})
    assert hook.outcome.await_args.kwargs["strategy"] == "cold_call"
    hook.event.assert_called_once()
    assert hook.query.await_args.args[1][0] == "Meeting Booked"


def test_someone_ringing_us_is_not_a_cold_call(hook):
    hook.send(call_id="c1", direction="inbound", from_number=CALLER, to_number=OURS, custom=BOOKED)
    kw = hook.outcome.await_args.kwargs
    assert kw["strategy"] == kw["action"] == "inbound_call"
    assert kw["recipient"] == CALLER                       # not our own line
    assert "cold call" not in hook.event.call_args.kwargs["description"]


@pytest.mark.parametrize("call", [
    {"metadata": {"client_id": 3, "client_lead_id": 9, "lead_id": 9}},
    {"metadata": {"client_lead_id": "9"}},
    {"direction": "inbound", "from_number": CALLER, "to_number": OTHER_LINE},
])
def test_a_clients_call_never_touches_orovas_pipeline_or_calendar(hook, call):
    hook.send(call_id="c1", custom=BOOKED, **call)
    hook.outcome.assert_not_awaited()
    hook.event.assert_not_called()
    hook.query.assert_not_awaited()
    text = hook.telegram.await_args.args[0]
    assert "Not booked yet" in text and CALLER not in text


def test_a_clients_lead_who_opts_out_is_marked_on_their_lead(hook):
    hook.send(call_id="c1", custom={"opt out requested": True},
              metadata={"client_id": 3, "client_lead_id": 9})
    assert hook.opt_out.await_args.args[1] == 9
    assert "Don't call or text" in hook.telegram.await_args.args[0]


def test_a_browser_practice_call_changes_nothing(hook):
    assert hook.send(call_id="c1", call_type="web_call", custom=BOOKED)["status"] == "ignored"
    hook.outcome.assert_not_awaited()
    hook.event.assert_not_called()


def test_the_word_false_is_not_a_booking(hook):
    hook.send(call_id="c1", custom={"appointment booked": "false", "opt out requested": "False"})
    hook.event.assert_not_called()
    assert hook.outcome.await_args.kwargs["result"] == "answered"


def test_a_resent_webhook_is_counted_once(hook):
    hook.send(call_id="c1", custom=BOOKED)
    assert hook.send(call_id="c1", custom=BOOKED)["duplicate"] is True
    hook.event.assert_called_once()
    hook.outcome.assert_awaited_once()


# ── Cal.com ────────────────────────────────────────────────────────────────

BOOKING = {"triggerEvent": "BOOKING_CREATED", "payload": {
    "uid": "u1", "title": "Intro", "startTime": "2027-01-05T10:00:00Z",
    "endTime": "2027-01-05T10:15:00Z",
    "attendees": [{"name": "Jordan Sample", "email": "jordan@example.com"}]}}


def test_an_unsigned_booking_is_refused_when_no_secret_is_set(hook, monkeypatch):
    monkeypatch.delenv("CAL_WEBHOOK_SECRET", raising=False)
    assert post(main.cal_webhook, BOOKING, {}).status_code == 503
    hook.event.assert_not_called()


def test_a_signed_booking_in_cal_coms_real_shape_is_read(hook, monkeypatch):
    monkeypatch.setenv("CAL_WEBHOOK_SECRET", "s")
    sig = hmac.new(b"s", json.dumps(BOOKING).encode(), hashlib.sha256).hexdigest()
    post(main.cal_webhook, BOOKING, {"x-cal-signature-256": sig, "X-Cal-Signature-256": sig})
    hook.event.assert_called_once()
    assert "Jordan Sample" in str(hook.event.call_args)


def test_the_unused_delete_every_lead_endpoint_is_gone():
    assert not any(getattr(r, "path", "") == "/api/leads/clear" for r in main.app.routes)
