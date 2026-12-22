"""New-shop leads: young WA home-improvement contractors Mark DMs by hand.

Owner request, 10 Dec 2026: "get the telegram nova agent to find these
businesses the same way you found them". This is that method, made
deterministic so it runs at $0 with no AI:

1. WA L&I licences (the same dataset `_source_wa_lni_licences` reads) for
   roofing, HVAC and remodel shops in the Seattle metro, in two age windows:
   licensed in the last ~3 months (brand new) and 6-18 months ago (some
   revenue, still growing). Job posts and government awards were tried on
   10 Dec and were the wrong fit, so they are not used.
2. Drop apartment-address operators and firms with a big partner group.
3. Find the shop's own website (`website_resolver`: the licence phone must be
   on the page), then the IG/FB it links and any email it publishes itself.
   No website, socials or email means the row is not a pick and is not
   re-checked for 30 days. Since 15 Dec up to NEW_SHOP_NEEDS_CONTACT_CAP (5)
   of those a run go on the "Outreach Needs contact" tab instead, so Mark can
   find their IG/FB by hand: most brand-new shops have no guessable website.
4. Dedupe against stored leads and the hand-sent DM log, then keep at most
   5 a day as status 'DM Ready', with the licence link, the suggested pitch
   and fixed drafts in the notes.

Widened 15 Dec 2026 (Mark: "spec it", then "do whats best"): home builders
and pool builders join roofing/HVAC/remodel (NEW_SHOP_TRADES switches any off);
out-of-state firms that just took a WA licence form an "entrant" window (max 2
a day, NEW_SHOP_ENTRANTS_ENABLED); and shops already pulling Seattle permits in
the last 90 days rank first. Permits are only ever a boost, never a filter.

Fixed 22 Dec 2026: every run 16-20 Dec stored nothing, because only the newest
200 licences per window were read and those same rows had been used up. The
query now asks L&I for target-trade names only and reads further back page by
page, retries when L&I is briefly down, and takes the windows in turn. Roofing
is off by default (dropped from OROVA's customer list 15 Dec);
NEW_SHOP_TRADES can switch it back on.

What this never does: send anything, log into anything, read Meta's Ad
Library (Mark checks it by hand), or use Google Maps. Status 'DM Ready' is
deliberately not 'New', so no call lane ever picks these rows up.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from datetime import date, datetime, timedelta
from itertools import zip_longest
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

STATUS_READY = "DM Ready"
NOTES_MARKER = "New-shop lead"
SOURCE = "wa_new_shops"
DAILY_CAP = 5
LNI_VERIFY = "https://secure.lni.wa.gov/verify/Detail.aspx?LIC={lic}"

_ENV_FLAG = "NEW_SHOP_FINDER_ENABLED"
_CHECKED_KEY = "new_shop_checked"         # licence no. -> ISO date last checked
_RECHECK_DAYS = 30
_FACTS_PATH = Path(__file__).resolve().parents[2] / "knowledge" / "facts" / "company.json"

# Seattle metro first (same list the phone lane uses).
from app.skills.lead_gen_v3 import _WA_METRO_CITIES  # noqa: E402

# Age windows in days: (label, newest, oldest).
WINDOWS = (("new", 0, 92), ("growing", 182, 548))
# Out-of-state firms newly licensed in WA: established elsewhere, new here.
ENTRANT_WINDOW = ("entrant", 0, 92)
ENTRANT_DAILY_CAP = 2
_ENTRANTS_FLAG = "NEW_SHOP_ENTRANTS_ENABLED"
_TRADES_FLAG = "NEW_SHOP_TRADES"
ALL_TRADES = ("roofing", "hvac", "remodel", "builder", "pool")
# Roofing left the ICP on 15 Dec 2026, so it needs an explicit NEW_SHOP_TRADES.
DEFAULT_TRADES = ("hvac", "remodel", "builder", "pool")
# Seattle permits in 90 days at which a young shop is pitched the founding offer.
PERMIT_FOUNDING_MIN = 5
SEATTLE_PERMIT_DATASETS = (
    "https://data.seattle.gov/resource/c87v-5hwh.json",   # trade permits
    "https://data.seattle.gov/resource/76t5-zqzr.json",   # building permits
)

_ROOF_RE = re.compile(r"ROOF", re.I)
_HVAC_RE = re.compile(r"HVAC|HEATING|REFRIG|AIR\s*COND|MECHANICAL", re.I)
_REMODEL_RE = re.compile(
    r"(?i)\b(remodel\w*|renovat\w*|kitchen|bath\w*|design[\s/+-]*build|home\s*improve\w*)\b")
_ROOF_NAME_RE = re.compile(r"(?i)\broof\w*")
_HVAC_NAME_RE = re.compile(r"(?i)\b(hvac|heating|cooling|air|mechanical|furnace|heat\s*pump)\b")
_POOL_SPEC_RE = re.compile(r"SWIMMING\s*POOL|POOLS?\s*,?\s*SPA", re.I)
_POOL_NAME_RE = re.compile(r"(?i)\bpools?\b")
_BUILDER_NAME_RE = re.compile(r"(?i)\b(homes|builders?|custom\s+homes?)\b")
_APARTMENT_RE = re.compile(r"(?i)\b(apt|apartment|unit|trlr|space|spc)\b|#\s*\w+")
_FREEMAIL = {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com",
             "aol.com", "live.com", "msn.com", "comcast.net", "proton.me", "protonmail.com"}
_EMAIL_JUNK_LOCAL = re.compile(r"(?i)^(no-?reply|donotreply|example|test|privacy|abuse|webmaster)")


# Substrings L&I is asked for. Deliberately looser than the regexes above:
# trade_of() still makes the final call on every row.
_SPECIALTY_WORDS = ("ROOF", "HVAC", "HEATING", "REFRIG", "AIR COND", "MECHANICAL", "POOL")
_NAME_WORDS = ("ROOF", "HVAC", "HEAT", "COOLING", "AIR", "MECHANICAL", "FURNACE", "POOL",
               "HOME", "BUILD", "REMODEL", "RENOVAT", "KITCHEN", "BATH")


# ── Pure helpers (unit-tested with fixtures) ────────────────────────────────

def soql_where(window: tuple, today: date, cities: tuple = _WA_METRO_CITIES) -> str:
    """Socrata $where for one age window. Trade is filtered in Python because
    L&I spells specialties inconsistently; the substring LIKEs keep the page
    small. The entrant window drops the city filter and keeps only firms
    whose own address is outside WA."""
    label, newest, oldest = window
    hi = (today - timedelta(days=newest)).isoformat()
    lo = (today - timedelta(days=oldest)).isoformat()
    if label == ENTRANT_WINDOW[0]:
        place = " AND state IS NOT NULL AND upper(state) != 'WA'"
    else:
        city_list = ",".join(f"'{c}'" for c in cities)
        place = f" AND upper(city) in({city_list})"
    # Most licences are plain GENERAL, where only the name says the trade. Ask
    # for the name too, or landscapers and drywallers fill every page.
    trade = " OR ".join(
        [f"upper(specialtycode1desc) like '%{k}%'" for k in _SPECIALTY_WORDS]
        + [f"upper(specialtycode2desc) like '%{k}%'" for k in _SPECIALTY_WORDS]
        + [f"upper(businessname) like '%{k}%'" for k in _NAME_WORDS])
    return (
        "contractorlicensestatus='ACTIVE'"
        " AND contractorlicensetypecodedesc='CONSTRUCTION CONTRACTOR'"
        f"{place}"
        " AND phonenumber IS NOT NULL"
        f" AND licenseeffectivedate >= '{lo}' AND licenseeffectivedate <= '{hi}T23:59:59'"
        f" AND ({trade})"
    )


def trade_of(row: dict) -> str:
    """'roofing', 'hvac', 'pool', 'builder', 'remodel' or '' (not a target).

    Order matters: a licence specialty beats the name, and a builder name
    beats a remodel word ("X Builders & Remodeling" is a builder)."""
    spec = " ".join(str(row.get(k) or "") for k in ("specialtycode1desc", "specialtycode2desc"))
    name = str(row.get("businessname") or "")
    if _ROOF_RE.search(spec):
        return "roofing"
    if _HVAC_RE.search(spec):
        return "hvac"
    if _POOL_SPEC_RE.search(spec):
        return "pool"
    # GENERAL / RESIDENTIAL licences: only the name says what they do.
    if _ROOF_NAME_RE.search(name):
        return "roofing"
    if _HVAC_NAME_RE.search(name):
        return "hvac"
    if _POOL_NAME_RE.search(name):
        return "pool"
    if _BUILDER_NAME_RE.search(name):
        return "builder"
    if _REMODEL_RE.search(name):
        return "remodel"
    return ""


def enabled_trades() -> set:
    """Trades kept, from NEW_SHOP_TRADES (comma list); DEFAULT_TRADES if unset."""
    raw = (os.getenv(_TRADES_FLAG) or "").strip()
    if not raw:
        return set(DEFAULT_TRADES)
    return {t.strip().lower() for t in raw.split(",") if t.strip().lower() in ALL_TRADES}


def entrants_enabled() -> bool:
    return os.getenv(_ENTRANTS_FLAG, "1") == "1"


def skip_reason(row: dict) -> str:
    """'' when a licence row is worth a contact lookup, else why not."""
    if not (row.get("businessname") or "").strip():
        return "no business name"
    trade = trade_of(row)
    if not trade:
        return "not a target trade"
    if trade not in enabled_trades():
        return f"{trade} switched off"
    addr = " ".join(str(row.get(k) or "") for k in ("address1", "address2"))
    if _APARTMENT_RE.search(addr):
        return "apartment address (solo operator)"
    return ""


def age_days(row: dict, today: date) -> Optional[int]:
    try:
        return (today - date.fromisoformat(str(row.get("licenseeffectivedate") or "")[:10])).days
    except ValueError:
        return None


def site_contacts(html: str, business: str, website: str) -> dict:
    """IG, FB and published email from the shop's own (verified) page."""
    from app.skills.social_finder import (extract_facebook_pages,
                                          extract_instagram_handles, score_handle)
    from app.skills.light_enrich import _extract_emails
    out = {"instagram": "", "facebook": "", "email": ""}
    best = 0.0
    for h in extract_instagram_handles(html):
        conf, _ = score_handle(h, business, website)
        if conf >= 0.6 and conf > best:
            best, out["instagram"] = conf, h
    for page in extract_facebook_pages(html):
        conf, _ = score_handle(page, business, website)
        if conf >= 0.6:
            out["facebook"] = f"https://www.facebook.com/{page}"
            break
    host = (urlparse(website).netloc or "").lower().removeprefix("www.")
    for e in sorted(_extract_emails(html)):
        local, _, dom = e.partition("@")
        if _EMAIL_JUNK_LOCAL.match(local):
            continue
        # Only an address the business publishes for itself: on its own
        # domain, or a free mailbox printed on its own site (small shops).
        if dom == host or dom.endswith("." + host) or dom in _FREEMAIL:
            out["email"] = e
            break
    return out


