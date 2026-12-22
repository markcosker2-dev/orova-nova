"""New-shop lead finder (10 Dec 2026). Fixtures only: no prospect data, no
network. Pins the filters, the drafts' compliance lines, dedupe, the daily
cap, and that the Telegram commands only record."""
import asyncio
import json
import re
import sqlite3
from datetime import date, datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest

from app.core import event_log
from app.core.database import DatabaseManager
from app.skills import new_shop_finder as nsf

TODAY = date(2026, 12, 10)


@pytest.fixture(autouse=True)
def _all_trades(monkeypatch):
    """The sample shops below are roofers, which are off by default since
    15 Dec 2026, so switch every trade on for these tests."""
    monkeypatch.setenv("NEW_SHOP_TRADES", ",".join(nsf.ALL_TRADES))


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

def _facts_with_line2(tmp_path, active):
    facts = json.loads(nsf._FACTS_PATH.read_text(encoding="utf-8"))
    facts["pricing"]["never_miss_a_job"]["active"] = active
    path = tmp_path / "company.json"
    path.write_text(json.dumps(facts), encoding="utf-8")
    return path


def test_pitch_is_line1_only_while_never_miss_a_job_is_paused():
    # Paused 2026-12-15 (Mark): every shop gets the Meta leads pitch.
    for days in (30, 300):
        assert nsf.pitch_for(days).startswith("Meta leads")
        assert "Never-Miss-A-Job" not in nsf.pitch_for(days)
    assert "Never-Miss-A-Job" not in nsf.pitch_for(30, "new", permits=1)


def test_pitch_by_age_when_never_miss_a_job_is_switched_on(tmp_path, monkeypatch):
    monkeypatch.setattr(nsf, "_FACTS_PATH", _facts_with_line2(tmp_path, True))
    assert nsf.pitch_for(30).startswith("Never-Miss-A-Job")
    assert nsf.pitch_for(300).startswith("Meta leads") and "Ad Library" in nsf.pitch_for(300)


def test_pitch_treats_a_missing_switch_as_paused(tmp_path, monkeypatch):
    path = _facts_with_line2(tmp_path, True)
    facts = json.loads(path.read_text(encoding="utf-8"))
    del facts["pricing"]["never_miss_a_job"]["active"]
    path.write_text(json.dumps(facts), encoding="utf-8")
    monkeypatch.setattr(nsf, "_FACTS_PATH", path)
    assert "Never-Miss-A-Job" not in nsf.pitch_for(30)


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
    monkeypatch.setenv("OUTREACH_SHEET_SYNC_ENABLED", "0")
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


def _pick(rows, permits=None):
    with patch.object(nsf, "fetch_candidates", AsyncMock(return_value=rows)), \
         patch.object(nsf, "find_contact", AsyncMock(side_effect=_contact)), \
         patch.object(nsf, "fetch_permit_counts", AsyncMock(return_value=permits or {})), \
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


# ── Outreach sheet sync (fakes only; never the real workbook) ──────────────

from app.skills import sheets_sync  # noqa: E402

READY_HEADERS = ["Priority", "Send day (5/day)", "Company", "Trade", "City",
                 "Owner first name (L&I record)", "Licensed since", "Website", "Socials",
                 "Email (business-published)", "Best channel", "What we saw",
                 "Recommended pitch", "Meta Ad Library (Mark checks)", "Draft first message",
                 "If they reply", "Status", "L&I source", "Instagram", "LinkedIn (public)",
                 "Service area"]


class FakeWS:
    def __init__(self, rows):
        self.rows = [list(r) for r in rows]

    def row_values(self, i):
        return self.rows[i - 1] if len(self.rows) >= i else []

    def col_values(self, c):
        return [r[c - 1] if len(r) >= c else "" for r in self.rows]

    def append_row(self, row, value_input_option=None):
        self.rows.append(list(row))
        return {"updates": {"updatedRange": f"A{len(self.rows)}"}}

    def update_cell(self, r, c, v):
        self.rows[r - 1][c - 1] = v

    def update(self, values=None, range_name=None):
        # Only the shape _update_with_backoff sends: "A{r}:{col}{r}", one row.
        r = int(re.match(r"A(\d+):", range_name).group(1))
        while len(self.rows) < r:
            self.rows.append([])
        self.rows[r - 1] = list(values[0])


