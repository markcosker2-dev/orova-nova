"""Client Engine (ADR-0029): a client's Meta lead in, rated, reply ready, booked,
reported. Every test runs on an in-memory database; nothing is sent anywhere.
All people, numbers and emails below are fictional (555-01xx, example.com)."""
import asyncio
import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone

import pytest

from app.client_engine import contact, demo, durable, meta, pipeline, qualify, report, store
from app.client_engine.config import ClientConfig

T0 = datetime(2026, 12, 8, 17, 0, tzinfo=timezone.utc)      # Tue 9:00 AM Pacific
NIGHT = datetime(2026, 12, 9, 6, 30, tzinfo=timezone.utc)   # Tue 10:30 PM Pacific


def run(coro):
    return asyncio.run(coro)


def cfg(**kw) -> ClientConfig:
    base = dict(client_id=7, business_name="Test Builders (fictional)",
                meta_page_id="123456789", service_zips=["95014", "95070"],
                job_types=["kitchen remodel", "bathroom remodel"], min_budget=15000,
                consent_checkbox_key="contact_consent", consent_text_version="v1")
    base.update(kw)
    return ClientConfig(**base)


def answers(**kw):
    a = {"full_name": "Jordan Sample", "phone_number": "(408) 555-0101",
         "email": "jordan@example.com", "zip_code": "95014",
         "what_type_of_project_is_this?": "Kitchen remodel",
         "when_do_you_want_to_start?": "Within 30 days", "what_is_your_budget?": "$25,000 - $50,000"}
    a.update(kw)
    return a


class Harness:
    def __init__(self, now=T0, approve=False):
        self.query = demo.memory_query()
        self.alerts, self.suppressed, self.clock = [], set(), [now]
        self.approve = approve

        async def notify(t):
            self.alerts.append(t)

        async def is_sup(p):
            return p in self.suppressed

        async def add_sup(p, reason):
            self.suppressed.add(p)
            return True

        async def gate(kind, params, reason):
            return self.approve

        self.emails = set()

        async def is_email_sup(e):
            return e in self.emails

        async def add_email_sup(e, reason):
            self.emails.add(e)
            return True

        self.deps = pipeline.Deps(query=self.query, is_suppressed=is_sup, add_suppression=add_sup,
                                  is_email_suppressed=is_email_sup,
                                  add_email_suppression=add_email_sup, copy=durable.NoCopy(),
                                  notify=notify, approval_gate=gate, now=lambda: self.clock[0])

    async def setup(self, c: ClientConfig):
        await store.ensure_tables(self.query)
        await self.query("INSERT INTO clients (id, business_name, is_active) VALUES (?, ?, 1)",
                         (c.client_id, c.business_name))
        await store.save_config(self.query, c)


def harness(c=None, **kw):
    h = Harness(**kw)
    run(h.setup(c or cfg()))
    return h


# ── Rating ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,days", [
    ("ASAP", 7), ("As soon as possible", 7), ("Within 30 days", 30), ("1-3 months", 90),
    ("3+ months", 91), ("More than 6 months", 181), ("Just researching", 365),
    ("2 weeks", 14), ("Next month", 30), ("unknown", None), ("", None)])
def test_timeline_days(raw, days):
    assert qualify.timeline_days(raw) == days


@pytest.mark.parametrize("raw,floor", [
    ("$25,000 - $50,000", 25000), ("$50k+", 50000), ("Under $10k", 0),
    ("Not sure", None), ("15000", 15000)])
def test_budget_floor(raw, floor):
    assert qualify.budget_floor(raw) == floor


def test_phone_normalized_to_e164():
    assert qualify.normalize_phone("(408) 555-0101") == "+14085550101"


def _rate(c=None, suppressed=False, **kw):
    return qualify.rate(qualify.extract_fields(answers(**kw)), c or cfg(), suppressed=suppressed)


def test_hot_needs_area_job_soon_and_budget():
    rating, reasons = _rate()
    assert rating == qualify.HOT
    assert "in your area (95014)" in reasons