def _prices() -> dict:
    try:
        p = json.loads(_FACTS_PATH.read_text(encoding="utf-8"))["pricing"]
        n = p["never_miss_a_job"]
        return {"meta": p["founding_client_offer"]["fee_monthly_usd"],
                "nmaj": n["starter"]["monthly_usd"],
                # Line 2 is pitched only while the owner has it switched on
                # (paused 2026-12-15, Mark). Missing or unreadable means off.
                "nmaj_on": n.get("active") is True}
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        return {}


def pitch_for(days_old: int, window: str = "", permits: int = 0) -> str:
    """Suggested offer, for Mark only (prices never go in a draft).

    Never-Miss-A-Job (Line 2) is suggested only while
    `pricing.never_miss_a_job.active` is true in the knowledge facts. While it
    is paused, every shop gets the Line 1 (Meta leads) pitch."""
    p = _prices()
    meta = f"Meta leads (${p['meta']:,}/mo founding)" if p else "Meta leads (founding offer)"
    nmaj = f"Never-Miss-A-Job (${p['nmaj']:,}/mo Starter)" if p else "Never-Miss-A-Job Starter"
    nmaj_on = bool(p.get("nmaj_on"))
    if window == ENTRANT_WINDOW[0]:
        return f"{meta}: established firm entering WA, needs local jobs."
    if permits >= PERMIT_FOUNDING_MIN:
        return f"{meta}: new but already pulling permits ({permits} in 90 days)."
    if days_old <= WINDOWS[0][2]:
        if nmaj_on:
            return f"{nmaj}: very new shop, fix replies before buying ads."
        return f"{meta}: very new shop, check it wants more work and can fund the ad spend."
    if nmaj_on:
        return f"{meta}. If the Ad Library shows ads running, pitch {nmaj} instead."
    return f"{meta}."


