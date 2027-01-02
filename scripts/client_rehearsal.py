#!/usr/bin/env python3
"""Fake-client rehearsal: one made-up remodeler, lead form to weekly report.

Runs the real app routes and the real database code against a throwaway
database. The network is blocked, `.env` is never read, and Meta is faked, so
nothing reaches a person, Meta, Drive or Telegram. All names are invented and
all phone numbers are in the 555-01xx range reserved for fiction.

    python scripts/client_rehearsal.py

It prints what works and what doesn't. It is a report, not a test gate: it
always exits 0 unless the rehearsal itself crashes. It says nothing about a
real Meta page (permissions, form approval, delivery); only a live test lead
can show that.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import os
import socket
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = tempfile.mkdtemp(prefix="orova-rehearsal-")
KEY, APP_SECRET, PAGE = "rehearsal-key", "rehearsal-secret", "100000000000001"

# Before any app import: nothing from the real environment may leak in.
for name in list(os.environ):
    if name.startswith(("TELEGRAM", "GOOGLE", "META_", "RETELL", "REDIS", "DASHBOARD")):
        os.environ.pop(name)
os.environ.update(PYTHON_DOTENV_DISABLED="1", DATA_DIR=SCRATCH, DASHBOARD_API_KEY=KEY,
                  META_APP_SECRET=APP_SECRET, ZERO_BUDGET_MODE="1", CALLS_AUTOPILOT="0")

BLOCKED: list[str] = []
_real_connect = socket.socket.connect


def _no_network(self, address):
    if self.family == socket.AF_UNIX or str(address[0]) in ("127.0.0.1", "::1"):
        return _real_connect(self, address)
    BLOCKED.append(str(address[0]))
    raise OSError("network blocked during rehearsal")


socket.socket.connect = _no_network
sys.path.insert(0, str(ROOT))
logging.disable(logging.CRITICAL)

from fastapi.testclient import TestClient  # noqa: E402

from app import main, worker  # noqa: E402
from app.client_engine import meta, qualify  # noqa: E402
from app.core.database import DatabaseManager  # noqa: E402

ALERTS: list[str] = []
GRAPH: dict[str, dict] = {}


async def _capture_alert(text, **_kwargs):
    ALERTS.append(text)


_real_fetch = meta.fetch_lead


async def _fake_fetch(leadgen_id, page_id, http_get=None):
    async def graph(_url, _params):
        return GRAPH[leadgen_id]
    return await _real_fetch(leadgen_id, page_id, http_get=graph)


worker.send_telegram_report = _capture_alert
meta.fetch_lead = _fake_fetch
DatabaseManager()
api = TestClient(main.app)
AUTH = {"X-API-Key": KEY}

# The four questions in the remodeler playbook (ads/02-remodelers.md).
AREA_Q = "is_the_project_in_king_or_pierce_county?"
JOB_Q = "what_would_you_like_done?"
WHEN_Q = "when_would_you_like_to_start?"
COST_Q = "what_do_you_expect_it_to_cost?"


def form(name, phone, area="Yes", job="Kitchen", when="Within 30 days",
         cost="$30,000 to $60,000", email=""):
    return {"full_name": name, "phone_number": phone, "email": email, AREA_Q: area,
            JOB_Q: job, WHEN_Q: when, COST_Q: cost}


def say(title):
    print(f"\n== {title}")


def check(ok, text):
    print(f"  [{'OK ' if ok else 'GAP'}] {text}")


def leads(where="1=1", params=()):
    async def run():
        rows = await DatabaseManager.query(
            f"SELECT * FROM client_leads WHERE {where} ORDER BY id",  # noqa: S608 — literals only
            params, fetchall=True)
        return [dict(r) for r in rows]
    return asyncio.run(run())


def webhook(leadgen_id, answers, ticked=True, secret=APP_SECRET):
    GRAPH[leadgen_id] = {
        "id": leadgen_id, "created_time": "2027-01-04T17:00:00+0000",
        "field_data": [{"name": k, "values": [v]} for k, v in answers.items() if v],
        "custom_disclaimer_responses": [{"checkbox_key": "contact_ok",
                                         "is_checked": "1" if ticked else "0"}],
    }
    body = json.dumps({"object": "page", "entry": [{"id": PAGE, "changes": [
        {"field": "leadgen", "value": {"leadgen_id": leadgen_id, "page_id": PAGE,
                                       "form_id": "200000000000001"}}]}]}).encode()
    signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return api.post("/api/meta/leadgen/webhook", content=body,
                    headers={"X-Hub-Signature-256": signature})


def onboard():
    say("1. Onboarding: create the client and its lead settings")
    made = api.post("/api/clients", headers=AUTH, json={
        "name": "Example Remodeling (fictional)", "niche": "remodeling",
        "location": "King County, WA"}).json()["client"]
    real = asyncio.run(DatabaseManager.query(
        "SELECT MAX(id) AS id FROM clients", fetchone=True))["id"]
    check(made["id"] == real, f"add-client reply gives id {made['id']}; the stored id is {real}")
    settings = {"meta_page_id": PAGE, "timezone": "America/Los_Angeles",
                "service_areas": ["King County", "Pierce County"],
                "job_types": ["kitchen remodel", "bathroom remodel"], "min_budget": 15000,
                "consent_checkbox_key": "contact_ok", "consent_text_version": "v1"}
    r = api.post(f"/api/client-engine/clients/{real}/config", headers=AUTH, json=settings)
    check(r.status_code == 200, f"lead settings saved (HTTP {r.status_code}); no screen for this")
    return real


def intake(client_id):
    say("2. Meta lead arrives (signed webhook, faked Graph answer)")
    r = webhook("3000000000001", form("Jordan Sample", "206-555-0101"))
    check(r.status_code == 200, f"signed webhook accepted (HTTP {r.status_code})")
    r = webhook("3000000000009", form("Forged Lead", "206-555-0199"), secret="wrong")
    check(r.status_code == 403, f"forged signature refused (HTTP {r.status_code})")
    webhook("3000000000002", form("Riley Example", "206-555-0102"))
    stored = leads("intake_key = 'meta:3000000000002'")
    check(bool(stored), "with no Page token: lead not stored in Nova, only an alert with the "
                        "Meta lead id" if not stored else "lead stored with no Page token")


def intake_with_token(client_id):
    os.environ[f"META_PAGE_TOKEN_{PAGE}"] = "fake-page-token"
    webhook("3000000000001", form("Jordan Sample", "206-555-0101"))
    webhook("3000000000001", form("Jordan Sample", "206-555-0101"))
    rows = leads("intake_key = 'meta:3000000000001'")
    check(len(rows) == 1, f"same lead delivered twice is stored once ({len(rows)} row)")
    consent = json.loads(rows[0]["consent_json"])
    check(consent["has_consent"] and consent["text_version"] == "v1",
          "consent tick and wording version stored with the lead")
    check(bool(ALERTS) and "Jordan" in ALERTS[-1], "owner alert written (goes to Mark's Telegram, "
          "not the client)")


def field_mapping(client_id):
    say("3. Field mapping: each trade playbook's questions, as rated today")
    base = dict(service_areas=["king county"], min_budget=0, require_budget_for_hot=False)
    trades = {
        "remodeler": (["kitchen remodel", "bathroom remodel"],
                      {JOB_Q: "Both", WHEN_Q: "Within 30 days", COST_Q: "Under $15,000"}),
        "custom builder": (["custom home"], {
            "where_are_you_with_land?": "Have it", "when_do_you_hope_to_start?": "Within 6 months",
            "what_do_you_expect_the_build_to_cost,_not_counting_land?": "$800,000+"}),
        "pool builder": (["pool"], {
            "what_are_you_planning?": "New inground pool",
            "when_would_you_like_to_swim?": "This summer",
            "what_do_you_expect_the_whole_project_to_cost?": "$80,000 to $120,000"}),
        "HVAC": (["replacement"], {
            "what_do_you_need?": "Replace a system", "is_the_system_working_now?": "No",
            "when_do_you_want_it_done?": "This week"}),
    }
    for trade, (jobs, answers) in trades.items():
        cfg = qualify_config(job_types=jobs, **base)
        fields = qualify.extract_fields({"full_name": "A B", "is_the_project_in_king_county?": "Yes",
                                         **answers})
        read = [k for k in ("job_type", "timeline", "budget") if fields[k]]
        asked = ["job_type", "timeline"] + ([] if trade == "HVAC" else ["budget"])
        missed = [k for k in asked if k not in read]
        rating, reasons = qualify.rate(fields, cfg)
        check(not missed, f"{trade}: rated {rating.upper()}; not read without a field map: "
                          f"{', '.join(missed) or 'nothing'}")
    cfg = qualify_config(job_types=["kitchen remodel", "bathroom remodel"], min_budget=15000)
    both = qualify.extract_fields(form("A B", "206-555-0100", job="Both"), {"budget": COST_Q})
    rating, reasons = qualify.rate(both, cfg)
    check(rating != "cold", f"remodeler 'Both' with the budget mapped: {rating.upper()} "
                            f"({'; '.join(reasons)})")
    r = api.post(f"/api/client-engine/clients/{client_id}/config", headers=AUTH,
                 json={"field_map": {"budget": COST_Q}})
    check(r.status_code == 200, "budget question mapped for this client; used from here on")


def qualify_config(**kwargs):
    from app.client_engine.config import ClientConfig
    return ClientConfig(client_id=1, business_name="Example", **kwargs)


def durability(client_id):
    say("4. Durable storage")
    before = len(leads())
    from app.skills.vault_skill import _sqlite_ok
    import sqlite3
    copy = os.path.join(SCRATCH, "copy.db")
    src, dst = sqlite3.connect(os.path.join(SCRATCH, "orova.db")), sqlite3.connect(copy)
    with dst:
        src.backup(dst)
    kept = dst.execute("SELECT COUNT(*) FROM client_leads").fetchone()[0]
    src.close()
    dst.close()
    check(_sqlite_ok(Path(copy)) and kept == before,
          f"a database snapshot (what Drive backup uploads) holds all {before} client leads")
    check(False, "that hourly Drive snapshot is the only second copy: a restart can lose "
                 "up to an hour of leads (Meta's Leads Center keeps them about 90 days)")


def opt_out(client_id):
    say("5. Opt-out")
    webhook("3000000000003", form("Casey Placeholder", "206-555-0103"))
    lead_id = leads("intake_key = 'meta:3000000000003'")[0]["id"]
    api.post(f"/api/client-engine/leads/{lead_id}/opt-out", headers=AUTH)
    webhook("3000000000004", form("Casey Placeholder", "(206) 555-0103"))
    again = leads("intake_key = 'meta:3000000000004'")[0]
    check(again["reply_decision"].startswith("no_contact") and not again["reply_draft"],
          "same phone signing up again gets no reply draft")
    webhook("3000000000005", form("Morgan Fiction", "", email="morgan@example.com"))
    first = leads("intake_key = 'meta:3000000000005'")[0]
    api.post(f"/api/client-engine/leads/{first['id']}/opt-out", headers=AUTH)
    webhook("3000000000006", form("Morgan Fiction", "", email="morgan@example.com"))
    again = leads("intake_key = 'meta:3000000000006'")[0]
    check(again["reply_decision"].startswith("no_contact"),
          "an email-only lead who opted out stays blocked on a new sign-up")
    check(False, "a STOP text goes to the client's phone; someone must record it in Nova by hand")


def delete(client_id):
    say("6. Delete a person's data")
    lead_id = leads("intake_key = 'meta:3000000000001'")[0]["id"]
    r = api.delete(f"/api/client-engine/leads/{lead_id}", headers=AUTH)
    gone = not leads("id = ?", (lead_id,))
    check(gone, f"delete request for one lead: HTTP {r.status_code}, "
                f"{'removed' if gone else 'still stored'}")


def stages_and_report(client_id):
    say("7. Record what happened, then the weekly report")
    webhook("3000000000007", form("Avery Testcase", "206-555-0107", when="1 to 3 months"))
    webhook("3000000000008", form("Taylor Madeup", "206-555-0108", area="No"))
    first = leads("intake_key = 'meta:3000000000001'")[0]["id"]
    for path, body in (("replied", {}), ("booked", {"slot": "Thu 10:00"}),
                       ("outcome", {"outcome": "attended"})):
        api.post(f"/api/client-engine/leads/{first}/{path}", headers=AUTH, json=body)
    r = api.get(f"/api/client-engine/clients/{client_id}/report?days=7&spend=450&format=text",
                headers=AUTH)
    check(r.status_code == 200, f"report built (HTTP {r.status_code}); it is not sent to anyone")
    print("\n" + "\n".join("    " + line for line in r.text.splitlines()))
    say("A hot lead's alert and reply draft, as written")
    hot = next((a for a in ALERTS if a.startswith("New HOT lead")), "no hot lead alert")
    print("\n".join("    " + line for line in hot.splitlines()))
    check(False, "no way to mark a Meta test lead, so test leads count in the client's report")
    check(False, "replied, booked, outcome and opt-out have no screen or Telegram command")


if __name__ == "__main__":
    cid = onboard()
    intake(cid)
    intake_with_token(cid)
    field_mapping(cid)
    durability(cid)
    opt_out(cid)
    delete(cid)
    stages_and_report(cid)
    print(f"\nOutbound network attempts blocked: {len(BLOCKED)}. Throwaway database: {SCRATCH}")
