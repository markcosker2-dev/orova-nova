"""The first reply: what to say, and whether anything may send it automatically.

v1 answer to "may it send automatically?" is always no in practice, because no
automated channel exists for clients yet (no SMS provider, no 10DLC brand
registration, no client AI calling). The gate is still written out in full so
that adding a channel later means passing every check below, not writing new
ones. For each lead the engine produces, within seconds:

  · a ready-to-send reply in the client's name, with an opt-out line
  · a decision: SEND_BY_HAND now / SEND_BY_HAND after contact hours open /
    NO_CONTACT (opted out, nothing to reach) / AUTO_SEND (unreachable in v1)

A person texting from the client's own phone is not automated messaging, which
is how client #1 runs (09-first-client-delivery.md §2).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Awaitable, Callable, Optional
from zoneinfo import ZoneInfo

from app.client_engine.qualify import (COLD, HOT, LATER_PREFIX, WARM, first_name,
                                       is_both, is_open_job, rate)

AUTO_SEND = "auto_send"
SEND_BY_HAND = "send_by_hand"
NO_CONTACT = "no_contact"

# channel name -> async sender(lead, text) -> bool. EMPTY in v1 on purpose:
# registering one is a change that needs Mark's approval (spend, 10DLC, TCPA
# review). Tests register a fake one to prove the gate.
AUTO_CHANNELS: dict[str, Callable[..., Awaitable[bool]]] = {}


@dataclass
class ContactDecision:
    action: str
    channel: str = ""
    send_after: str = ""            # ISO UTC; empty = now
    reasons: list = field(default_factory=list)

    def summary(self) -> str:
        return f"{self.action}: " + "; ".join(self.reasons)


def consent_status(consent: list, cfg) -> dict:
    """Did this lead tick THIS client's automated-contact box?

    Fails closed: no configured checkbox key, an unticked box, or a box with a
    different key all mean no consent. A public number or a form submission on
    its own is never consent (operating brief §2).
    """
    if not cfg.consent_checkbox_key:
        return {"has_consent": False, "why": "no consent checkbox configured for this client"}
    for item in consent or []:
        if item.get("key") == cfg.consent_checkbox_key:
            if item.get("checked"):
                return {"has_consent": True, "key": item["key"],
                        "text_version": cfg.consent_text_version or "",
                        "why": "ticked the client's consent box"}
            return {"has_consent": False, "why": "left the consent box unticked"}
    return {"has_consent": False, "why": "consent box not in this submission"}


def _local(now: datetime, cfg) -> datetime:
    try:
        tz = ZoneInfo(cfg.timezone or "America/Los_Angeles")
    except Exception:
        tz = ZoneInfo("America/Los_Angeles")
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return now.astimezone(tz)


def in_contact_hours(now: datetime, cfg) -> bool:
    start, end = cfg.contact_window()
    local = _local(now, cfg)
    return start <= local.hour < end


def next_contact_time(now: datetime, cfg) -> datetime:
    """The next moment contact hours open (UTC). `now` itself if they're open."""
    if in_contact_hours(now, cfg):
        return now
    start, _end = cfg.contact_window()
    local = _local(now, cfg)
    opening = local.replace(hour=start, minute=0, second=0, microsecond=0)
    if local.hour >= start:
        opening += timedelta(days=1)
    return opening.astimezone(timezone.utc)


def propose_slots(now: datetime, cfg, count: int = 3) -> list[str]:
    """Next few weekday call times inside working hours, client-local, ISO.

    Suggestions only: v1 does not read the client's calendar, so the owner
    confirms a time with the lead and records it with /booked.
    """
    start, end = cfg.contact_window()
    local = _local(now, cfg).replace(minute=0, second=0, microsecond=0) + timedelta(hours=2)
    slots: list[str] = []
    guard = 0
    while len(slots) < count and guard < 24 * 14:
        guard += 1
        if local.weekday() < 5 and start <= local.hour < end - 1:
            slots.append(local.isoformat())
            local += timedelta(hours=3)
            continue
        local += timedelta(hours=1)
    return slots