def display_name(business: str) -> str:
    name = re.sub(r"(?i)[,.]?\s*\b(llc|l\.l\.c\.|inc|corp|co|company|ltd|pllc)\b\.?", "", business)
    return " ".join(w.capitalize() if w.isupper() or w.islower() else w
                    for w in name.split()).strip()


_ENQUIRY = {"roofing": "a roof quote request", "hvac": "a service call",
            "remodel": "a quote request", "builder": "a new build or addition enquiry",
            "pool": "a pool quote request"}


_SHOPS = {"roofing": "roofing shops", "hvac": "HVAC shops", "remodel": "remodelers",
          "builder": "home builders", "pool": "pool builders"}


def dm_draft(lead: dict) -> str:
    """Cold DM from the DM playbook (app/core/dm_templates.py): the licence or
    where Mark found them as the real detail, one question for the trade, the
    sign-off. The licence number picks the wording, so a batch doesn't repeat.
    No link, no price, no demo number (ADR-0018)."""
    from app.core.dm_templates import opener
    name = display_name(lead["business"])
    trade = lead.get("trade") or "general"
    key = str(lead.get("licence") or lead["business"])
    if lead.get("window") == ENTRANT_WINDOW[0]:
        return opener(trade, f"{name} just got licensed in Washington, congrats", key,
                      lead_in="hey, saw", keep_case=True)
    if lead.get("window") == "new":
        return opener(trade, f"the new {name} licence, congrats", key, lead_in="hey, saw",
                      keep_case=True)
    shops = _SHOPS.get(trade, "contractors")
    return opener(trade, f"{name} while looking at {shops} around "
                         f"{(lead.get('city') or 'Seattle').title()}", key,
                  lead_in="hey, came across", keep_case=True)


def email_draft(lead: dict) -> str:
    """Fixed cold email with sender identity, postal address and opt-out (CAN-SPAM)."""
    name = display_name(lead["business"])
    enquiry = _ENQUIRY.get(lead.get("trade") or "", "a quote request")
    postal = (os.getenv("OROVA_POSTAL_ADDRESS") or "").strip() or \
        "[YOUR POSTAL ADDRESS: required by law before sending]"
    return (f"Subject: quick question about {name}\n\n"
            f"Hi,\n\nI came across {name} on the WA L&I register. When {enquiry} comes in "
            f"while you're out on a job, who usually gets back to them?\n\n"
            f"Mark\nOROVA\n{postal}\n\n"
            f"If you'd rather not hear from me, reply \"no\" and I won't email again.")