@pytest.fixture
def sheet(monkeypatch):
    tabs = {
        "Outreach Ready": FakeWS([READY_HEADERS]),
        "Outreach Needs contact": FakeWS([["Company", "Trade"], ["Sample2 Roofing", "Roofing"]]),
        "Outreach Dropped": FakeWS([["Company", "Reason"]]),
    }

    async def get_ws(tab, workbook_name=None):
        if tab not in tabs:
            raise AssertionError(f"wrote to an unexpected tab: {tab}")
        return tabs[tab]

    monkeypatch.setattr(sheets_sync, "_get_worksheet", get_ws)
    return tabs


def test_company_key_ignores_case_suffix_and_punctuation():
    k = sheets_sync.outreach_company_key
    assert k("ACME HEATING & AIR LLC") == k("Acme Heating & Air") == "acmeheatingair"


def test_pick_appends_to_outreach_ready_and_dedupes_sheet(db, sheet, monkeypatch):
    monkeypatch.setenv("OUTREACH_SHEET_SYNC_ENABLED", "1")
    rep = _pick(_rows(4))
    ready = sheet["Outreach Ready"].rows
    companies = [r[2] for r in ready[1:]]
    assert companies == ["Sample1 Roofing", "Sample3 Roofing"]   # 0: no contact, 2: on Needs contact
    assert rep["skipped"].get("already on an Outreach tab") == 1
    assert rep["sheet_rows"] == 2
    row = dict(zip(READY_HEADERS, ready[1]))
    assert row["Status"] == "Not sent" and row["Best channel"] == "IG DM"
    assert row["Instagram"] == "@sample1roofing"
    assert row["L&I source"] == nsf.LNI_VERIFY.format(lic="SAMPL001")
    assert row["Meta Ad Library (Mark checks)"] == "Check by hand"
    assert "http" not in row["Draft first message"]
    assert row["Send day (5/day)"] == "" and row["LinkedIn (public)"] == ""


def test_outreach_ready_rows_never_overwrite_each_other(sheet):
    """Kilo review on PR #273: append_row returned row 2 on the Leads tab, so
    each new row overwrote the last. Outreach Ready must write explicit rows."""
    ws = sheet["Outreach Ready"]
    hand = ["1", "1", "Hand Worked Roofing"] + [""] * (len(READY_HEADERS) - 3)
    ws.rows.append(hand)

    def broken_append(row, value_input_option=None):   # how Sheets misbehaved
        ws.rows[1] = list(row)
        return {"updates": {"updatedRange": "Outreach Ready!A2"}}

    ws.append_row = broken_append
    for name in ("First New Roofing", "Second New Roofing"):
        res = asyncio.run(sheets_sync.append_outreach_ready({"Company": name}))
        assert res["ok"]
    assert [r[2] for r in ws.rows[1:]] == [
        "Hand Worked Roofing", "First New Roofing", "Second New Roofing"]


NEEDS_HEADERS = ["Company", "Trade", "City", "Source", "Note", "L&I source", "Status",
                 "Instagram", "LinkedIn (public)", "Service area"]


def test_no_contact_shops_go_to_needs_contact_tab_with_a_cap(db, sheet, monkeypatch):
    """15 Dec 2026: runs since 11 Dec checked new shops but none had a website,
    so nothing reached the sheet. Those shops now go to "Outreach Needs
    contact" for Mark to finish by hand, at most NEW_SHOP_NEEDS_CONTACT_CAP a run."""
    monkeypatch.setenv("OUTREACH_SHEET_SYNC_ENABLED", "1")
    monkeypatch.setenv("NEW_SHOP_NEEDS_CONTACT_CAP", "2")
    sheet["Outreach Needs contact"].rows = [list(NEEDS_HEADERS)]
    rows = _rows(4)
    with patch.object(nsf, "fetch_candidates", AsyncMock(return_value=rows)), \
         patch.object(nsf, "find_contact", AsyncMock(return_value={"website": ""})), \
         patch("app.skills.lead_gen_v3._attach_wa_principal_counts", AsyncMock()):
        rep = asyncio.run(nsf.run_daily_pick())
    assert rep["stored"] == 0 and rep["no_contact"] == 4
    assert rep["needs_contact_rows"] == 2
    needs = sheet["Outreach Needs contact"].rows
    assert len(needs) == 3                                  # header + the cap
    row = dict(zip(NEEDS_HEADERS, needs[1]))
    assert row["Company"] == "Sample0 Roofing" and row["Trade"] == "Roofing"
    assert row["Status"] == "Not sent" and row["Source"] in ("New licence", "6-18 months")
    assert row["L&I source"] == nsf.LNI_VERIFY.format(lic="SAMPL000")
    assert "no website found" in row["Note"]
    assert len(sheet["Outreach Ready"].rows) == 1           # nothing on Ready