def test_out_of_area_is_cold():
    assert _rate(zip_code="10001")[0] == qualify.COLD


def test_unwanted_job_is_cold():
    assert _rate(**{"what_type_of_project_is_this?": "Roof repair"})[0] == qualify.COLD


def test_budget_under_floor_is_cold():
    assert _rate(**{"what_is_your_budget?": "Under $10k"})[0] == qualify.COLD


def test_start_within_3_months_is_hot_and_far_start_is_cold():
    # Owner decision 2026-12-16: the hot window is 3 months, matching the form.
    assert _rate(**{"when_do_you_want_to_start?": "1-3 months"})[0] == qualify.HOT
    assert _rate(**{"when_do_you_want_to_start?": "3-6 months"})[0] == qualify.COLD
    assert _rate(**{"when_do_you_want_to_start?": "More than 6 months"})[0] == qualify.COLD


def test_owner_alert_goes_out_as_plain_text():
    from unittest.mock import AsyncMock, patch
    send = AsyncMock()
    with patch("app.worker.send_telegram_report", send):
        run(pipeline._prod_notify("New HOT lead: jo_smith@example.com"))
    send.assert_awaited_once()
    assert send.await_args.kwargs.get("parse_mode") is None


def test_rejected_markdown_report_is_resent_as_plain_text():
    from unittest.mock import patch
    from app import worker
    sent = []

    class _Resp:
        def __init__(self, code):
            self.status_code, self.text = code, ""

    class _Client:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def post(self, url, data):
            sent.append(dict(data))
            return _Resp(400 if "parse_mode" in data else 200)

    with patch.object(worker, "_TG_TOKEN", "t"), patch.object(worker, "_TG_CHAT_ID", "1"), \
         patch.object(worker.httpx, "AsyncClient", _Client):
        run(worker.send_telegram_report("lead from jo_smith"))
    assert len(sent) == 2
    assert sent[0]["parse_mode"] == "Markdown" and "parse_mode" not in sent[1]
    assert sent[1]["text"] == "lead from jo_smith"


def test_unknown_budget_blocks_hot_unless_client_allows_it():
    assert _rate(**{"what_is_your_budget?": "Not sure"})[0] == qualify.WARM
    assert _rate(cfg(require_budget_for_hot=False),
                 **{"what_is_your_budget?": "Not sure"})[0] == qualify.HOT


def test_renter_is_never_hot():
    assert _rate(**{"are_you_the_homeowner?": "No"})[0] == qualify.WARM


def test_suppressed_number_is_cold():
    assert _rate(suppressed=True) == (qualify.COLD, ["asked not to be contacted"])


# ── Consent and the contact gate ─────────────────────────────────────────

def test_consent_fails_closed():
    c = cfg()
    assert not contact.consent_status([], c)["has_consent"]
    assert not contact.consent_status([{"key": "contact_consent", "checked": False}], c)["has_consent"]
    assert not contact.consent_status([{"key": "other_box", "checked": True}], c)["has_consent"]
    assert not contact.consent_status([{"key": "contact_consent", "checked": True}],
                                      cfg(consent_checkbox_key=""))["has_consent"]
    assert contact.consent_status([{"key": "contact_consent", "checked": True}], c)["has_consent"]


def test_contact_hours_follow_client_timezone():
    c = cfg()
    assert contact.in_contact_hours(T0, c)
    assert not contact.in_contact_hours(NIGHT, c)
    nxt = contact.next_contact_time(NIGHT, c)
    assert nxt == datetime(2026, 12, 9, 17, 0, tzinfo=timezone.utc)


def test_contact_window_is_clamped_to_safe_hours():
    assert cfg(contact_start_hour=5, contact_end_hour=23).contact_window() == (8, 21)