def build_notes(lead: dict) -> str:
    lines = [f"{NOTES_MARKER} · {lead['trade'].title()} · {(lead.get('city') or '').title()}"
             f" · licensed {lead['licensed']} ({lead['days_old']} days ago)",
             f"L&I: {LNI_VERIFY.format(lic=lead['licence'])}"]
    if lead.get("home_base"):
        lines.append(f"Home base: {lead['home_base']}")
    if lead.get("permits"):
        lines.append(f"Seattle permits (90 days): {lead['permits']}")
    if lead.get("instagram"):
        lines.append(f"IG: @{lead['instagram']}")
    if lead.get("facebook"):
        lines.append(f"FB: {lead['facebook']}")
    lines.append(f"Pitch: {pitch_for(lead['days_old'], lead.get('window') or '', lead.get('permits') or 0)}")
    lines.append("Ad Library: check by hand before sending.")
    lines.append(f"Window: {lead['window']}")
    return "\n".join(lines)


_TRADE_LABEL = {"roofing": "Roofing", "hvac": "HVAC", "remodel": "Remodel",
                "builder": "Builder", "pool": "Pool"}


def outreach_values(lead: dict) -> dict:
    """One "Outreach Ready" row, keyed by the tab's own header names."""
    ig, fb, email = lead.get("instagram") or "", lead.get("facebook") or "", lead.get("email") or ""
    socials = " · ".join(x for x in (f"IG @{ig}" if ig else "", f"FB {fb}" if fb else "") if x)
    channel = "IG DM" if ig else ("FB DM" if fb else "Email")
    days = lead.get("days_old") or 0
    if lead.get("window") == ENTRANT_WINDOW[0]:
        saw = (f"New WA L&I licence ({days} days old), out-of-state firm"
               f" ({lead.get('home_base') or 'outside WA'})")
    elif lead.get("window") == "new":
        saw = f"New WA L&I licence ({days} days old)"
    else:
        saw = f"WA L&I licence about {max(1, days // 30)} months old"
    if lead.get("permits"):
        saw += f"; {lead['permits']} Seattle permits in 90 days"
    draft = dm_draft(lead) if (ig or fb) else email_draft(lead)
    owner = (lead.get("owner") or "").split()
    return {
        "Priority": "1" if ig else "2",
        "Company": display_name(lead["business"]),
        "Trade": _TRADE_LABEL.get(lead.get("trade") or "", (lead.get("trade") or "").title()),
        "City": (lead.get("city") or "").title(),
        "Owner first name (L&I record)": owner[0] if owner else "",
        "Licensed since": lead.get("licensed") or "",
        "Website": (lead.get("website") or "").split("//")[-1].rstrip("/"),
        "Socials": socials,
        "Email (business-published)": f"{email} (site)" if email else "",
        "Best channel": channel,
        "What we saw": f"{saw}; found by Nova",
        "Recommended pitch": pitch_for(days, lead.get("window") or "", lead.get("permits") or 0),
        "Meta Ad Library (Mark checks)": "Check by hand",
        "Draft first message": draft,
        "If they reply": "Answer plainly, then offer a short call with Mark; Mark quotes price live",
        "Status": "Not sent",
        "L&I source": LNI_VERIFY.format(lic=lead.get("licence") or ""),
        "Instagram": f"@{ig}" if ig else "",
        # Written only if Mark adds this header; the sheet code never adds one.
        "Permits (90 days)": str(lead.get("permits") or ""),
    }


def needs_contact_values(row: dict, contact: dict, days_old: int) -> dict:
    """One "Outreach Needs contact" row, keyed by the tab's own header names.
    Source and Service area use the wording Mark already uses on that tab."""
    city = (row.get("city") or "").title()
    site = (contact.get("website") or "").split("//")[-1].rstrip("/")
    note = (f"Found by Nova; site {site} shows no IG, FB or email" if site
            else "Found by Nova; no website found, look for IG/FB by hand")
    return {
        "Company": display_name(row["businessname"]),
        "Trade": _TRADE_LABEL.get(trade_of(row), trade_of(row).title()),
        "City": city,
        "Source": "New licence" if row.get("_window") == "new" else "6-18 months",
        "Note": f"{note} (licensed {days_old} days ago)",
        "L&I source": LNI_VERIFY.format(lic=(row.get("contractorlicensenumber") or "").strip()),
        "Status": "Not sent",
        "Service area": f"{city} (L&I city); not checked" if city else "",
    }


def _needs_contact_cap() -> int:
    try:
        return max(0, int(os.getenv("NEW_SHOP_NEEDS_CONTACT_CAP", "5") or 5))
    except ValueError:
        return 5


def _sheet_enabled() -> bool:
    return os.getenv("OUTREACH_SHEET_SYNC_ENABLED", "1") == "1"


async def _sheet_status(company: str, status: str) -> str:
    """Mirror a status change onto the sheet; returns a short note for Mark."""
    if not _sheet_enabled():
        return ""
    from app.skills.sheets_sync import update_outreach_status
    res = await update_outreach_status(company, status)
    return " Sheet updated." if res.get("ok") else " (Sheet not updated: row not found or Sheets unavailable.)"


def notes_field(notes: str, label: str) -> str:
    for line in (notes or "").splitlines():
        if line.startswith(label + ": "):
            return line[len(label) + 2:].strip()
    return ""


# ── Network steps (fail-soft; every miss is a skip, never a crash) ──────────