def test_no_contact_shops_skip_the_sheet_when_sync_is_off(db, sheet):
    rep = _pick(_rows(4))                                   # db fixture turns sync off
    assert rep["no_contact"] >= 1 and rep["needs_contact_rows"] == 0
    assert sheet["Outreach Needs contact"].rows[1:] == [["Sample2 Roofing", "Roofing"]]


def test_sent_and_replied_update_sheet_status(db, sheet, monkeypatch):
    monkeypatch.setenv("OUTREACH_SHEET_SYNC_ENABLED", "1")
    _pick(_rows(2))
    lead_id = db.execute("SELECT id FROM leads LIMIT 1").fetchone()["id"]
    status_col = READY_HEADERS.index("Status")
    assert "Sheet updated" in asyncio.run(nsf.handle_status_command(f"/sent {lead_id}"))
    assert sheet["Outreach Ready"].rows[1][status_col] == "Sent"
    asyncio.run(nsf.handle_status_command(f"/replied {lead_id}"))
    assert sheet["Outreach Ready"].rows[1][status_col] == "Replied"


def test_sheet_failure_never_blocks_the_pick(db, monkeypatch):
    monkeypatch.setenv("OUTREACH_SHEET_SYNC_ENABLED", "1")

    async def broken(*a, **k):
        raise RuntimeError("Google Sheets workbook unavailable")

    monkeypatch.setattr(sheets_sync, "_get_worksheet", broken)
    rep = _pick(_rows(3))
    assert rep["stored"] == 2 and rep["sheet_rows"] == 0


# ── widened 15 Dec 2026: builders, pools, out-of-state entrants, permits ──

def test_builders_and_pools_are_target_trades():
    g = dict(specialtycode1desc="GENERAL")
    assert nsf.trade_of(_row(businessname="EXAMPLE CUSTOM HOMES LLC", **g)) == "builder"
    assert nsf.trade_of(_row(businessname="EXAMPLE BUILDERS INC", **g)) == "builder"
    assert nsf.trade_of(_row(businessname="EXAMPLE BUILDERS & REMODELING", **g)) == "builder"
    assert nsf.trade_of(_row(businessname="EXAMPLE POOLS LLC", **g)) == "pool"
    assert nsf.trade_of(_row(businessname="X LLC", specialtycode1desc="SWIMMING POOL")) == "pool"
    assert nsf.trade_of(_row(businessname="EXAMPLE HOMES HEATING", **g)) == "hvac"


def test_trade_switch(monkeypatch):
    monkeypatch.setenv("NEW_SHOP_TRADES", "roofing,hvac,remodel")
    r = _row(businessname="EXAMPLE CUSTOM HOMES LLC", specialtycode1desc="GENERAL")
    assert "switched off" in nsf.skip_reason(r)
    monkeypatch.delenv("NEW_SHOP_TRADES")
    assert nsf.skip_reason(r) == ""
    assert "target trade" in nsf.skip_reason(_row(businessname="X LANDSCAPE", specialtycode1desc="GENERAL"))


def test_entrant_query_is_out_of_state_with_no_city_filter():
    q = nsf.soql_where(nsf.ENTRANT_WINDOW, TODAY)
    assert "upper(state) != 'WA'" in q and "'SEATTLE'" not in q and "ACTIVE" in q
    assert "licenseeffectivedate >= '2026-09-09'" in q


def test_pitch_for_entrants_and_busy_permit_holders():
    assert "founding" in nsf.pitch_for(30, "entrant")
    assert "founding" in nsf.pitch_for(30, "new", permits=nsf.PERMIT_FOUNDING_MIN)
    assert nsf.pitch_for(30, "new", permits=1).startswith("Meta leads")


def test_new_drafts_have_no_link_price_or_number():
    for trade, window in (("builder", "new"), ("pool", "growing"), ("roofing", "entrant")):
        d = nsf.dm_draft({"business": "EXAMPLE CO LLC", "trade": trade, "window": window, "city": "BOISE"})
        assert "http" not in d and "$" not in d and not any(ch.isdigit() for ch in d), d
    assert "Washington" in nsf.dm_draft({"business": "EXAMPLE CO LLC", "trade": "roofing",
                                         "window": "entrant", "city": "BOISE"})