def _decide(lead=None, c=None, now=T0, suppressed=False, gate=None, consent=True):
    c = c or cfg()

    async def is_sup(p):
        return suppressed

    if lead is None:
        lead = {"phone": "+14085550101", "intake_key": "k", "rating": "hot"}
    lead["_consent"] = {"has_consent": consent, "why": "test"}
    return run(contact.decide_contact(lead, c, now, is_sup, gate))


def test_v1_never_auto_sends():
    async def yes(*a):
        return True
    d = _decide(c=cfg(auto_channels=["sms"]), gate=yes)
    assert d.action == contact.SEND_BY_HAND
    assert "no automated channel set up for this client" in d.reasons


def test_auto_send_needs_every_check(monkeypatch):
    """With a fake channel registered, each missing check still blocks it."""
    async def fake_sender(lead, text):
        return True

    async def yes(*a):
        return True

    async def no(*a):
        return False

    monkeypatch.setitem(contact.AUTO_CHANNELS, "sms", fake_sender)
    c = cfg(auto_channels=["sms"])
    assert _decide(c=c, gate=yes).action == contact.AUTO_SEND
    assert _decide(c=c, gate=yes, consent=False).action == contact.SEND_BY_HAND
    assert _decide(c=c, gate=yes, now=NIGHT).action == contact.SEND_BY_HAND
    assert _decide(c=c, gate=no).action == contact.SEND_BY_HAND
    assert _decide(c=c, gate=None).action == contact.SEND_BY_HAND
    assert _decide(c=cfg(), gate=yes).action == contact.SEND_BY_HAND
    assert _decide(c=c, gate=yes, suppressed=True).action == contact.NO_CONTACT


def test_opted_out_or_unreachable_is_no_contact():
    assert _decide(lead={"opted_out_at": "x", "phone": "+1"}).action == contact.NO_CONTACT
    assert _decide(lead={}).action == contact.NO_CONTACT


def test_suppression_lookup_error_fails_closed():
    async def boom(p):
        raise RuntimeError("db down")
    lead = {"phone": "+14085550101", "_consent": {}}
    d = run(contact.decide_contact(lead, cfg(), T0, boom, None))
    assert d.action == contact.NO_CONTACT


def test_draft_reply_names_client_and_has_opt_out():
    f = qualify.extract_fields(answers())
    text = contact.draft_reply(f, qualify.HOT, cfg(booking_url="https://example.com/book"))
    assert text.startswith("Hi Jordan, this is Test Builders (fictional).")
    assert "https://example.com/book" in text and text.endswith("Reply STOP to opt out.")


# ── Meta webhook pieces ──────────────────────────────────────────────────

def test_signature_fails_closed_without_secret(monkeypatch):
    monkeypatch.delenv("META_APP_SECRET", raising=False)
    assert not meta.signature_valid(b"{}", "sha256=abc")


def test_signature_checks_hmac(monkeypatch):
    monkeypatch.setenv("META_APP_SECRET", "s3cret")
    body = b'{"object":"page"}'
    good = "sha256=" + hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
    assert meta.signature_valid(body, good)
    assert not meta.signature_valid(body + b" ", good)
    assert not meta.signature_valid(body, "")


def test_verify_handshake(monkeypatch):
    monkeypatch.delenv("META_WEBHOOK_VERIFY_TOKEN", raising=False)
    assert meta.verify_subscription("subscribe", "", "42") is None
    monkeypatch.setenv("META_WEBHOOK_VERIFY_TOKEN", "tok")
    assert meta.verify_subscription("subscribe", "tok", "42") == "42"
    assert meta.verify_subscription("subscribe", "bad", "42") is None


def test_parse_webhook_keeps_only_leadgen():
    payload = {"object": "page", "entry": [{"id": "123456789", "changes": [
        {"field": "leadgen", "value": {"leadgen_id": "555", "page_id": "123456789", "form_id": "9"}},
        {"field": "feed", "value": {}}]}]}
    assert meta.parse_webhook(payload) == [{"leadgen_id": "555", "page_id": "123456789",
                                            "form_id": "9", "ad_id": "", "created_time": ""}]
    assert meta.parse_webhook({"object": "user"}) == []