LNI_PAGE_SIZE = 200
LNI_MAX_PAGES = 8                 # per window: at most 1,600 small rows
LNI_RETRY_WAITS = (2, 5)          # seconds; L&I answers 503 now and then


async def _lni_page(client, params: dict, label: str) -> Optional[list]:
    """One page of licence rows, retried on a 5xx, 429 or network error.
    None means the page could not be read; [] means there were no more rows."""
    from app.skills.owner_finder import _WA_LNI_DATASET
    for wait in LNI_RETRY_WAITS + (None,):
        try:
            resp = await client.get(_WA_LNI_DATASET, params=params,
                                    headers={"Accept": "application/json"})
            if resp.status_code == 200:
                return resp.json() or []
            problem = f"status {resp.status_code}"
            retry = resp.status_code >= 500 or resp.status_code == 429
        except Exception as e:
            problem, retry = f"{type(e).__name__}: {e}", True
        if not retry or wait is None:
            break
        await asyncio.sleep(wait)
    logger.warning(f"[NEW_SHOPS] L&I fetch failed for {label}: {problem}")
    return None


async def fetch_candidates(today: date) -> list:
    """Licence rows, newest first within a window, windows taken in turn.

    The windows are interleaved so the brand-new shops, which rarely have a
    website yet, can't use up the whole day's site checks. [] on failure."""
    from app.skills.lead_gen_v3 import _get_http_client
    client = await _get_http_client()
    windows = WINDOWS + ((ENTRANT_WINDOW,) if entrants_enabled() else ())
    by_window: list = []
    for window in windows:
        rows: list = []
        for page in range(LNI_MAX_PAGES):
            batch = await _lni_page(client, {
                "$where": soql_where(window, today),
                "$select": ("businessname,primaryprincipalname,phonenumber,address1,address2,"
                            "city,state,contractorlicensenumber,licenseeffectivedate,"
                            "specialtycode1desc,specialtycode2desc,ubi"),
                # The licence number breaks ties, so pages never overlap.
                "$order": "licenseeffectivedate DESC, contractorlicensenumber",
                "$limit": str(LNI_PAGE_SIZE),
                "$offset": str(page * LNI_PAGE_SIZE),
            }, window[0])
            if batch is None:
                break
            for r in batch:
                r["_window"] = window[0]
            rows.extend(batch)
            if len(batch) < LNI_PAGE_SIZE:
                break
        by_window.append(rows)
    return [r for group in zip_longest(*by_window) for r in group if r is not None]


def permit_counts_from_rows(rows: list) -> dict:
    """{company key: permits} from Socrata group-by rows. Pure, unit-tested."""
    from app.skills.sheets_sync import outreach_company_key
    out: dict = {}
    for r in rows or []:
        key = outreach_company_key(str(r.get("contractorcompanyname") or ""))
        try:
            n = int(r.get("permits") or 0)
        except (TypeError, ValueError):
            n = 0
        if key and n:
            out[key] = out.get(key, 0) + n
    return out


async def fetch_permit_counts(today: date, days: int = 90) -> dict:
    """Seattle trade + building permits per contractor, last `days`. {} on failure.

    Matched by company name (trade permits carry no licence number), and
    building permits name a contractor on only about one in six, so a zero
    means nothing: this is a ranking boost, never a filter."""
    from app.skills.lead_gen_v3 import _get_http_client
    since = (today - timedelta(days=days)).isoformat()
    rows: list = []
    try:
        client = await _get_http_client()
    except Exception as e:
        logger.warning(f"[NEW_SHOPS] permit client failed: {e}")
        return {}
    page_size = permit_page_size()
    for url in SEATTLE_PERMIT_DATASETS:
        # Paged (one bounded response at a time) instead of one $limit=50000
        # pull, so a big dataset can never land as a single huge JSON body on
        # the 512 MB instance. Ordered so pages don't overlap; same rows.
        for page in range(PERMIT_MAX_PAGES):
            try:
                resp = await client.get(url, params={
                    "$select": "contractorcompanyname, count(*) AS permits",
                    "$where": f"contractorcompanyname IS NOT NULL AND issueddate >= '{since}'",
                    "$group": "contractorcompanyname",
                    "$order": "contractorcompanyname",
                    "$limit": str(page_size),
                    "$offset": str(page * page_size),
                }, headers={"Accept": "application/json"})
                if resp.status_code != 200:
                    logger.warning(f"[NEW_SHOPS] permits status {resp.status_code} for {url}")
                    break
                batch = resp.json() or []
                del resp
            except Exception as e:
                logger.warning(f"[NEW_SHOPS] permit fetch failed for {url}: {e}")
                break
            rows.extend(batch)
            if len(batch) < page_size:
                break
    return permit_counts_from_rows(rows)


# Seattle permit group-by paging. 50,000 rows in all, as before, but fetched
# 5,000 at a time.
PERMIT_MAX_PAGES = 10


def permit_page_size() -> int:
    try:
        n = int(os.getenv("NEW_SHOP_PERMIT_PAGE_SIZE", "5000") or 5000)
    except ValueError:
        n = 5000
    return max(100, min(n, 50000))