def test_permit_counts_from_rows():
    rows = [{"contractorcompanyname": "Sample1 Roofing LLC", "permits": "7"},
            {"contractorcompanyname": "SAMPLE1 ROOFING", "permits": "2"},
            {"contractorcompanyname": "", "permits": "9"},
            {"contractorcompanyname": "Other Co", "permits": "x"}]
    c = nsf.permit_counts_from_rows(rows)
    assert c[sheets_sync.outreach_company_key("SAMPLE1 ROOFING LLC")] == 9
    assert len(c) == 1


def test_entrants_skip_principal_cap_and_cap_at_two(db, monkeypatch):
    rows = [dict(r, _window="entrant", state="ID", city="BOISE") for r in _rows(8)]
    rep = _pick(rows)
    assert rep["stored"] == 2 and rep["entrants"] == 2
    assert rep["skipped"].get("entrant cap reached today", 0) >= 1


def test_entrants_switch_off(monkeypatch):
    monkeypatch.setenv("NEW_SHOP_ENTRANTS_ENABLED", "0")
    assert not nsf.entrants_enabled()


def test_permit_holders_rank_first(db):
    rows = _rows(12)
    busy = sheets_sync.outreach_company_key("SAMPLE11 ROOFING LLC")
    rep = _pick(rows, permits={busy: 12})
    assert rep["permit_matches"] >= 1
    names = [r["business"] for r in db.execute("SELECT business FROM leads").fetchall()]
    assert any("SAMPLE11" in n.upper() for n in names)


def test_failed_permit_pull_leaves_pick_unchanged(db):
    rep = _pick(_rows(12), permits={})
    assert rep["stored"] == 5 and rep["permit_matches"] == 0


def test_dm_ready_drafts_follow_the_playbook():
    from app.core.dm_templates import review_draft
    drafts = []
    for trade in ("roofing", "hvac", "remodel", "builder", "pool"):
        for window in ("new", "growing", "entrant"):
            for lic in ("LIC0001", "LIC0002", "LIC0003", "LIC0004"):
                d = nsf.dm_draft({"business": "EXAMPLE HOMES LLC", "trade": trade, "window": window,
                                  "city": "KENT", "licence": lic})
                assert review_draft(d) == [], d
                assert "Example Homes" in d, d
                drafts.append(d)
    # A batch of the same trade and window doesn't read word for word the same.
    same = [nsf.dm_draft({"business": "EXAMPLE CO LLC", "trade": "hvac", "window": "new",
                          "licence": f"LIC{i}"}) for i in range(6)]
    assert len(set(same)) >= 3


def test_dm_ready_draft_is_stable_for_one_licence():
    lead = {"business": "EXAMPLE CO LLC", "trade": "pool", "window": "new", "licence": "LIC9"}
    assert nsf.dm_draft(lead) == nsf.dm_draft(lead)


# ── memory guards (2026-12-15 OOM) ──────────────────────────────────────────

def test_permit_counts_are_fetched_in_pages(monkeypatch):
    """Same totals as one big pull, but no response larger than a page."""
    import asyncio
    from app.skills import lead_gen_v3, new_shop_finder as nsf

    monkeypatch.setenv("NEW_SHOP_PERMIT_PAGE_SIZE", "100")
    all_rows = [{"contractorcompanyname": f"Shop {i:03d} LLC", "permits": "2"}
                for i in range(250)]
    calls = []

    class _Resp:
        status_code = 200

        def __init__(self, rows):
            self._rows = rows

        def json(self):
            return self._rows

    class _Client:
        async def get(self, url, params=None, headers=None):
            limit, offset = int(params["$limit"]), int(params["$offset"])
            calls.append((url, limit, offset))
            rows = all_rows if url == nsf.SEATTLE_PERMIT_DATASETS[0] else []
            return _Resp(rows[offset:offset + limit])

    async def _client():
        return _Client()

    monkeypatch.setattr(lead_gen_v3, "_get_http_client", _client)
    counts = asyncio.run(nsf.fetch_permit_counts(date(2026, 12, 16)))
    assert len(counts) == 250 and set(counts.values()) == {2}
    assert all(limit == 100 for _u, limit, _o in calls)
    first = [o for u, _l, o in calls if u == nsf.SEATTLE_PERMIT_DATASETS[0]]
    assert first == [0, 100, 200]


