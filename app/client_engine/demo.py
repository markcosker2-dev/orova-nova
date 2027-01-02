"""Demo mode: the whole client flow on fictional sample data.

Runs against a throwaway in-memory database with a fixed clock. Nothing leaves
the process: no production DB, no opt-out list writes, no Telegram, no Meta, no
messages. Every name is fictional, every phone number is in the 555-01xx range
reserved for fiction, and every email is @example.com. The report is stamped
DEMO everywhere it appears.

Use it to show a prospect what they would get, never as evidence of results.
"""
from __future__ import annotations

import asyncio
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.client_engine import durable, pipeline, report, store
from app.client_engine.config import ClientConfig

DEMO_CLIENT_ID = 1
DEMO_BUSINESS = "Sample Remodeling Co (fictional)"
DEMO_PAGE_ID = "000000000000001"
# Tuesday 8 Dec 2026, 9:00 AM Pacific. Fixed so the demo reads the same every run.
DEMO_START = datetime(2026, 12, 8, 17, 0, tzinfo=timezone.utc)


def memory_query():
    """A DatabaseManager.query look-alike over one in-memory SQLite connection."""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row

    async def query(sql: str, params: tuple = None, fetchone: bool = False,
                    fetchall: bool = False):
        cur = conn.cursor()
        try:
            cur.execute(sql, params or ())
            if fetchone:
                row = cur.fetchone()
                return dict(row) if row else None
            if fetchall:
                return [dict(r) for r in cur.fetchall()]
            conn.commit()
            return {"status": "ok", "rows_affected": cur.rowcount}
        except Exception:
            conn.rollback()
            raise

    return query


def demo_config() -> ClientConfig:
    return ClientConfig(
        client_id=DEMO_CLIENT_ID, business_name=DEMO_BUSINESS,
        timezone="America/Los_Angeles", meta_page_id=DEMO_PAGE_ID,
        service_zips=["95014", "95070", "95030", "94022", "94024"],
        job_types=["kitchen remodel", "bathroom remodel", "addition", "whole home remodel"],
        min_budget=15000, booking_url="",
        consent_checkbox_key="contact_consent", consent_text_version="demo-v1",
    )


def _form(name, phone, email, zip_code, job, timeline, budget, owner="Yes"):
    return {"full_name": name, "phone_number": phone, "email": email, "zip_code": zip_code,
            "what_type_of_project_is_this?": job, "when_do_you_want_to_start?": timeline,
            "what_is_your_budget?": budget, "are_you_the_homeowner?": owner}


def _consent(ticked: bool) -> list:
    return [{"key": "contact_consent", "checked": ticked, "raw": "1" if ticked else "0"}]


# (minutes after DEMO_START, key, answers, consent ticked)
SAMPLE_LEADS = [
    (0, "demo:1", _form("Jordan Sample", "(408) 555-0101", "jordan@example.com", "95014",
                        "Kitchen remodel", "As soon as possible", "$25,000 - $50,000"), True),
    (42, "demo:2", _form("Riley Example", "408-555-0102", "riley@example.com", "95070",
                         "Bathroom remodel", "1-3 months", "Not sure yet"), False),
    (95, "demo:3", _form("Casey Placeholder", "650-555-0103", "casey@example.com", "94110",
                         "Kitchen remodel", "Within 30 days", "$50k+"), True),
    (180, "demo:4", _form("Morgan Fiction", "408-555-0104", "", "95030",
                          "Bathroom remodel", "Just researching", "Under $10k"), False),
    # 10:30 PM Pacific: lands after contact hours.
    (810, "demo:5", _form("Avery Testcase", "408-555-0105", "avery@example.com", "94022",
                          "Whole home remodel", "Within 2 weeks", "$100,000+"), True),
    (1500, "demo:6", _form("Taylor Madeup", "408-555-0106", "taylor@example.com", "94024",
                           "Addition", "1-3 months", "$50,000 - $100,000"), False),
]


