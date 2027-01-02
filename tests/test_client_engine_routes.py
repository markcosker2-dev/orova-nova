"""Client Engine HTTP routes (ADR-0029), mounted on a bare FastAPI app with an
in-memory database, so nothing touches production or the network."""
import hashlib
import hmac
import json
from datetime import datetime, timezone

import pytest

pytest.importorskip("fastapi")
from fastapi import FastAPI, HTTPException, Request  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.client_engine import demo, durable, pipeline, store  # noqa: E402
from app.client_engine.routes import build_router  # noqa: E402

KEY = {"X-API-Key": "test-key"}
NOW = datetime(2026, 12, 8, 17, 0, tzinfo=timezone.utc)


async def fake_auth(request: Request):
    if request.headers.get("X-API-Key") != "test-key":
        raise HTTPException(status_code=403, detail="Unauthorized")
    return True


@pytest.fixture
def env():
    query = demo.memory_query()
    alerts, suppressed = [], set()

    async def notify(t):
        alerts.append(t)

    async def is_sup(p):
        return p in suppressed

    async def add_sup(p, r):
        suppressed.add(p)
        return True

    async def no_gate(*a):
        return False

    emails = set()

    async def is_email_sup(e):
        return e in emails

    async def add_email_sup(e, r):
        emails.add(e)
        return True

    def deps_factory():
        return pipeline.Deps(query=query, is_suppressed=is_sup, add_suppression=add_sup,
                             notify=notify, approval_gate=no_gate, now=lambda: NOW,
                             is_email_suppressed=is_email_sup,
                             add_email_suppression=add_email_sup, copy=durable.NoCopy())

    import asyncio

    async def setup():
        await store.ensure_tables(query)
        await query("INSERT INTO clients (id, business_name, is_active) VALUES (1, ?, 1), (2, ?, 1)",
                    ("Test Builders (fictional)", "Other Co (fictional)"))
    asyncio.run(setup())

    app = FastAPI()
    app.include_router(build_router(fake_auth, deps_factory))
    return {"client": TestClient(app), "alerts": alerts, "suppressed": suppressed, "query": query}


SETTINGS = {"meta_page_id": "123456789", "service_zips": ["95014"],
            "job_types": ["kitchen remodel"], "min_budget": 15000,
            "consent_checkbox_key": "contact_consent", "consent_text_version": "v1"}

LEAD = {"answers": {"full_name": "Jordan Sample", "phone_number": "408-555-0101",
                    "zip_code": "95014", "project_type": "Kitchen remodel",
                    "timeline": "ASAP", "budget": "$25,000+"},
        "consent": [{"key": "contact_consent", "checked": True}]}


def test_dashboard_routes_need_the_key(env):
    c = env["client"]
    assert c.post("/api/client-engine/clients/1/config", json=SETTINGS).status_code == 403
    assert c.get("/api/client-engine/demo").status_code == 403


def test_config_validates_and_saves(env):
    c = env["client"]
    assert c.post("/api/client-engine/clients/1/config", json=SETTINGS, headers=KEY).status_code == 200
    bad = c.post("/api/client-engine/clients/1/config", json={"auto_channels": ["sms"]}, headers=KEY)
    assert bad.status_code == 400   # automated channels can't be switched on from the API
    assert c.post("/api/client-engine/clients/99/config", json=SETTINGS, headers=KEY).status_code == 404
    clash = c.post("/api/client-engine/clients/2/config", json=SETTINGS, headers=KEY)
    assert clash.status_code == 409