def test_graph_answers_and_consent():
    g = {"field_data": [{"name": "full_name", "values": ["Jordan Sample"]},
                        {"name": "services", "values": ["a", "b"]}],
         "custom_disclaimer_responses": [{"checkbox_key": "contact_consent", "is_checked": "1"}]}
    assert meta.answers_from_graph(g) == {"full_name": "Jordan Sample", "services": "a, b"}
    assert meta.consent_from_graph(g)[0]["checked"] is True


def test_page_token_only_for_numeric_page_ids(monkeypatch):
    monkeypatch.setenv("META_PAGE_TOKEN_123456789", "tkn")
    assert meta.page_token_for("123456789") == "tkn"
    assert meta.page_token_for("../etc") == ""


# ── Pipeline ─────────────────────────────────────────────────────────────

def _process(h, key="meta:1", c=None, consent=True, **kw):
    return run(pipeline.process_lead(
        h.deps, c or cfg(), intake_key=key, answers=answers(**kw),
        consent=[{"key": "contact_consent", "checked": consent}]))


def test_lead_is_stored_rated_and_owner_alerted():
    h = harness()
    out = _process(h)
    lead = out["lead"]
    assert out["created"] and lead["rating"] == "hot"
    assert lead["phone"] == "+14085550101"
    assert lead["reply_draft"].startswith("Hi Jordan")
    assert lead["reply_decision"].startswith("send_by_hand")
    assert json.loads(lead["consent_json"])["has_consent"] is True
    assert len(h.alerts) == 1 and "HOT" in h.alerts[0]


def test_repeat_delivery_is_idempotent():
    h = harness()
    first = _process(h)
    again = _process(h)
    assert not again["created"] and again["lead"]["id"] == first["lead"]["id"]
    assert len(h.alerts) == 1


def test_suppressed_lead_gets_no_draft():
    h = harness()
    h.suppressed.add("+14085550101")
    lead = _process(h)["lead"]
    assert lead["rating"] == "cold" and lead["reply_draft"] == ""
    assert "Don't contact" in h.alerts[0]


def test_after_hours_reply_waits():
    h = harness(now=NIGHT)
    lead = _process(h)["lead"]
    assert "outside contact hours" in lead["reply_decision"]
    assert "after contact hours open" in h.alerts[0]


def test_auto_send_path_records_first_reply(monkeypatch):
    sent = []

    async def fake_sender(lead, text):
        sent.append(text)
        return True

    monkeypatch.setitem(contact.AUTO_CHANNELS, "sms", fake_sender)
    c = cfg(auto_channels=["sms"])
    h = harness(c, approve=True)
    lead = _process(h, c=c)["lead"]
    assert sent and lead["first_reply_at"]


def test_failed_auto_send_falls_back_to_by_hand(monkeypatch):
    async def broken(lead, text):
        raise RuntimeError("provider down")

    monkeypatch.setitem(contact.AUTO_CHANNELS, "sms", broken)
    c = cfg(auto_channels=["sms"])
    h = harness(c, approve=True)
    lead = _process(h, c=c)["lead"]
    assert not lead["first_reply_at"] and "automatic send failed" in lead["reply_decision"]


def test_stages_booking_outcome_and_opt_out():
    h = harness()
    lid = _process(h)["lead"]["id"]
    h.clock[0] = T0 + timedelta(minutes=5)
    assert run(pipeline.mark_replied(h.deps, lid))
    assert run(pipeline.record_booking(h.deps, lid, "Thu 10 AM"))
    run(pipeline.record_outcome(h.deps, lid, "attended"))
    with pytest.raises(ValueError):
        run(pipeline.record_outcome(h.deps, lid, "great"))
    lead = run(store.get_lead(h.query, lid))
    assert lead["booking_slot"] == "Thu 10 AM" and lead["outcome"] == "attended"

    lid2 = _process(h, key="meta:2", phone_number="408-555-0102")["lead"]["id"]
    assert run(pipeline.record_opt_out(h.deps, lid2, "replied STOP"))
    assert "+14085550102" in h.suppressed
    assert not run(pipeline.record_booking(h.deps, lid2, "Fri"))