class _Clock:
    def __init__(self, start: datetime):
        self.t = start

    def __call__(self) -> datetime:
        return self.t


async def run_demo(spend: Optional[float] = None) -> dict:
    """Play the sample week. Returns the report, the owner alerts and the leads."""
    query = memory_query()
    await store.ensure_tables(query)
    await query("INSERT INTO clients (id, business_name, niche, target_location, is_active) "
                "VALUES (?, ?, ?, ?, 1)",
                (DEMO_CLIENT_ID, DEMO_BUSINESS, "remodeling", "Sample County, CA (fictional)"))
    cfg = demo_config()
    await store.save_config(query, cfg)

    alerts: list[str] = []
    suppressed: set[str] = set()
    clock = _Clock(DEMO_START)

    async def notify(text: str) -> None:
        alerts.append(text)

    async def is_suppressed(phone: str) -> bool:
        return phone in suppressed

    async def add_suppression(phone: str, reason: str) -> bool:
        suppressed.add(phone)
        return True

    async def no_approval(kind, params, reason) -> bool:
        return False

    async def is_email_suppressed(email: str) -> bool:
        return email in suppressed

    async def add_email_suppression(email: str, reason: str) -> bool:
        suppressed.add(email)
        return True

    deps = pipeline.Deps(query=query, is_suppressed=is_suppressed,
                         is_email_suppressed=is_email_suppressed,
                         add_email_suppression=add_email_suppression, copy=durable.NoCopy(),
                         add_suppression=add_suppression, notify=notify,
                         approval_gate=no_approval, now=clock, is_demo=True)

    ids = {}
    for minutes, key, answers, ticked in SAMPLE_LEADS:
        clock.t = DEMO_START + timedelta(minutes=minutes)
        result = await pipeline.process_lead(
            deps, cfg, intake_key=key, answers=answers, consent=_consent(ticked),
            source="demo", ids={"page_id": DEMO_PAGE_ID, "form_id": "demo-form"},
            submitted_at=store.utcnow_iso(clock.t))
        ids[key] = result["lead"]["id"]

    # Meta retries webhooks: the same lead again changes nothing and alerts nobody.
    clock.t = DEMO_START + timedelta(minutes=1)
    await pipeline.process_lead(deps, cfg, intake_key="demo:1", answers=SAMPLE_LEADS[0][2],
                                consent=_consent(True), source="demo")

    # What the client's team records afterwards (by hand, from their own phone).
    steps = [
        (4, "replied", "demo:1", None), (35, "booked", "demo:1", "Thu 10 Dec, 10:00 AM"),
        (70, "replied", "demo:2", None),
        (1215, "replied", "demo:5", None), (1230, "booked", "demo:5", "Fri 11 Dec, 2:00 PM"),
        (1560, "opt_out", "demo:6", "replied STOP"),
        (2880, "outcome", "demo:1", "attended"), (4380, "outcome", "demo:5", "no_show"),
    ]
    for minutes, action, key, arg in steps:
        clock.t = DEMO_START + timedelta(minutes=minutes)
        if action == "replied":
            await pipeline.mark_replied(deps, ids[key])
        elif action == "booked":
            await pipeline.record_booking(deps, ids[key], arg)
        elif action == "opt_out":
            await pipeline.record_opt_out(deps, ids[key], arg)
        else:
            await pipeline.record_outcome(deps, ids[key], arg)

    clock.t = DEMO_START + timedelta(days=6)
    r = await report.client_report(query, DEMO_CLIENT_ID, days=7, spend=spend, now=clock.t)
    leads = await store.leads_for_client(query, DEMO_CLIENT_ID)
    return {"report": r, "alerts": alerts, "leads": leads, "suppressed": sorted(suppressed)}


def run_demo_sync(spend: Optional[float] = None) -> dict:
    return asyncio.run(run_demo(spend=spend))
