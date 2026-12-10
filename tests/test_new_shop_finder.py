"""New-shop lead finder (10 Dec 2026). Fixtures only: no prospect data, no
network. Pins the filters, the drafts' compliance lines, dedupe, the daily
cap, and that the Telegram commands only record."""
import asyncio
import json
import sqlite3
from datetime import date, datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest

from app.core import event_log
from app.core.database import DatabaseManager
from app.skills import new_shop_finder as nsf

TODAY = date(2026, 12, 10)


def _row(**kw):
    base = {"businessname": "EXAMPLE ROOFING LLC", "specialtycode1desc": "ROOFING",
            "address1": "100 MAIN ST", "city": "KENT", "phonenumber": "2065550100",
            "contractorlicensenumber": "EXAMPRL000AA", "licenseeffectivedate": "2026-11-09T00:00:00.000",
            "primaryprincipalname": "SAMPLE, ALEX", "ubi": "000000001", "_window": "new"}
    base.update(kw)
    return base


# ── filters ────────────────────────────────────────────────────────────────

def test_trade_from_specialty_and_name():
    assert nsf.trade_of(_row()) == "roofing"
    assert nsf.trade_of(_row(specialtycode1desc="HVAC/REFRIGERATION", businessname="X LLC")) == "hvac"
    assert nsf.trade_of(_row(specialtycode1desc="GENERAL", businessname="ACME REMODELING")) == "remodel"
    assert nsf.trade_of(_row(specialtycode1desc="GENERAL", businessname="ACME HEATING")) == "hvac"
    assert nsf.trade_of(_row(specialtycode1desc="GENERAL", businessname="ACME LANDSCAPE")) == ""


def test_apartment_address_is_skipped():
    assert "apartment" in nsf.skip_reason(_row(address1="12 OAK AVE APT 4"))
    assert "apartment" in nsf.skip_reason(_row(address2="#201"))
    assert nsf.skip_reason(_row(address1="12 OAK AVE STE 4")) == ""


def test_windows_in_query():
    new = nsf.soql_where(nsf.WINDOWS[0], TODAY)
    grow = nsf.soql_where(nsf.WINDOWS[1], TODAY)
    assert "licenseeffectivedate >= '2026-09-09'" in new and "<= '2026-12-10T23:59:59'" in new
    assert "licenseeffectivedate >= '2025-06-10'" in grow and "<= '2026-06-11T23:59:59'" in grow
    assert "'SEATTLE'" in new and "ACTIVE" in new


def test_site_contacts_only_own_handles_and_emails():
    html = """
      <a href="https://instagram.com/acmeroofing">ig</a>
      <a href="https://instagram.com/webdesignagency">made by</a>
      <a href="https://facebook.com/acmeroofing">fb</a>
      <a href="mailto:office@acmeroofing.com">mail</a>
      <a href="mailto:hello@someagency.com">agency</a>"""
    c = nsf.site_contacts(html, "ACME ROOFING LLC", "https://acmeroofing.com")
    assert c["instagram"] == "acmeroofing"
    assert c["facebook"].endswith("/acmeroofing")
    assert c["email"] == "office@acmeroofing.com"


def test_site_contacts_accepts_published_gmail():
    html = '<p>Email us: acmeroofing@gmail.com</p>'
    c = nsf.site_contacts(html, "ACME ROOFING LLC", "https://acmeroofing.com")
    assert c["email"] == "acmeroofing@gmail.com"


# ── pitch and drafts ───────────────────────────────────────────────────────

def test_pitch_by_age():
    assert nsf.pitch_for(30).startswith("Never-Miss-A-Job")
    assert nsf.pitch_for(300).startswith("Meta leads") and "Ad Library" in nsf.pitch_for(300)


def test_dm_draft_has_no_link_price_or_number():
    lead = {"business": "EXAMPLE ROOFING LLC", "trade": "roofing", "window": "new", "city": "KENT"}
    d = nsf.dm_draft(lead)
    assert "Example Roofing" in d and "licence" in d and "OROVA" in d
    assert "http" not in d and "$" not in d and not any(ch.isdigit() for ch in d)


def test_email_draft_has_opt_out_identity_and_address(monkeypatch):
    lead = {"business": "EXAMPLE ROOFING LLC", "trade": "roofing", "window": "growing", "city": "KENT"}
    monkeypatch.delenv("OROVA_POSTAL_ADDRESS", raising=False)
    e = nsf.email_draft(lead)
    assert "Mark\nOROVA" in e and "won't email again" in e and "POSTAL ADDRESS" in e
    monkeypatch.setenv("OROVA_POSTAL_ADDRESS", "PO Box 1, Seattle WA")
    assert "PO Box 1, Seattle WA" in nsf.email_draft(lead)


def test_notes_round_trip():
    notes = nsf.build_notes({"trade": "hvac", "city": "KENT", "licensed": "2026-11-09",
                             "days_old": 31, "licence": "EXAMPRL000AA", "window": "new",
                             "instagram": "examplehvac", "facebook": ""})
    assert notes.startswith(nsf.NOTES_MARKER)
    assert nsf.notes_field(notes, "IG") == "@examplehvac"
    assert nsf.notes_field(notes, "L&I").endswith("LIC=EXAMPRL000AA")
    assert nsf.notes_field(notes, "Window") == "new"


# ── daily pick, dedupe and cap (in-memory DB, network mocked) ──────────────