def test_booking_counts_as_reached():
    h = harness()
    lid = _process(h)["lead"]["id"]
    run(pipeline.record_booking(h.deps, lid, "Thu"))
    assert run(store.get_lead(h.query, lid))["first_reply_at"]


def test_update_lead_refuses_unknown_columns():
    h = harness()
    lid = _process(h)["lead"]["id"]
    with pytest.raises(ValueError):
        run(store.update_lead(h.query, lid, rating="hot"))


def test_meta_notification_routes_by_page_and_dedupes():
    h = harness()
    graph = {"field_data": [{"name": k, "values": [v]} for k, v in answers().items()],
             "custom_disclaimer_responses": [{"checkbox_key": "contact_consent", "is_checked": "0"}],
             "form_id": "9"}

    async def http_get(url, params):
        return graph

    note = {"leadgen_id": "555", "page_id": "123456789", "form_id": "9"}
    import os
    os.environ["META_PAGE_TOKEN_123456789"] = "tkn"
    try:
        out = run(pipeline.process_meta_notification(h.deps, note, http_get=http_get))
        assert out["status"] == "processed" and out["rating"] == "hot"
        assert run(pipeline.process_meta_notification(h.deps, note, http_get=http_get))["status"] == "duplicate"
        other = run(pipeline.process_meta_notification(h.deps, {**note, "page_id": "999"}))
        assert other["status"] == "unmapped_page"
    finally:
        os.environ.pop("META_PAGE_TOKEN_123456789", None)
    lead = run(store.get_lead_by_key(h.query, "meta:555"))
    assert json.loads(lead["consent_json"])["has_consent"] is False


def test_meta_notification_without_token_alerts_owner(monkeypatch):
    monkeypatch.delenv("META_PAGE_TOKEN_123456789", raising=False)
    h = harness()
    out = run(pipeline.process_meta_notification(
        h.deps, {"leadgen_id": "556", "page_id": "123456789"}))
    assert out["status"] == "fetch_failed" and "Leads Center" in h.alerts[0]


def test_client_leads_never_touch_prospect_tables():
    h = harness()
    _process(h)
    tables = {r["name"] for r in run(h.query(
        "SELECT name FROM sqlite_master WHERE type='table'", (), fetchall=True))}
    assert tables == {"clients", "client_leads", "client_lead_deletions", "sqlite_sequence"}


# ── Report ───────────────────────────────────────────────────────────────

def test_report_uses_denominators_and_never_infers_attendance():
    h = harness()
    a = _process(h, key="meta:1")["lead"]["id"]
    _process(h, key="meta:2", zip_code="10001", phone_number="408-555-0102")
    run(pipeline.record_booking(h.deps, a, "Thu"))
    r = run(report.client_report(h.query, 7, now=T0 + timedelta(days=1), spend=300.0))
    assert r["leads"] == 2 and r["booked"] == 1 and r["attended"] == 0
    assert r["cost_per_lead"] == 150.0 and r["cost_per_booked"] == 300.0
    text = report.to_text(r)
    assert "Booked: 1 of 2 leads" in text and "Attended: 0 of 1 booked visits" in text
    assert "DEMO" not in text


def test_report_window_excludes_old_leads_and_unknown_client():
    h = harness()
    _process(h)
    assert run(report.client_report(h.query, 7, now=T0 + timedelta(days=30)))["leads"] == 0
    assert run(report.client_report(h.query, 999, now=T0)) is None


def test_html_report_escapes_lead_text():
    h = harness()
    _process(h, full_name="<script>x</script> Sample")
    page = report.to_html(run(report.client_report(h.query, 7, now=T0 + timedelta(hours=1))))
    assert "<script>x" not in page