def test_manual_lead_to_report(env):
    c = env["client"]
    c.post("/api/client-engine/clients/1/config", json=SETTINGS, headers=KEY)
    r = c.post("/api/client-engine/clients/1/leads", json=LEAD, headers=KEY)
    assert r.status_code == 200
    body = r.json()
    assert body["rating"] == "hot" and body["reply_draft"].startswith("Hi Jordan")
    lid = body["lead_id"]
    assert c.post(f"/api/client-engine/leads/{lid}/replied", headers=KEY).status_code == 200
    assert c.post(f"/api/client-engine/leads/{lid}/booked", json={"slot": "Thu 10 AM"},
                  headers=KEY).status_code == 200
    assert c.post(f"/api/client-engine/leads/{lid}/outcome", json={"outcome": "nope"},
                  headers=KEY).status_code == 400
    assert c.post(f"/api/client-engine/leads/{lid}/outcome", json={"outcome": "attended"},
                  headers=KEY).status_code == 200
    rep = c.get("/api/client-engine/clients/1/report?format=json", headers=KEY).json()
    assert rep["leads"] == 1 and rep["booked"] == 1 and rep["attended"] == 1
    assert "Booked: 1 of 1" in c.get("/api/client-engine/clients/1/report?format=text",
                                     headers=KEY).text
    assert c.post("/api/client-engine/leads/999/replied", headers=KEY).status_code == 404


def test_opt_out_blocks_booking(env):
    c = env["client"]
    c.post("/api/client-engine/clients/1/config", json=SETTINGS, headers=KEY)
    lid = c.post("/api/client-engine/clients/1/leads", json=LEAD, headers=KEY).json()["lead_id"]
    assert c.post(f"/api/client-engine/leads/{lid}/opt-out", headers=KEY).status_code == 200
    assert "+14085550101" in env["suppressed"]
    assert c.post(f"/api/client-engine/leads/{lid}/booked", json={"slot": "x"},
                  headers=KEY).status_code == 409


def test_meta_handshake(env, monkeypatch):
    c = env["client"]
    monkeypatch.setenv("META_WEBHOOK_VERIFY_TOKEN", "tok")
    ok = c.get("/api/meta/leadgen/webhook",
               params={"hub.mode": "subscribe", "hub.verify_token": "tok", "hub.challenge": "42"})
    assert ok.status_code == 200 and ok.text == "42"
    bad = c.get("/api/meta/leadgen/webhook",
                params={"hub.mode": "subscribe", "hub.verify_token": "no", "hub.challenge": "42"})
    assert bad.status_code == 403


def test_meta_webhook_rejects_unsigned(env, monkeypatch):
    monkeypatch.delenv("META_APP_SECRET", raising=False)
    r = env["client"].post("/api/meta/leadgen/webhook", content=b'{"object":"page"}',
                           headers={"x-hub-signature-256": "sha256=00"})
    assert r.status_code == 403


def test_meta_webhook_signed_lead_without_page_token_alerts_owner(env, monkeypatch):
    c = env["client"]
    c.post("/api/client-engine/clients/1/config", json=SETTINGS, headers=KEY)
    monkeypatch.setenv("META_APP_SECRET", "s3cret")
    monkeypatch.delenv("META_PAGE_TOKEN_123456789", raising=False)
    body = json.dumps({"object": "page", "entry": [{"id": "123456789", "changes": [
        {"field": "leadgen", "value": {"leadgen_id": "555", "page_id": "123456789"}}]}]}).encode()
    sig = "sha256=" + hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
    r = c.post("/api/meta/leadgen/webhook", content=body,
               headers={"x-hub-signature-256": sig, "content-type": "application/json"})
    assert r.status_code == 200 and r.json()["received"] == 1
    assert env["alerts"] and "Leads Center" in env["alerts"][-1]


def test_demo_page_is_labelled(env):
    page = env["client"].get("/api/client-engine/demo", headers=KEY)
    assert page.status_code == 200 and "DEMO: sample data" in page.text
    data = env["client"].get("/api/client-engine/demo?format=json", headers=KEY).json()
    assert data["report"]["is_demo"] and len(data["owner_alerts"]) == 6


def test_delete_route_needs_confirmation(env):
    c = env["client"]
    c.post("/api/client-engine/clients/1/config", headers=KEY, json=SETTINGS)
    lead_id = c.post("/api/client-engine/clients/1/leads", headers=KEY, json=LEAD).json()["lead_id"]
    url = f"/api/client-engine/clients/1/leads/{lead_id}"
    assert c.delete(url, headers=KEY).status_code == 400
    assert c.delete(f"/api/client-engine/clients/2/leads/{lead_id}?confirm={lead_id}",
                    headers=KEY).status_code == 404
    assert c.delete(url + f"?confirm={lead_id}", headers=KEY).status_code == 200