@pytest.fixture
def db(monkeypatch):
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript("""
      CREATE TABLE leads (id INTEGER PRIMARY KEY, business TEXT, owner TEXT, email TEXT,
        phone TEXT, website TEXT, vertical TEXT, status TEXT, notes TEXT,
        client_id INTEGER DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
      CREATE TABLE state_store (key TEXT PRIMARY KEY, value TEXT, updated_at TIMESTAMP);
    """)

    async def query(sql, params=(), fetchone=False, fetchall=False):
        cur = conn.execute(sql, params or ())
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
        conn.commit()
        return {"status": "ok", "rows_affected": cur.rowcount}

    async def fetchone(sql, params=()):
        return conn.execute(sql, params or ()).fetchone()

    async def save(lead, *a, **k):
        cur = conn.execute("INSERT INTO leads (business, owner, email, phone, website, vertical, "
                           "status, notes) VALUES (?,?,?,?,?,?,?,?)",
                           (lead["business"], lead["owner"], lead["email"], lead["phone"],
                            lead["website"], lead["vertical"], lead["status"], lead["notes"]))
        conn.commit()
        return cur.lastrowid

    monkeypatch.setattr(DatabaseManager, "query", query)
    monkeypatch.setattr(DatabaseManager, "fetchone", fetchone)
    monkeypatch.setattr(DatabaseManager, "asave_lead", save)
    asyncio.run(event_log.ensure_events_table())
    yield conn
    conn.close()


def _rows(n):
    return [_row(businessname=f"SAMPLE{i} ROOFING LLC", phonenumber=f"20655501{i:02d}",
                 contractorlicensenumber=f"SAMPL{i:03d}", ubi=f"00000{i:04d}") for i in range(n)]


def _contact(row):
    i = row["businessname"].split()[0].lower()
    if i.endswith("0"):
        return {"website": ""}                      # no contact → skipped
    return {"website": f"https://{i}roofing.com", "instagram": f"{i}roofing",
            "facebook": "", "email": ""}


def _pick(rows):
    with patch.object(nsf, "fetch_candidates", AsyncMock(return_value=rows)), \
         patch.object(nsf, "find_contact", AsyncMock(side_effect=_contact)), \
         patch("app.skills.lead_gen_v3._attach_wa_principal_counts", AsyncMock()):
        return asyncio.run(nsf.run_daily_pick())


def test_daily_pick_caps_at_five_and_skips_no_contact(db):
    rep = _pick(_rows(12))
    assert rep["stored"] == 5
    assert rep["no_contact"] >= 1
    stored = db.execute("SELECT status, notes FROM leads").fetchall()
    assert len(stored) == 5 and all(r["status"] == "DM Ready" for r in stored)
    # A second run the same day adds nothing.
    assert _pick(_rows(12))["stored"] == 0


def test_daily_pick_dedupes_dmed_handles_and_stored_names(db):
    db.execute("INSERT INTO leads (business, status, notes) VALUES ('SAMPLE1 ROOFING LLC', 'New', '')")
    db.execute("INSERT INTO events (ts, prospect_id, agent, event_type, payload) VALUES "
               "(CURRENT_TIMESTAMP, 0, 'desk', 'dm_sent', ?)", (json.dumps({"handle": "sample2roofing"}),))
    db.commit()
    rep = _pick(_rows(4))
    names = {r["business"] for r in db.execute("SELECT business FROM leads WHERE status='DM Ready'")}
    assert names == {"SAMPLE3 ROOFING LLC"}
    assert rep["skipped"].get("already stored or contacted") == 1
    assert rep["skipped"].get("already DMed") == 1


def test_disabled_flag(db, monkeypatch):
    monkeypatch.setenv("NEW_SHOP_FINDER_ENABLED", "0")
    assert _pick(_rows(3)).get("disabled") is True


# ── Telegram ───────────────────────────────────────────────────────────────

def test_sent_and_replied_update_status_and_log(db):
    _pick(_rows(3))
    lead_id = db.execute("SELECT id FROM leads LIMIT 1").fetchone()["id"]
    out = asyncio.run(nsf.handle_status_command(f"/sent {lead_id}"))
    assert "Sent" in out and "Today: 1 of 5" in out
    assert db.execute("SELECT status FROM leads WHERE id=?", (lead_id,)).fetchone()[0] == "Contacted"
    out = asyncio.run(nsf.handle_status_command(f"/replied {lead_id}"))
    assert "Replied" in out
    assert db.execute("SELECT status FROM leads WHERE id=?", (lead_id,)).fetchone()[0] == "Replied"
    types = [r["event_type"] for r in db.execute("SELECT event_type FROM events ORDER BY id")]
    assert types == ["dm_sent", "dm_reply"]
    assert asyncio.run(nsf.handle_status_command("/sent 999")).startswith("No new-shop lead")
    assert asyncio.run(nsf.handle_status_command("hello")) is None


def test_dm_command_marks_matching_lead_sent(db):
    _pick(_rows(3))
    out = asyncio.run(event_log.handle_dm_command("/dm @sample1roofing"))
    assert "marked Sent" in out
    st = db.execute("SELECT status FROM leads WHERE business='SAMPLE1 ROOFING LLC'").fetchone()[0]
    assert st == "Contacted"


def test_today_list_and_card(db):
    _pick(_rows(3))
    lst = asyncio.run(nsf.today_list())
    assert "new-shop leads (2 of 5)" in lst and "IG" in lst
    r = asyncio.run(nsf.lead_by_id(db.execute("SELECT id FROM leads LIMIT 1").fetchone()["id"]))
    c = nsf.card(r)
    assert "DM draft:" in c and "Ad Library" in c and "nothing was sent" in c


def test_operator_day_start_is_mark_midnight(monkeypatch):
    from zoneinfo import ZoneInfo
    monkeypatch.setattr("app.core.nova_chat.operator_zone", lambda: ZoneInfo("Asia/Manila"))
    now = datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc)   # 07:30 on 10 Dec in Manila
    assert nsf.operator_day_start_utc(now) == "2026-12-09 16:00:00"