# ── Demo ─────────────────────────────────────────────────────────────────

def test_demo_runs_offline_and_is_labelled():
    out = demo.run_demo_sync()
    r = out["report"]
    assert r["is_demo"] and r["leads"] == 6
    # "1-3 months" + $50k budget (demo:6) is hot under the 3-month window.
    assert r["by_rating"] == {"hot": 3, "warm": 1, "cold": 2}
    assert r["booked"] == 2 and r["attended"] == 1 and r["opted_out"] == 1
    assert report.to_text(r).startswith("DEMO REPORT")
    assert "DEMO: sample data" in report.to_html(r)
    assert len(out["alerts"]) == 6 and all(a.startswith("[DEMO]") for a in out["alerts"])
    for lead in out["leads"]:
        assert lead["phone"][5:8] == "555" and lead["phone"][8:10] == "01"   # fictional range
        assert not lead["email"] or lead["email"].endswith("@example.com")


def test_schema_has_client_engine_tables():
    from app.core._db_base import CANONICAL_SCHEMA_SQL
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript(CANONICAL_SCHEMA_SQL)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(clients)")}
    assert "engine_config" in cols
    lead_cols = {r[1] for r in conn.execute("PRAGMA table_info(client_leads)")}
    assert {"intake_key", "consent_json", "rating", "booked_at", "opted_out_at"} <= lead_cols


# ── Faults found by the 22 Dec ads test ──────────────────────────────────

@pytest.mark.parametrize("raw,owns", [
    ("No, I rent", False), ("I rent", False), ("Renting", False), ("No", False),
    ("no_,_i_rent", False), ("I'm a tenant", False), ("I don't own it", False),
    ("Yes", True), ("Yes, I own it", True), ("I own", True), ("Homeowner", True), ("I'm the owner", True),
    ("I own it and rent it out", True), ("My parents do", None), ("", None)])
def test_homeowner_status(raw, owns):
    assert qualify.homeowner_status(raw) is owns


@pytest.mark.parametrize("raw", ["No, I rent", "My parents do"])
def test_renter_or_unclear_owner_is_never_hot(raw):
    assert _rate(**{"are_you_the_homeowner?": raw})[0] == qualify.WARM


@pytest.mark.parametrize("job", ["Something else", "Other", "something_else"])
def test_open_job_answer_is_warm_and_not_named_in_the_draft(job):
    a = answers(**{"what_type_of_project_is_this?": job})
    f = qualify.extract_fields(a)
    assert qualify.rate(f, cfg())[0] == qualify.WARM
    assert "about your project." in contact.draft_reply(f, qualify.WARM, cfg())


def test_later_start_gets_a_keep_in_touch_draft_not_a_decline():
    f = qualify.extract_fields(answers(**{"when_do_you_want_to_start?": "3-6 months"}))
    text = contact.draft_reply(f, qualify.rate(f, cfg())[0], cfg())
    assert "check back closer" in text and "take on" not in text
    assert text.endswith("Reply STOP to opt out.")


def test_out_of_area_later_start_is_still_declined():
    f = qualify.extract_fields(answers(zip_code="10001",
                                       **{"when_do_you_want_to_start?": "3-6 months"}))
    assert "take on" in contact.draft_reply(f, qualify.rate(f, cfg())[0], cfg())


@pytest.mark.parametrize("style", [str, lambda k: k.lower().replace(" ", "_")])
def test_orova_sample_form_rates_hot_without_a_field_map(style):
    form = {"Full name": "Jordan Sample", "Phone number": "(408) 555-0101", "Zip code": "95014",
            "What would you like done?": "Kitchen remodel",
            "When would you like to start?": "Within 30 days",
            "What do you expect the project to cost?": "$25,000-$50,000"}
    f = qualify.extract_fields({style(k): v for k, v in form.items()})
    assert qualify.rate(f, cfg())[0] == qualify.HOT