def test_site_check_concurrency_is_bounded(monkeypatch):
    from app.skills.new_shop_finder import site_check_concurrency
    monkeypatch.delenv("NEW_SHOP_SITE_CHECK_CONCURRENCY", raising=False)
    assert site_check_concurrency() == 3
    monkeypatch.setenv("NEW_SHOP_SITE_CHECK_CONCURRENCY", "50")
    assert site_check_concurrency() == 8
    monkeypatch.setenv("NEW_SHOP_SITE_CHECK_CONCURRENCY", "0")
    assert site_check_concurrency() == 1
    monkeypatch.setenv("NEW_SHOP_SITE_CHECK_CONCURRENCY", "x")
    assert site_check_concurrency() == 3


# ── 22 Dec 2026: five days of zero picks ────────────────────────────────────

def test_roofing_is_off_unless_switched_on(monkeypatch):
    monkeypatch.delenv("NEW_SHOP_TRADES", raising=False)
    assert nsf.enabled_trades() == {"hvac", "remodel", "builder", "pool"}
    assert "switched off" in nsf.skip_reason(_row())


def test_query_asks_for_target_names_not_every_general_licence():
    q = nsf.soql_where(nsf.WINDOWS[1], TODAY)
    assert "upper(businessname) like '%REMODEL%'" in q and "'%BUILD%'" in q
    assert "GENERAL" not in q and "RESIDENTIAL" not in q


class _LniResp:
    def __init__(self, status, rows=()):
        self.status_code, self._rows = status, list(rows)

    def json(self):
        return self._rows


def _lni_client(monkeypatch, answer):
    from app.skills import lead_gen_v3
    calls = []

    class _Client:
        async def get(self, url, params=None, headers=None):
            calls.append(params)
            return answer(params, len(calls))

    async def _client():
        return _Client()

    monkeypatch.setattr(lead_gen_v3, "_get_http_client", _client)
    monkeypatch.setattr(nsf, "LNI_RETRY_WAITS", (0, 0))
    return calls


def _window_of(params):
    w = params["$where"]
    if "!= 'WA'" in w:
        return "entrant"
    return "new" if "<= '2026-12-10T" in w else "growing"


def test_candidates_read_past_the_first_page_and_take_windows_in_turn(monkeypatch):
    monkeypatch.setattr(nsf, "LNI_PAGE_SIZE", 2)
    sizes = {"new": 1, "growing": 5, "entrant": 2}

    def answer(params, _n):
        w, off, lim = _window_of(params), int(params["$offset"]), int(params["$limit"])
        rows = [_row(contractorlicensenumber=f"{w}{i}") for i in range(sizes[w])]
        return _LniResp(200, rows[off:off + lim])

    _lni_client(monkeypatch, answer)
    got = [r["contractorlicensenumber"] for r in asyncio.run(nsf.fetch_candidates(TODAY))]
    assert got == ["new0", "growing0", "entrant0", "growing1", "entrant1",
                   "growing2", "growing3", "growing4"]


def test_paging_is_bounded(monkeypatch):
    monkeypatch.setattr(nsf, "LNI_PAGE_SIZE", 1)
    calls = _lni_client(monkeypatch, lambda p, n: _LniResp(200, [_row()]))
    asyncio.run(nsf.fetch_candidates(TODAY))
    assert len(calls) == 3 * nsf.LNI_MAX_PAGES


def test_a_brief_outage_is_retried_and_a_bad_query_is_not(monkeypatch):
    calls = _lni_client(monkeypatch, lambda p, n: _LniResp(503) if n == 1 else _LniResp(200, [_row()]))
    assert len(asyncio.run(nsf.fetch_candidates(TODAY))) == 3 and len(calls) == 4
    calls = _lni_client(monkeypatch, lambda p, n: _LniResp(400))
    assert asyncio.run(nsf.fetch_candidates(TODAY)) == [] and len(calls) == 3


def test_reply_advice_no_longer_names_the_paused_calculator():
    lead = {"business": "EXAMPLE POOLS LLC", "trade": "pool", "window": "new", "city": "KENT",
            "days_old": 9, "licence": "X", "instagram": "examplepools"}
    assert "LEAK" not in nsf.outreach_values(lead)["If they reply"]
