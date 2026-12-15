"""Unified SDR event log (ADR-0007) — the pipeline's ground truth.

Append-only record of everything that happens to a prospect: discovered,
scored, outreach sent, reply received, meeting booked/held. The Coach
(learning loop) reads THIS, not scattered per-feature tables; stage-conversion
metrics (sent→reply→booked) are queries over it.

M1 scope (additive only — deliberately breaks nothing):
  - the `events` table + fail-open loggers
  - wired at: lead creation (hunt + CSV), every send_outreach success
  - existing tables (outreach_outcomes etc.) keep working unchanged; they
    migrate onto this spine in a later, separate change.

Logging must NEVER break the pipeline: every public function here swallows
its own errors after logging a warning (fail-open, same posture as the rest
of app/).
"""
import json
import re
import logging

from app.core.database import DatabaseManager

logger = logging.getLogger(__name__)

_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    prospect_id INTEGER,
    campaign_id INTEGER DEFAULT 0,
    agent TEXT,
    event_type TEXT,
    variant_id TEXT DEFAULT '',
    payload TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_events_prospect ON events(prospect_id);
CREATE INDEX IF NOT EXISTS idx_events_type_ts ON events(event_type, ts);
"""


async def ensure_events_table() -> bool:
    """Create the events table + indexes (idempotent). Returns True on success."""
    try:
        for stmt in _TABLE_SQL.strip().split(";"):
            if stmt.strip():
                await DatabaseManager.query(stmt, ())
        return True
    except Exception as e:
        logger.warning(f"[EVENTS] table init failed (non-fatal): {e}")
        return False


async def alog_event(prospect_id: int, event_type: str, agent: str,
                     payload: dict | None = None, campaign_id: int = 0,
                     variant_id: str = "") -> bool:
    """Append one event; report success while never raising into the caller."""
    try:
        result = await DatabaseManager.query(
            "INSERT INTO events (prospect_id, campaign_id, agent, event_type, variant_id, payload) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (int(prospect_id or 0), int(campaign_id), agent, event_type,
             variant_id, json.dumps(payload or {}, ensure_ascii=False)[:2000]),
        )
        if (isinstance(result, dict) and result.get("status") == "ok"
                and result.get("rows_affected") == 1):
            return True
        logger.warning(f"[EVENTS] log '{event_type}' did not confirm an inserted row")
    except Exception as e:
        logger.warning(f"[EVENTS] log '{event_type}' failed (non-fatal): {e}")
    return False


async def aget_events(prospect_id: int | None = None, event_type: str | None = None,
                      limit: int = 200) -> list:
    """Fetch events, newest first. For the Coach / reporting / debugging."""
    try:
        clauses, params = [], []
        if prospect_id is not None:
            clauses.append("prospect_id = ?"); params.append(int(prospect_id))
        if event_type:
            clauses.append("event_type = ?"); params.append(event_type)
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        rows = await DatabaseManager.query(
            # noqa-safe: `where` is built only from literal "col = ?" clauses
            # above; every value is bound in `params`. Nothing here is caller text.
            f"SELECT * FROM events {where} ORDER BY id DESC LIMIT ?",  # noqa: S608
            (*params, int(limit)), fetchall=True,
        )
        return [dict(r) for r in (rows or [])]
    except Exception as e:
        logger.warning(f"[EVENTS] fetch failed (non-fatal): {e}")
        return []


# ── Outcome capture (The Desk) ──────────────────────────────────────────────
# Only Mark knows whether a booked meeting was held, no-showed, or closed —
# without capturing that, the learning loop can never connect variants to what
# actually books and closes. One-tap Telegram command, deterministic (never
# routed through the brain).

# (event_type, status) — a status of None logs the event and leaves `status`
# alone. That is deliberate, not lazy: `status` is a PROJECTION of the event
# log (CLAUDE.md single-source-of-truth rule), and two of the values it can
# take reach much further than the label suggests.
#
#   · 'Invalid'   is EXCLUDED from the Sheets backup (durability.py:93), and
#                 boot restores FROM that backup onto an ephemeral disk. So
#                 marking a lead Invalid deletes it on the next deploy. A wrong
#                 phone number is not a wrong prospect, which is why
#                 `badnumber` carries its own status and never borrows this one.
#   · 'Contacted' enrols the lead into the cold / re-touch pool
#                 (_lead_repo.py:55). Right after a conversation, wrong after a
#                 voicemail — nobody has been contacted by a voicemail.
#
# A dial that changes nothing about where the lead stands changes no status.
_OUTCOME_MAP = {
    "booked": ("meeting_booked", "Meeting Booked"),
    "held": ("meeting_held", "Meeting Held"),
    "noshow": ("meeting_noshow", "No-Show"),
    "no-show": ("meeting_noshow", "No-Show"),
    "closed": ("deal_closed", "Closed Won"),
    "lost": ("deal_lost", "Closed Lost"),

    # ── dial dispositions, for a call placed BY HAND ────────────────────────
    # Added 2026-08-21. Every outcome above is post-meeting, so before this the
    # only loggable result of a dial was `booked` — roughly one dial in ten.
    # The other nine produced no record at all, which is precisely the biased
    # sample that cannot answer whether the ICP is real (ADR-0015 wants ~20
    # real conversations). `talked` is the one that moves the number that
    # matters: prospect conversations, still reading 0.
    "noanswer": ("call_no_answer", None),        # still callable — try again
    "na": ("call_no_answer", None),
    "voicemail": ("call_voicemail", None),       # a voicemail is not contact
    "vm": ("call_voicemail", None),
    "gatekeeper": ("call_gatekeeper", None),     # still callable — try again
    "gk": ("call_gatekeeper", None),
    "talked": ("call_talked", "Contacted"),      # a real conversation happened
    # Alias is "ni", NOT "no": "no" sits one keystroke from "noanswer" and
    # "noshow", and it is the alias that ARCHIVES the lead. A typo between a
    # dial worth retrying and a dial worth burying is not a typo worth allowing.
    "notinterested": ("call_not_interested", "Archived"),
    "ni": ("call_not_interested", "Archived"),
    "callback": ("call_callback", "Ready for Call"),
    "cb": ("call_callback", "Ready for Call"),
    "badnumber": ("call_bad_number", "Bad Number"),
    "bad": ("call_bad_number", "Bad Number"),
}

_OUTCOME_USAGE = (
    "Usage: /outcome <lead_id> <outcome> [notes]\n"
    "Dial:    noanswer|na · voicemail|vm · gatekeeper|gk · talked · "
    "notinterested|ni · callback|cb · badnumber|bad\n"
    "Meeting: booked · held · noshow · closed · lost\n"
    "e.g. /outcome 12 talked backlog is 3 weeks, wants to see numbers")


async def _mirror_dial_to_sheets(lead_id: int, event_type: str, notes: str) -> None:
    """Append a hand-placed dial to the CallLog tab.

    The `events` table is created fresh on boot (see CREATE TABLE above) and no
    sheet tab carries it, so on Render's ephemeral disk every disposition
    logged here dies at the next deploy — and deploys happen on every push to
    main. Sheets is the only tier that survives, which makes this mirror the
    difference between capturing twenty conversations and appearing to.

    Never fatal: the event log is the canonical record (CLAUDE.md), this is a
    projection of it. A Sheets outage must not cost Mark the reply.
    """
    try:
        from app.skills.sheets_sync import log_call_to_sheets
        row = await DatabaseManager.query(
            "SELECT business, phone FROM leads WHERE id = ?", (lead_id,), fetchone=True)
        await log_call_to_sheets({
            "call_id": f"desk-{lead_id}-{event_type}",
            "lead_id": lead_id,
            "business": (row["business"] if row else "") or "",
            "phone": (row["phone"] if row else "") or "",
            "outcome": event_type,
            "duration": "",
            "notes": notes,
        })
    except Exception as e:
        logger.warning(f"[EVENTS] CallLog mirror failed (event still logged): {e}")


async def handle_outcome_command(text: str) -> str | None:
    """Parse '/outcome <lead_id> <outcome> [notes]' from Telegram.

    Returns a reply string when `text` is an outcome command (including usage
    errors, so the user always gets feedback), or None when it isn't one —
    the caller then routes the message onward to the brain."""
    t = (text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].lower().split("@", 1)[0] != "/outcome":
        return None
    if len(parts) < 3:
        return _OUTCOME_USAGE
    try:
        lead_id = int(parts[1])
    except ValueError:
        return f"Lead id must be a number, got '{parts[1]}'.\n{_OUTCOME_USAGE}"
    if lead_id <= 0:
        return f"Lead id must be positive.\n{_OUTCOME_USAGE}"
    key = parts[2].lower()
    if key not in _OUTCOME_MAP:
        return f"Unknown outcome '{parts[2]}'.\n{_OUTCOME_USAGE}"
    notes = parts[3].strip() if len(parts) > 3 else ""
    event_type, status = _OUTCOME_MAP[key]
    try:
        lead = await DatabaseManager.query(
            "SELECT id FROM leads WHERE id = ? AND client_id = 0", (lead_id,), fetchone=True)
    except Exception as e:
        logger.warning(f"[EVENTS] outcome lead lookup failed: {e}")
        return "Could not verify the lead. No outcome was recorded; try again."
    if not lead:
        return f"No OROVA lead found with id {lead_id}. No outcome was recorded."
    if not await alog_event(lead_id, event_type, "desk", payload={"notes": notes}):
        return f"Could not record '{event_type}' for lead {lead_id}; try again."
    if event_type.startswith("call_"):
        await _mirror_dial_to_sheets(lead_id, event_type, notes)
    if status is None:
        return f"Logged '{event_type}' for lead {lead_id} (status unchanged)."
    try:
        updated = await DatabaseManager.query(
            "UPDATE leads SET status = ? WHERE id = ? AND client_id = 0", (status, lead_id))
        if (not isinstance(updated, dict) or updated.get("status") != "ok"
                or updated.get("rows_affected") != 1):
            return f"Logged '{event_type}' for lead {lead_id}; status update failed. The event remains recorded."
    except Exception as e:
        logger.warning(f"[EVENTS] lead status update failed (event still logged): {e}")
        return f"Logged '{event_type}' for lead {lead_id}; status update failed. The event remains recorded."
    return f"Logged '{event_type}' for lead {lead_id} → status '{status}'."


# ── Hand-sent DM log (Telegram /dm, /reply, /dms) ───────────────────────────
# Mark sends prospect DMs by hand (Instagram / Facebook / LinkedIn), max 5 a
# day. Before this, nothing recorded them, so "how many DMs, how many replies"
# lived in his head. Each DM and reply is one event on this same spine
# (extension-first rule): prospect_id 0, the handle in the payload, because
# most DM prospects are social handles with no `leads` row. The DB (and with
# it this table) is restored from the Drive snapshot on boot.
#
# Deterministic, like /outcome: never routed through the brain, and it only
# RECORDS what Mark did by hand. It sends nothing.

DM_DAILY_CAP = 5
DM_FOLLOWUP_AFTER_DAYS = 4  # playbook: one follow-up 4-5 days after the opener
_DM_TYPES = ("dm_sent", "dm_reply", "dm_declined")
_DM_HANDLE_RE = re.compile(r"^@?([A-Za-z0-9._-]{1,60})$")
# A decline is final: no follow-up is suggested and a later /dm warns.
_DM_DECLINE_WORDS = {"stop", "no", "ni", "notinterested", "declined", "optout"}

_DM_USAGE = (
    "Log the DMs you send by hand (nothing is sent by me):\n"
    "/dm @handle [note]: you sent a DM (a second /dm to the same handle is the follow-up)\n"
    "/reply @handle [note]: they replied\n"
    "/reply @handle stop [note]: they said no or asked you to stop (no more follow-ups)\n"
    "/dms: today's count and follow-ups due")


def _dm_handle(raw: str) -> str | None:
    m = _DM_HANDLE_RE.match((raw or "").strip())
    return m.group(1).lower() if m else None


def _operator_date(ts: str, zone):
    """Event ts (SQLite CURRENT_TIMESTAMP, UTC) → the operator's local date."""
    from datetime import datetime, timezone
    dt = datetime.strptime(str(ts)[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return dt.astimezone(zone).date()


async def dm_status(now=None) -> dict | None:
    """Counts and follow-ups from the DM events, in Mark's time zone.

    Returns None when the events can't be read, so callers say "unknown"
    instead of reporting a false zero."""
    from datetime import datetime, timezone
    from app.core.nova_chat import operator_zone
    zone = operator_zone()
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(zone).date()
    try:
        rows = await DatabaseManager.query(
            "SELECT ts, event_type, payload FROM events "
            "WHERE event_type IN (?, ?, ?) AND ts >= datetime('now', '-60 days') "
            "ORDER BY id ASC",
            _DM_TYPES, fetchall=True,
        )
    except Exception as e:
        logger.warning(f"[EVENTS] DM read failed: {e}")
        return None
    handles: dict = {}
    sent_today = sent_yesterday = 0
    totals = {t: 0 for t in _DM_TYPES}
    week = {"first_dm": 0, "followup": 0, "dm_reply": 0, "dm_declined": 0}
    for r in rows or []:
        r = dict(r)
        try:
            handle = json.loads(r.get("payload") or "{}").get("handle")
            day = _operator_date(r["ts"], zone)
        except (ValueError, TypeError, KeyError):
            continue
        if not handle:
            continue
        kind = r["event_type"]
        totals[kind] += 1
        h = handles.setdefault(handle, {"sent": 0, "last_sent": None,
                                        "replied": False, "declined": False})
        if (today - day).days < 7:
            if kind == "dm_sent":
                week["followup" if h["sent"] else "first_dm"] += 1
            else:
                week[kind] += 1
        if kind == "dm_sent":
            h["sent"] += 1
            h["last_sent"] = day
            if day == today:
                sent_today += 1
            elif (today - day).days == 1:
                sent_yesterday += 1
        elif kind == "dm_reply":
            h["replied"] = True
        else:
            h["declined"] = True
    followups = sorted(
        (h["last_sent"], name) for name, h in handles.items()
        if h["sent"] == 1 and not h["replied"] and not h["declined"]
        and h["last_sent"] and (today - h["last_sent"]).days >= DM_FOLLOWUP_AFTER_DAYS
    )
    return {
        "today": today, "sent_today": sent_today, "sent_yesterday": sent_yesterday,
        "followups_due": [name for _, name in followups],
        "totals": totals, "week": week, "handles": handles,
    }


def dm_summary_text(st: dict | None) -> str:
    if st is None:
        return "I couldn't read the DM log just now, so these counts are unknown. Try /dms again."
    due = st["followups_due"]
    lines = [
        f"DMs today: {st['sent_today']} of {DM_DAILY_CAP}. Yesterday: {st['sent_yesterday']}.",
        ("Follow-ups due (no reply after "
         f"{DM_FOLLOWUP_AFTER_DAYS}+ days): " + ", ".join(f"@{h}" for h in due[:8])
         + (f" and {len(due) - 8} more" if len(due) > 8 else ""))
        if due else "No follow-ups due.",
        (f"Last 60 days: {st['totals']['dm_sent']} DMs logged, "
         f"{st['totals']['dm_reply']} replies, {st['totals']['dm_declined']} said no."),
    ]
    return "\n".join(lines)


async def handle_dm_command(text: str) -> str | None:
    """Parse /dm, /reply and /dms. Returns None when `text` is none of them."""
    parts = (text or "").strip().split(maxsplit=2)
    if not parts:
        return None
    cmd = parts[0].lower().split("@", 1)[0]
    if cmd == "/dms":
        return dm_summary_text(await dm_status())
    if cmd not in ("/dm", "/reply"):
        return None
    if len(parts) < 2:
        return _DM_USAGE
    handle = _dm_handle(parts[1])
    if not handle:
        return f"'{parts[1][:40]}' doesn't look like a handle. Nothing was logged.\n{_DM_USAGE}"
    note = parts[2].strip() if len(parts) > 2 else ""

    before = await dm_status()
    prior = (before or {}).get("handles", {}).get(handle, {})

    if cmd == "/dm":
        if not await alog_event(0, "dm_sent", "desk", payload={"handle": handle, "note": note[:500]}):
            return f"Couldn't log the DM to @{handle}. Nothing was recorded; try again."
        n_today = (before["sent_today"] + 1) if before else None
        kind = "follow-up" if prior.get("sent") else "first DM"
        reply = [f"Logged {kind} to @{handle}."]
        if n_today is None:
            reply.append("Today's count is unknown (the log couldn't be read).")
        elif n_today > DM_DAILY_CAP:
            reply.append(f"That's {n_today} today, over your {DM_DAILY_CAP}-a-day limit. Stop for today.")
        else:
            reply.append(f"Today: {n_today} of {DM_DAILY_CAP}.")
        try:
            from app.skills.new_shop_finder import mark_contacted_by_handle
            lead_id = await mark_contacted_by_handle(handle)
            if lead_id:
                reply.append(f"New-shop lead #{lead_id} marked Sent.")
        except Exception as e:
            logger.warning(f"[EVENTS] new-shop status update failed: {e}")
        if prior.get("declined"):
            reply.append(f"Warning: @{handle} already said no. Don't message them again.")
        elif prior.get("sent", 0) >= 2:
            reply.append(f"That's DM number {prior['sent'] + 1} to @{handle}. One follow-up is the limit.")
        return " ".join(reply)

    words = note.split(maxsplit=1)
    declined = bool(words) and words[0].lower() in _DM_DECLINE_WORDS
    if declined:
        note = words[1] if len(words) > 1 else ""
    event_type = "dm_declined" if declined else "dm_reply"
    if not await alog_event(0, event_type, "desk", payload={"handle": handle, "note": note[:500]}):
        return f"Couldn't log the reply from @{handle}. Nothing was recorded; try again."
    tail = "" if prior.get("sent") else " (no DM to them is logged yet)"
    if declined:
        return f"Logged: @{handle} said no{tail}. No follow-ups will be suggested."
    return f"Logged reply from @{handle}{tail}. Answer them by hand; I'll stop suggesting a follow-up."
