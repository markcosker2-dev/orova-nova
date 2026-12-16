"""Client Engine orchestration: one lead in, stored, rated, reply ready, owner told.

`Deps` carries every side effect, so the same code runs in production (real DB,
opt-out list, Telegram, approval gate) and in the demo (throwaway DB, nothing
leaves the process).
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable, Optional

from app.client_engine import contact, meta, qualify, store
from app.client_engine.config import ClientConfig

logger = logging.getLogger(__name__)


async def _prod_is_suppressed(phone: str) -> bool:
    from app.core.dnc import is_suppressed
    return await is_suppressed(phone)


async def _prod_add_suppression(phone: str, reason: str) -> bool:
    from app.core.dnc import add_suppression
    return await add_suppression(phone, reason)


async def _prod_notify(text: str) -> None:
    try:
        from app.worker import send_telegram_report
        # Plain text: lead names, emails and reply drafts often hold "_" or "*",
        # which break Telegram Markdown and get the whole alert rejected.
        await send_telegram_report(text, parse_mode=None)
    except Exception as e:
        logger.warning(f"[CLIENT ENGINE] Owner alert failed: {type(e).__name__}")


async def _prod_approval(kind: str, params: dict, reason: str) -> bool:
    from app.core.approval_gate import gate_allows
    return await gate_allows(kind, params, reason)


@dataclass
class Deps:
    query: Callable[..., Awaitable[Any]] = field(default_factory=store.default_query)
    is_suppressed: Callable[[str], Awaitable[bool]] = _prod_is_suppressed
    add_suppression: Callable[[str, str], Awaitable[bool]] = _prod_add_suppression
    notify: Callable[[str], Awaitable[None]] = _prod_notify
    approval_gate: Optional[Callable[..., Awaitable[bool]]] = _prod_approval
    now: Callable[[], datetime] = lambda: datetime.now(timezone.utc)
    is_demo: bool = False


def owner_alert(cfg: ClientConfig, lead: dict, decision: contact.ContactDecision) -> str:
    name = qualify.first_name(lead.get("full_name", "")) or "A new lead"
    reasons = ", ".join(json.loads(lead.get("rating_reasons") or "[]"))
    rating = (lead.get("rating") or "").upper()
    lines = [f"{'[DEMO] ' if lead.get('is_demo') else ''}New {rating} lead for "
             f"{cfg.business_name or 'client ' + str(cfg.client_id)}: {name}"
             f"{', ' + lead['zip'] if lead.get('zip') else ''}.",
             f"Why: {reasons or 'no answers to rate'}."]
    if decision.action == contact.NO_CONTACT:
        lines.append(f"Don't contact: {'; '.join(decision.reasons)}.")
        return "\n".join(lines)
    if lead.get("phone"):
        lines.append(f"Phone: {lead['phone']}")
    elif lead.get("email"):
        lines.append(f"Email: {lead['email']}")
    if decision.action == contact.AUTO_SEND:
        lines.append("First reply sent automatically.")
    else:
        when = "after contact hours open" if decision.send_after else "now"
        lines.append(f"Reply ready to send by hand {when}:")
        lines.append(lead.get("reply_draft", ""))
    lines.append(f"Client lead #{lead.get('id')}: record replied, booked or opted out against this number.")
    return "\n".join(lines)


async def process_lead(deps: Deps, cfg: ClientConfig, *, intake_key: str,
                       answers: dict, consent: list, source: str = "meta",
                       ids: Optional[dict] = None, submitted_at: str = "") -> dict:
    """Store, rate and prepare the first reply for one lead. Idempotent on
    intake_key: a repeat delivery returns the stored lead and alerts nobody."""
    ids = ids or {}
    now = deps.now()
    fields = qualify.extract_fields(answers, cfg.field_map)
    suppressed = False
    if fields["phone"]:
        try:
            suppressed = await deps.is_suppressed(fields["phone"])
        except Exception:
            suppressed = True
    rating, reasons = qualify.rate(fields, cfg, suppressed=suppressed)
    consent_info = contact.consent_status(consent, cfg)
    consent_record = {"responses": consent, "checkbox_key": cfg.consent_checkbox_key,
                      "text_version": cfg.consent_text_version,
                      "has_consent": consent_info["has_consent"],
                      "why": consent_info["why"], "captured_at": store.utcnow_iso(now),
                      "form_id": ids.get("form_id", ""), "source": source}

    lead = {
        "client_id": cfg.client_id, "intake_key": intake_key, "source": source,
        "is_demo": 1 if deps.is_demo else 0,
        "page_id": ids.get("page_id", ""), "form_id": ids.get("form_id", ""),
        "ad_id": ids.get("ad_id", ""), "submitted_at": submitted_at,
        "received_at": store.utcnow_iso(now), "full_name": fields["full_name"],
        "phone": fields["phone"], "email": fields["email"], "zip": fields["zip"],
        "answers_json": answers, "consent_json": consent_record,
        "rating": rating, "rating_reasons": reasons,
    }
    decision = await contact.decide_contact(
        {**lead, "_consent": consent_info}, cfg, now, deps.is_suppressed, deps.approval_gate)
    lead["reply_draft"] = "" if decision.action == contact.NO_CONTACT else \
        contact.draft_reply(fields, rating, cfg, now)
    lead["reply_decision"] = decision.summary()
    lead["reply_ready_at"] = store.utcnow_iso(deps.now())

    lead_id, created = await store.insert_lead(deps.query, lead)
    stored = await store.get_lead(deps.query, lead_id)
    if not created:
        return {"lead": stored, "created": False, "decision": stored.get("reply_decision")}

    if decision.action == contact.AUTO_SEND:
        sender = contact.AUTO_CHANNELS.get(decision.channel)
        sent = False
        try:
            sent = bool(sender and await sender(stored, stored["reply_draft"]))
        except Exception as e:
            logger.error(f"[CLIENT ENGINE] Auto reply failed: {type(e).__name__}")
        if sent:
            await store.update_lead(deps.query, lead_id, first_reply_at=store.utcnow_iso(deps.now()))
        else:
            decision = contact.ContactDecision(contact.SEND_BY_HAND,
                                               reasons=["automatic send failed"])
            await store.update_lead(deps.query, lead_id, reply_decision=decision.summary())
        stored = await store.get_lead(deps.query, lead_id)

    await deps.notify(owner_alert(cfg, stored, decision))
    return {"lead": stored, "created": True, "decision": decision.summary()}


async def process_meta_notification(deps: Deps, note: dict, http_get=None) -> dict:
    """One parsed leadgen notification -> process_lead (or a stored stub)."""
    cfg = await store.config_for_page(deps.query, note.get("page_id", ""))
    if cfg is None:
        logger.warning(f"[CLIENT ENGINE] Lead for unmapped page {note.get('page_id')} ignored.")
        return {"status": "unmapped_page"}
    intake_key = f"meta:{note['leadgen_id']}"
    if await store.get_lead_by_key(deps.query, intake_key):
        return {"status": "duplicate"}
    graph = await meta.fetch_lead(note["leadgen_id"], note.get("page_id", ""), http_get=http_get)
    if graph is None:
        # Keep the ids so nothing is lost; the owner downloads the lead from
        # Meta and enters it by hand until the Page token is set.
        await deps.notify(f"New lead for {cfg.business_name or 'client ' + str(cfg.client_id)} "
                          f"arrived, but Nova can't read its answers (no Page token or the "
                          f"fetch failed). Open it in Meta Leads Center. Lead id "
                          f"{note['leadgen_id']}.")
        return {"status": "fetch_failed"}
    result = await process_lead(
        deps, cfg, intake_key=intake_key, answers=meta.answers_from_graph(graph),
        consent=meta.consent_from_graph(graph), source="meta",
        ids={"page_id": note.get("page_id", ""), "form_id": note.get("form_id", "") or graph.get("form_id", ""),
             "ad_id": note.get("ad_id", "") or graph.get("ad_id", "")},
        submitted_at=str(graph.get("created_time") or note.get("created_time") or ""))
    return {"status": "processed" if result["created"] else "duplicate",
            "lead_id": result["lead"]["id"], "rating": result["lead"]["rating"]}


# ── Stages a person records after intake ─────────────────────────────────

async def mark_replied(deps: Deps, lead_id: int, at: str = "") -> bool:
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or lead.get("first_reply_at"):
        return bool(lead)
    return await store.update_lead(deps.query, lead_id,
                                   first_reply_at=at or store.utcnow_iso(deps.now()))


async def record_booking(deps: Deps, lead_id: int, slot: str) -> bool:
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or lead.get("opted_out_at"):
        return False
    fields = {"booked_at": store.utcnow_iso(deps.now()), "booking_slot": (slot or "")[:64]}
    if not lead.get("first_reply_at"):
        fields["first_reply_at"] = fields["booked_at"]   # a booking means they were reached
    return await store.update_lead(deps.query, lead_id, **fields)


async def record_outcome(deps: Deps, lead_id: int, outcome: str) -> bool:
    if outcome not in store.OUTCOMES:
        raise ValueError(f"outcome must be one of {sorted(store.OUTCOMES)}")
    return await store.update_lead(deps.query, lead_id, outcome=outcome,
                                   outcome_at=store.utcnow_iso(deps.now()))


async def record_opt_out(deps: Deps, lead_id: int, how: str = "") -> bool:
    """Opt-out wins everywhere: the lead row AND the global suppression list,
    so no lane, client or OROVA's own, can contact the number again."""
    lead = await store.get_lead(deps.query, lead_id)
    if not lead:
        return False
    if lead.get("phone"):
        await deps.add_suppression(lead["phone"], f"client lead opt-out {how}".strip())
    return await store.update_lead(deps.query, lead_id,
                                   opted_out_at=store.utcnow_iso(deps.now()))