def site_check_concurrency() -> int:
    """How many new-shop website checks run at once. Env-tunable, default 3.

    Each check resolves a domain and reads up to three pages, so this is the
    main memory lever of the daily pick on the 512 MB instance."""
    try:
        n = int(os.getenv("NEW_SHOP_SITE_CHECK_CONCURRENCY", "3") or 3)
    except ValueError:
        n = 3
    return max(1, min(n, 8))


async def find_contact(row: dict) -> dict:
    """Website, socials and published email for one licence row."""
    from app.skills.website_resolver import _fetch, resolve_website
    import httpx
    business = row["businessname"].strip()
    site = await resolve_website(business, phone=row.get("phonenumber") or "",
                                 city=row.get("city") or "",
                                 state=(row.get("state") or "WA").strip().upper() or "WA")
    website = site.get("website") or ""
    if not website:
        return {"website": ""}
    contacts = {"instagram": "", "facebook": "", "email": ""}
    try:
        async with httpx.AsyncClient() as client:
            for path in ("", "/contact", "/contact-us"):
                html = await _fetch(client, website.rstrip("/") + path)
                if not html:
                    continue
                found = site_contacts(html, business, website)
                for k, v in found.items():
                    contacts[k] = contacts[k] or v
                if all(contacts.values()):
                    break
    except Exception as e:
        logger.debug(f"[NEW_SHOPS] contact pages failed for {business}: {e}")
    return {"website": website, **contacts}


async def _known_keys() -> tuple:
    """(business names, phones, IG handles) already stored or DMed."""
    from app.core.database import DatabaseManager
    from app.core.event_log import dm_status
    names, phones, handles = set(), set(), set()
    rows = await DatabaseManager.query(
        "SELECT business, phone, notes FROM leads WHERE client_id = 0", fetchall=True) or []
    for r in rows:
        r = dict(r)
        names.add((r.get("business") or "").strip().lower())
        if r.get("phone"):
            phones.add(r["phone"])
        ig = notes_field(r.get("notes") or "", "IG").lstrip("@").lower()
        if ig:
            handles.add(ig)
    st = await dm_status()
    handles |= set((st or {}).get("handles", {}).keys())
    return names, phones, handles


def operator_day_start_utc(now: Optional[datetime] = None) -> str:
    """Midnight in Mark's zone, as the UTC text SQLite stores in created_at."""
    from datetime import timezone
    from app.core.nova_chat import operator_zone
    zone = operator_zone()
    local = (now or datetime.now(timezone.utc)).astimezone(zone)
    start = local.replace(hour=0, minute=0, second=0, microsecond=0)
    return start.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


async def picked_today() -> list:
    """Today's picks, where "today" is Mark's day, not UTC's."""
    from app.core.database import DatabaseManager
    rows = await DatabaseManager.query(
        "SELECT id, business, email, phone, website, vertical, status, notes, owner FROM leads "
        "WHERE client_id = 0 AND notes LIKE ? AND created_at >= ? "
        "ORDER BY id ASC", (NOTES_MARKER + "%", operator_day_start_utc()), fetchall=True) or []
    return [dict(r) for r in rows]


