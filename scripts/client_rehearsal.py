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
from contextlib import closing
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
from app.client_engine import commands, durable, meta, pipeline, qualify  # noqa: E402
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


class FakeDrive:
    """The second copy, in memory: what DriveCopy would write to Drive."""
    leads: dict = {}
    tombstones: dict = {}

    async def save(self, lead):
        self.leads[durable.record_key(lead["intake_key"])] = dict(lead)
        return True

    async def delete(self, key, tombstone):
        self.tombstones[key] = tombstone
        self.leads.pop(key, None)
        return True

    async def load(self):
        return ([("deleted", k, v) for k, v in self.tombstones.items()]
                + [("lead", k, v) for k, v in self.leads.items()])


durable.DriveCopy.save = FakeDrive.save
durable.DriveCopy.delete = FakeDrive.delete
durable.DriveCopy.load = FakeDrive.load
durable.DriveCopy.leads, durable.DriveCopy.tombstones = FakeDrive.leads, FakeDrive.tombstones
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
    say("3. Field mapping: the remodeler playbook's form, no per-client map")
    cfg = qualify_config(service_areas=["king county"], min_budget=15000,
                         job_types=["kitchen remodel", "bathroom remodel"])
    for label, answers, want in (
            ("kitchen, within 30 days, $30-60k", form("A B", "206-555-0100"), "hot"),
            ("'Both'", form("A B", "206-555-0100", job="Both"), "hot"),
            ("budget not sure", form("A B", "206-555-0100", cost="Not sure yet"), "warm"),
            ("3 to 6 months", form("A B", "206-555-0100", when="3 to 6 months"), "cold"),
            ("outside the area", form("A B", "206-555-0100", area="No"), "cold")):
        rating = qualify.rate(qualify.extract_fields(answers), cfg)[0]
        check(rating == want, f"{label}: rated {rating.upper()}")


def qualify_config(**kwargs):
    from app.client_engine.config import ClientConfig
    return ClientConfig(client_id=1, business_name="Example", **kwargs)


def durability(client_id):
    say("4. Durable storage: the database is wiped, as by a restart")
    before = len(leads())
    asyncio.run(DatabaseManager.query("DELETE FROM client_leads"))
    asyncio.run(pipeline.restore_from_copy(pipeline.Deps()))
    check(len(leads()) == before,
          f"{len(leads())} of {before} leads came back from the copy written as each arrived")


def command(text):
    return asyncio.run(commands.handle_lead_command(text))


def opt_out(client_id):
    say("5. Opt-out")
    for first, second, label, phone, email in (
            ("3000000000003", "3000000000004", "same phone", "206-555-0103", ""),
            ("3000000000005", "3000000000006", "same email, no phone", "", "morgan@example.com")):
        webhook(first, form("Casey Placeholder", phone, email=email))
        lead_id = leads("intake_key = ?", (f"meta:{first}",))[0]["id"]
        api.post(f"/api/client-engine/leads/{lead_id}/opt-out", headers=AUTH)
        webhook(second, form("Casey Placeholder", phone, email=email))
        again = leads("intake_key = ?", (f"meta:{second}",))[0]
        check(again["reply_decision"].startswith("no_contact") and not again["reply_draft"],
              f"{label}: signing up again gets no reply draft")
    check(False, "a STOP text goes to the client's phone; someone must record it (no Telegram command)")


def delete(client_id):
    say("6. Delete a person's data")
    lead_id = leads("intake_key = 'meta:3000000000003'")[0]["id"]
    asked = command(f"/lead delete {client_id} {lead_id}")
    check("confirm" in asked and bool(leads("id = ?", (lead_id,))), "first /lead delete only asks")
    print("    " + command(f"/lead delete {client_id} {lead_id} yes"))
    check(not leads("id = ?", (lead_id,)), "confirmed delete removes the lead and its copy")
    webhook("3000000000003", form("Casey Placeholder", "206-555-0103"))
    asyncio.run(pipeline.restore_from_copy(pipeline.Deps()))
    check(not leads("intake_key = 'meta:3000000000003'"),
          "a retried delivery or a restore does not bring it back")
    import sqlite3

    from app.skills.vault_skill import _strip_client_leads
    copy = Path(SCRATCH, "backup.db")
    live, out = sqlite3.connect(Path(SCRATCH, "orova.db")), sqlite3.connect(copy)
    with out:
        live.backup(out)
    live.close()
    out.close()
    with closing(sqlite3.connect(copy)) as con:
        _strip_client_leads(con)
    raw = copy.read_bytes()
    check(b"Jordan Sample" not in raw and b"Example Remodeling" in raw,
          "what would be uploaded as a database backup holds no copied lead's details")


def stages_and_report(client_id):
    say("7. Record what happened, then the weekly report")
    webhook("3000000000007", form("Avery Testcase", "206-555-0107", when="1 to 3 months"))
    webhook("3000000000010", form("<test lead: dummy data for full_name>", "206-555-0110"))
    first = leads("intake_key = 'meta:3000000000001'")[0]["id"]
    print("    " + command(f"/lead replied {client_id} {first}"))
    print("    " + command(f"/lead booked {client_id} {first} Thu 10:00"))
    api.post(f"/api/client-engine/leads/{first}/outcome", headers=AUTH, json={"outcome": "attended"})
    r = api.get(f"/api/client-engine/clients/{client_id}/report?days=7&spend=450&format=text",
                headers=AUTH)
    total = len(leads("is_test = 0"))
    check(r.status_code == 200 and f"Leads: {total} (" in r.text,
          f"report counts {total} leads and leaves out the test lead; it is not sent to anyone")
    print("\n" + "\n".join("    " + line for line in r.text.splitlines()))
    say("A hot lead's alert and reply draft, as written")
    hot = next((a for a in ALERTS if a.startswith("New HOT lead")), "no hot lead alert")
    print("\n".join("    " + line for line in hot.splitlines()))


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