def draft_reply(fields: dict, rating: str, cfg, now: Optional[datetime] = None) -> str:
    """The first text, written as the client. Empty when nobody should be contacted."""
    name = first_name(fields.get("full_name", ""))
    hi = f"Hi {name}," if name else "Hi,"
    biz = cfg.business_name or "our team"
    job_type = (fields.get("job_type") or "").strip().lower()
    job = f"your {job_type} project" if job_type and not is_open_job(job_type) and not is_both(job_type) else "your project"
    job = job.replace(" project project", " project")
    stop = "Reply STOP to opt out."
    if rating == HOT:
        book = (f"You can pick a time here: {cfg.booking_url}" if cfg.booking_url
                else "Is today or tomorrow good for a quick call?")
        return (f"{hi} this is {biz}. Thanks for your request about {job}. "
                f"We'd like to set up a quick call to go over it. {book} {stop}")
    if rating == WARM:
        return (f"{hi} this is {biz}. Thanks for asking about {job}. "
                f"When would suit you for a quick call to talk it through? {stop}")
    if rating == COLD and any(r.startswith(LATER_PREFIX) for r in rate(fields, cfg)[1]):
        # A wanted job that is only further off: keep the door open.
        return (f"{hi} this is {biz}. Thanks for asking about {job}. "
                f"Would a short call now to talk through your timing help, "
                f"or should we check back closer to your start date? {stop}")
    if rating == COLD:
        return (f"{hi} this is {biz}. Thanks for reaching out about {job}. "
                f"From your answers it doesn't look like a job we can take on right now, "
                f"but we appreciate you thinking of us. {stop}")
    return ""


async def decide_contact(lead: dict, cfg, now: datetime, is_suppressed,
                         approval_gate=None, is_email_suppressed=None) -> ContactDecision:
    """Decide how the first reply goes out. Every check fails closed.

    `is_suppressed(phone) -> bool` is the global opt-out list (app/core/dnc.py
    in production). `approval_gate(kind, params, reason) -> bool` is
    app/core/approval_gate.gate_allows, kind "reply" (REPLIES_AUTOPILOT=0 by
    default, so every automated reply would need Mark's single-use approval).
    """
    reasons: list[str] = []
    phone = lead.get("phone") or ""
    if lead.get("opted_out_at"):
        return ContactDecision(NO_CONTACT, reasons=["opted out"])
    if not phone and not lead.get("email"):
        return ContactDecision(NO_CONTACT, reasons=["no phone or email on the form"])
    if phone:
        try:
            if await is_suppressed(phone):
                return ContactDecision(NO_CONTACT, reasons=["on the opt-out list"])
        except Exception:
            return ContactDecision(NO_CONTACT, reasons=["opt-out list unreadable (fail-closed)"])

    if lead.get("email") and is_email_suppressed is not None:
        try:
            if await is_email_suppressed(lead["email"]):
                return ContactDecision(NO_CONTACT, reasons=["on the opt-out list"])
        except Exception:
            return ContactDecision(NO_CONTACT, reasons=["opt-out list unreadable (fail-closed)"])

    send_after = "" if in_contact_hours(now, cfg) else \
        next_contact_time(now, cfg).strftime("%Y-%m-%dT%H:%M:%SZ")
    if send_after:
        reasons.append("outside contact hours")

    channel = next((c for c in cfg.auto_channels if c in AUTO_CHANNELS), "")
    consent = lead.get("_consent") or {}
    blockers = []
    if not channel:
        blockers.append("no automated channel set up for this client")
    if not consent.get("has_consent"):
        blockers.append(f"no automated-contact consent ({consent.get('why', 'not recorded')})")
    if send_after:
        blockers.append("waits for contact hours")
    if not blockers and approval_gate is not None:
        try:
            approved = await approval_gate(
                "reply", {"client_lead": lead.get("intake_key"), "channel": channel},
                f"First reply to a {lead.get('rating', '')} client lead")
        except Exception:
            approved = False
        if not approved:
            blockers.append("waiting for approval")
    elif not blockers and approval_gate is None:
        blockers.append("no approval gate wired (fail-closed)")

    if not blockers:
        return ContactDecision(AUTO_SEND, channel=channel, reasons=["all checks passed"])
    return ContactDecision(SEND_BY_HAND, send_after=send_after, reasons=reasons + blockers)