async def run_daily_pick(max_checks: int = 40) -> dict:
    """Find up to the day's remaining picks and store them. Never sends."""
    from app.core.database import DatabaseManager
    from app.skills.lead_gen_v3 import _attach_wa_principal_counts, _normalize_phone_to_e164
    from app.skills.owner_finder import _is_plausible_name, _person_from_principal

    report = {"stored": 0, "checked": 0, "no_contact": 0, "skipped": {}, "candidates": 0,
              "sheet_rows": 0, "entrants": 0, "permit_matches": 0, "needs_contact_rows": 0}
    if os.getenv(_ENV_FLAG, "1") != "1":
        report["disabled"] = True
        return report
    have = len(await picked_today())
    want = DAILY_CAP - have
    if want <= 0:
        return report

    today = date.today()
    rows = await fetch_candidates(today)
    report["candidates"] = len(rows)
    checked = await DatabaseManager.get_state(_CHECKED_KEY, {}) or {}
    if not isinstance(checked, dict):
        checked = {}
    cutoff = (today - timedelta(days=_RECHECK_DAYS)).isoformat()
    checked = {k: v for k, v in checked.items() if v >= cutoff}
    names, phones, handles = await _known_keys()
    sheet_keys: set = set()
    if rows and _sheet_enabled():
        from app.skills.sheets_sync import outreach_known_companies
        sheet_keys = await outreach_known_companies() or set()

    def _skip(why):
        report["skipped"][why] = report["skipped"].get(why, 0) + 1

    pool = []
    for r in rows:
        lic = (r.get("contractorlicensenumber") or "").strip()
        why = skip_reason(r)
        if why:
            _skip(why)
            continue
        if lic in checked:
            _skip("checked in the last 30 days")
            continue
        phone = _normalize_phone_to_e164(r.get("phonenumber") or "")
        if r["businessname"].strip().lower() in names or (phone and phone in phones):
            _skip("already stored or contacted")
            continue
        if sheet_keys:
            from app.skills.sheets_sync import outreach_company_key
            if outreach_company_key(r["businessname"]) in sheet_keys:
                _skip("already on an Outreach tab")
                continue
        r["_phone"], r["_ubi"] = phone, (r.get("ubi") or "").strip()
        pool.append(r)

    # Big partner groups are established firms, not the shops we want --
    # except entrants, where an established firm entering WA is the point.
    # Only as many as could be checked today, with room for the ones dropped.
    pool = pool[:max_checks * 5]
    shells = [{"_ubi": r["_ubi"]} for r in pool]
    await _attach_wa_principal_counts(shells)
    max_p = int(os.getenv("NEW_SHOP_MAX_PRINCIPALS", "4") or 4)
    kept = []
    for r, s in zip(pool, shells):
        if r.get("_window") != ENTRANT_WINDOW[0] and int(s.get("principal_count") or 0) > max_p:
            _skip("established firm (many principals)")
        else:
            kept.append(r)

    # Shops already pulling Seattle permits go first (stable sort keeps the
    # newest-licence order within equal counts). Fail-soft: {} means no boost.
    permits = await fetch_permit_counts(today) if kept else {}
    if permits:
        from app.skills.sheets_sync import outreach_company_key
        for r in kept:
            r["_permits"] = permits.get(outreach_company_key(r["businessname"]), 0)
            if r["_permits"]:
                report["permit_matches"] += 1
        kept.sort(key=lambda r: -(r.get("_permits") or 0))

    sem = asyncio.Semaphore(site_check_concurrency())

    async def _look(r):
        async with sem:
            return r, await find_contact(r)

    for i in range(0, min(len(kept), max_checks), 8):
        if report["stored"] >= want:
            break
        for r, c in await asyncio.gather(*(_look(r) for r in kept[i:i + 8])):
            report["checked"] += 1
            checked[(r.get("contractorlicensenumber") or "").strip()] = today.isoformat()
            if report["stored"] >= want:
                continue
            if not (c.get("instagram") or c.get("facebook") or c.get("email")):
                report["no_contact"] += 1
                if _sheet_enabled() and report["needs_contact_rows"] < _needs_contact_cap():
                    from app.skills.sheets_sync import append_outreach_needs_contact
                    res = await append_outreach_needs_contact(
                        needs_contact_values(r, c, age_days(r, today) or 0))
                    report["needs_contact_rows"] += 1 if res.get("ok") else 0
                continue
            if c.get("instagram") and c["instagram"].lower() in handles:
                _skip("already DMed")
                continue
            is_entrant = r.get("_window") == ENTRANT_WINDOW[0]
            if is_entrant and report["entrants"] >= ENTRANT_DAILY_CAP:
                _skip("entrant cap reached today")
                continue
            days = age_days(r, today) or 0
            owner = _person_from_principal(r.get("primaryprincipalname") or "")
            lead = {
                "business": r["businessname"].strip(), "trade": trade_of(r),
                "city": r.get("city") or "", "licence": r.get("contractorlicensenumber"),
                "licensed": str(r.get("licenseeffectivedate") or "")[:10], "days_old": days,
                "window": r["_window"], "permits": r.get("_permits") or 0,
                "home_base": (f"{(r.get('city') or '').title()}, {(r.get('state') or '').upper()}"
                              if is_entrant else ""), **c,
            }
            row = {
                "business": lead["business"],
                "owner": owner if owner and _is_plausible_name(owner) else "",
                "owner_title": "Licence Principal", "owner_source": "wa_lni",
                "owner_confidence": 90,
                "phone": r["_phone"], "phone_source": "wa_lni", "phone_verified": True,
                "website": c["website"], "url": c["website"],
                "email": c.get("email") or "",
                "email_status": "scraped" if c.get("email") else "",
                "email_source": "website" if c.get("email") else "",
                "vertical": _TRADE_LABEL.get(lead["trade"], lead["trade"].title()),
                "state": (r.get("state") or "WA").strip().upper() or "WA",
                "status": STATUS_READY, "notes": build_notes(lead),
            }
            lead_id = await DatabaseManager.asave_lead(row)
            if lead_id and lead_id > 0:
                report["stored"] += 1
                if is_entrant:
                    report["entrants"] += 1
                if _sheet_enabled():
                    from app.skills.sheets_sync import append_outreach_ready
                    lead["owner"] = row["owner"]
                    res = await append_outreach_ready(outreach_values(lead))
                    report["sheet_rows"] = report.get("sheet_rows", 0) + (1 if res.get("ok") else 0)
                if c.get("instagram"):
                    handles.add(c["instagram"].lower())
            else:
                _skip("rejected or duplicate at storage")
    await DatabaseManager.set_state(_CHECKED_KEY, checked)
    logger.info(f"[NEW_SHOPS] {json.dumps(report)}")
    return report


# ── Telegram views ──────────────────────────────────────────────────────────

async def lead_by_id(lead_id: int) -> Optional[dict]:
    from app.core.database import DatabaseManager
    row = await DatabaseManager.query(
        "SELECT id, business, email, phone, website, vertical, status, notes, owner FROM leads "
        "WHERE id = ? AND client_id = 0 AND notes LIKE ?", (lead_id, NOTES_MARKER + "%"),
        fetchone=True)
    return dict(row) if row else None


def _lead_from_row(r: dict) -> dict:
    head = (r.get("notes") or "").splitlines()[0] if r.get("notes") else ""
    parts = [p.strip() for p in head.split("·")]
    return {"business": r["business"], "trade": (r.get("vertical") or "").lower(),
            "city": parts[2] if len(parts) > 2 else "",
            "window": notes_field(r.get("notes") or "", "Window") or "growing"}


def card(r: dict) -> str:
    notes = r.get("notes") or ""
    lead = _lead_from_row(r)
    lines = [f"#{r['id']} {r['business']} [{r.get('status')}]",
             notes.splitlines()[0] if notes else ""]
    for label in ("L&I", "Home base", "Seattle permits (90 days)", "IG", "FB"):
        v = notes_field(notes, label)
        if v:
            lines.append(f"{label}: {v}")
    if r.get("website"):
        lines.append(f"Website: {r['website']}")
    if r.get("email"):
        lines.append(f"Email (published on their site): {r['email']}")
    lines += [f"Pitch: {notes_field(notes, 'Pitch')}",
              "Ad Library: check by hand before sending.", ""]
    if notes_field(notes, "IG") or notes_field(notes, "FB"):
        lines += ["DM draft:", dm_draft(lead), ""]
    if r.get("email"):
        lines += ["Email draft:", email_draft(lead), ""]
    lines.append(f"Drafts only, nothing was sent. After you send it: /sent {r['id']}. "
                 f"If they answer: /replied {r['id']}.")
    return "\n".join(lines)


async def today_list() -> Optional[str]:
    """/leads view: today's picks, or None when there are none."""
    picks = await picked_today()
    if not picks:
        return None
    out = [f"Today's new-shop leads ({len(picks)} of {DAILY_CAP}). Drafts: /contact <id>"]
    for r in picks:
        ch = " + ".join(x for x, ok in (
            ("IG", notes_field(r.get("notes") or "", "IG")),
            ("FB", notes_field(r.get("notes") or "", "FB")),
            ("email", r.get("email"))) if ok)
        out.append(f"#{r['id']} {r['business']} · {r.get('vertical') or ''} · {ch} · {r['status']}")
    return "\n".join(out)


async def handle_status_command(text: str) -> Optional[str]:
    """/sent <id> and /replied <id> for new-shop leads. None if neither."""
    from app.core.database import DatabaseManager
    from app.core.event_log import DM_DAILY_CAP, alog_event, dm_status
    m = re.fullmatch(r"/(sent|replied)(?:@\w+)?\s+#?(\d+)(?:\s+(.*))?", (text or "").strip(), re.I)
    if not m:
        if re.match(r"/(sent|replied)\b", (text or "").strip(), re.I):
            return "Usage: /sent 12 or /replied 12 (the number from /leads)."
        return None
    cmd, lead_id = m.group(1).lower(), int(m.group(2))
    r = await lead_by_id(lead_id)
    if not r:
        return f"No new-shop lead #{lead_id}. Nothing was changed."
    ig = notes_field(r.get("notes") or "", "IG").lstrip("@").lower()
    handle = ig or f"lead{lead_id}"
    if cmd == "sent":
        before = await dm_status()
        if not await alog_event(lead_id, "dm_sent", "desk",
                                payload={"handle": handle, "note": "new-shop lead"}):
            return "Couldn't log it. Nothing was changed; try again."
        await DatabaseManager.query("UPDATE leads SET status = 'Contacted', "
                                    "updated_at = CURRENT_TIMESTAMP WHERE id = ?", (lead_id,))
        n = (before["sent_today"] + 1) if before else None
        tail = f" Today: {n} of {DM_DAILY_CAP}." if n is not None else ""
        if n is not None and n > DM_DAILY_CAP:
            tail += " That's over your daily limit. Stop for today."
        note = await _sheet_status(display_name(r["business"]), "Sent")
        return f"Marked #{lead_id} {r['business']} as Sent.{tail}{note}"
    if not await alog_event(lead_id, "dm_reply", "desk",
                            payload={"handle": handle, "note": "new-shop lead"}):
        return "Couldn't log it. Nothing was changed; try again."
    await DatabaseManager.query("UPDATE leads SET status = 'Replied', "
                                "updated_at = CURRENT_TIMESTAMP WHERE id = ?", (lead_id,))
    note = await _sheet_status(display_name(r["business"]), "Replied")
    return (f"Marked #{lead_id} {r['business']} as Replied.{note} Answer them by hand; "
            "then offer a short call.")


async def mark_contacted_by_handle(handle: str) -> Optional[int]:
    """When /dm @handle matches a new-shop lead's IG, move it to Contacted."""
    from app.core.database import DatabaseManager
    h = (handle or "").lstrip("@").lower()
    if not h:
        return None
    rows = await DatabaseManager.query(
        "SELECT id, business, notes FROM leads WHERE client_id = 0 AND status = ? AND notes LIKE ?",
        (STATUS_READY, NOTES_MARKER + "%"), fetchall=True) or []
    for r in rows:
        r = dict(r)
        if notes_field(r.get("notes") or "", "IG").lstrip("@").lower() == h:
            await DatabaseManager.query("UPDATE leads SET status = 'Contacted', "
                                        "updated_at = CURRENT_TIMESTAMP WHERE id = ?", (r["id"],))
            await _sheet_status(display_name(r.get("business") or ""), "Sent")
            return r["id"]
    return None
