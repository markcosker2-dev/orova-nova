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

from app.client_engine import contact, durable, meta, qualify, store
from app.client_engine.config import ClientConfig

logger = logging.getLogger(__name__)


async def _prod_is_suppressed(phone: str) -> bool:
    from app.core.dnc import is_suppressed
    return await is_suppressed(phone)


async def _prod_add_suppression(phone: str, reason: str) -> bool:
    from app.core.dnc import add_suppression
    return await add_suppression(phone, reason)


async def _prod_is_email_suppressed(email: str) -> bool:
    from app.core.dnc import is_email_suppressed
    return await is_email_suppressed(email)


async def _prod_add_email_suppression(email: str, reason: str) -> bool:
    from app.core.dnc import add_email_suppression
    return await add_email_suppression(email, reason)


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
    is_email_suppressed: Callable[[str], Awaitable[bool]] = _prod_is_email_suppressed
    add_email_suppression: Callable[[str, str], Awaitable[bool]] = _prod_add_email_suppression
    copy: Any = field(default_factory=durable.DriveCopy)   # the second copy (ADR-0033)


def owner_alert(cfg: ClientConfig, lead: dict, decision: contact.ContactDecision) -> str:
    name = qualify.first_name(lead.get("full_name", "")) or "A new lead"
    reasons = ", ".join(json.loads(lead.get("rating_reasons") or "[]"))
    rating = (lead.get("rating") or "").upper()
    lines = [f"{'[DEMO] ' if lead.get('is_demo') else ''}{'[TEST] ' if lead.get('is_test') else ''}New {rating} lead for "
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
    ref = f"{cfg.client_id} {lead.get('id')}"
    lines.append(f"Client {cfg.client_id}, lead #{lead.get('id')}. Record with "
                 f"/lead replied {ref} or /lead booked {ref} <time>.")
    return "\n".join(lines)


async def process_lead(deps: Deps, cfg: ClientConfig, *, intake_key: str,
                       answers: dict, consent: list, source: str = "meta",
                       ids: Optional[dict] = None, submitted_at: str = "",
                       is_test: bool = False) -> dict:
    """Store, rate and prepare the first reply for one lead. Idempotent on
    intake_key: a repeat delivery returns the stored lead and alerts nobody."""
    ids = ids or {}
    now = deps.now()
    if await store.get_deletion(deps.query, durable.record_key(intake_key)):
        return {"lead": None, "created": False, "deleted": True, "durable": True}
    fields = qualify.extract_fields(answers, cfg.field_map)
    is_test = is_test or qualify.is_test_submission(answers)
    suppressed = False
    if fields["phone"]:
        try:
            suppressed = await deps.is_suppressed(fields["phone"])
        except Exception:
            suppressed = True
    if fields["email"] and not suppressed:
        try:
            suppressed = await deps.is_email_suppressed(fields["email"])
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
        "rating": rating, "rating_reasons": reasons, "is_test": 1 if is_test else 0,
    }
    decision = await contact.decide_contact(
        {**lead, "_consent": consent_info}, cfg, now, deps.is_suppressed, deps.approval_gate,
        deps.is_email_suppressed)
    lead["reply_draft"] = "" if decision.action == contact.NO_CONTACT else \
        contact.draft_reply(fields, rating, cfg, now)
    lead["reply_decision"] = decision.summary()
    lead["reply_ready_at"] = store.utcnow_iso(deps.now())

    lead_id, created = await store.insert_lead(deps.query, lead)
    stored = await store.get_lead(deps.query, lead_id)
    if not created:
        copied = True if stored.get("durable_at") else await save_copy(deps, lead_id)
        return {"lead": stored, "created": False, "decision": stored.get("reply_decision"),
                "durable": copied}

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

    copied = await save_copy(deps, lead_id)
    alert = owner_alert(cfg, stored, decision)
    if copied is False:
        alert += ("\nWARNING: this lead has no second copy yet (Drive failed). A restart "
                  "would lose it; it is also in Meta Leads Center.")
    elif copied is None and not deps.is_demo:
        alert += "\nWARNING: no Drive is set up, so this lead has no second copy."
    await deps.notify(alert)
    return {"lead": stored, "created": True, "decision": decision.summary(), "durable": copied}


async def process_meta_notification(deps: Deps, note: dict, http_get=None) -> dict:
    """One parsed leadgen notification -> process_lead (or a stored stub)."""
    cfg = await store.config_for_page(deps.query, note.get("page_id", ""))
    if cfg is None:
        logger.warning(f"[CLIENT ENGINE] Lead for unmapped page {note.get('page_id')} ignored.")
        return {"status": "unmapped_page"}
    intake_key = f"meta:{note['leadgen_id']}"
    if await store.get_deletion(deps.query, durable.record_key(intake_key)):
        return {"status": "deleted"}
    existing = await store.get_lead_by_key(deps.query, intake_key)
    if existing:
        copied = True if existing.get("durable_at") else await save_copy(deps, existing["id"])
        return {"status": "duplicate", "durable": copied}
    graph = await meta.fetch_lead(note["leadgen_id"], note.get("page_id", ""), http_get=http_get)
    if graph is None:
        # Keep the ids so nothing is lost; the owner downloads the lead from
        # Meta and enters it by hand until the Page token is set.
        await deps.notify(f"New lead for {cfg.business_name or 'client ' + str(cfg.client_id)} "
                          f"arrived, but Nova can't read its answers (no Page token or the "
                          f"fetch failed). Open it in Meta Leads Center. Lead id "
                          f"{note['leadgen_id']}.")
        # With a token this may be a passing fault, so let Meta retry. Without
        # one a retry can't help.
        token = meta.page_token_for(note.get("page_id", ""))
        return {"status": "fetch_failed", "durable": False if token else None}
    result = await process_lead(
        deps, cfg, intake_key=intake_key, answers=meta.answers_from_graph(graph),
        consent=meta.consent_from_graph(graph), source="meta",
        ids={"page_id": note.get("page_id", ""), "form_id": note.get("form_id", "") or graph.get("form_id", ""),
             "ad_id": note.get("ad_id", "") or graph.get("ad_id", "")},
        submitted_at=str(graph.get("created_time") or note.get("created_time") or ""))
    if result.get("deleted"):
        return {"status": "deleted"}
    return {"status": "processed" if result["created"] else "duplicate",
            "lead_id": result["lead"]["id"], "rating": result["lead"]["rating"],
            "durable": result["durable"]}


# ── Second copy, restore and deletion ────────────────────────────────────

async def save_copy(deps: Deps, lead_id: int) -> Optional[bool]:
    """Write the lead's second copy now. True done, False failed, None no Drive."""
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or lead.get("is_demo"):
        return None
    result = await deps.copy.save(lead)
    at = store.utcnow_iso(deps.now()) if result else ""
    if at != (lead.get("durable_at") or ""):
        await store.set_durable(deps.query, lead_id, at)
    return result


async def retry_pending(deps: Deps) -> None:
    for lead in await store.pending_copy(deps.query):
        if await save_copy(deps, lead["id"]) is not True:
            break
    for row in await store.pending_deletions(deps.query):
        if await deps.copy.delete(row["record_key"], _tombstone(row, {})) is True:
            await store.mark_copy_removed(deps.query, row["record_key"])


async def restore_from_copy(deps: Deps) -> dict:
    """Replay the second copy over the database, then retry failed writes.

    Reading comes first on purpose: a restored snapshot can hold an older row
    that still looks unsaved, and pushing it first would overwrite a newer copy."""
    records = await deps.copy.load()
    if records is None or records is False:
        return {"ok": records is None, "restored": 0, "deleted": 0}
    restored = deleted = 0
    for kind, key, data in sorted(records, key=lambda r: r[0] != "deleted"):
        if kind == "deleted":
            await store.log_deletion(deps.query, key, data.get("client_id", 0),
                                     data.get("lead_id", 0), data.get("deleted_at", ""),
                                     data.get("deleted_by", ""))
            await store.mark_copy_removed(deps.query, key)
            if data.get("opt_out_phone"):
                await deps.add_suppression(data["opt_out_phone"], "client lead opt-out")
            if data.get("opt_out_email"):
                await deps.add_email_suppression(data["opt_out_email"], "client lead opt-out")
            row = await deps.query("SELECT id, intake_key FROM client_leads WHERE client_id = ?",
                                   (int(data.get("client_id") or 0),), fetchall=True)
            for lead in row or []:
                if durable.record_key(lead["intake_key"]) == key:
                    await store.remove_lead(deps.query, lead["id"])
                    deleted += 1
        elif kind == "lead":
            if await store.get_deletion(deps.query, key):
                continue
            if data.get("opted_out_at"):
                await _suppress(deps, data, "client lead opt-out")
            restored += 1 if await store.put_record(deps.query, data) else 0
    await retry_pending(deps)
    return {"ok": True, "restored": restored, "deleted": deleted}


def _tombstone(row: dict, lead: dict) -> dict:
    """What remains of a deleted lead: no personal data, except the opt-out
    entry that keeps an opted-out person from being contacted again."""
    out = {k: row.get(k) for k in ("client_id", "lead_id", "deleted_at", "deleted_by")}
    if lead.get("opted_out_at"):
        out["opt_out_phone"] = lead.get("phone", "")
        out["opt_out_email"] = lead.get("email", "")
    return out


async def delete_lead(deps: Deps, client_id: int, lead_id: int, by: str) -> dict:
    """Delete one client's lead here and in its second copy, and log it."""
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or int(lead["client_id"]) != int(client_id):
        return {"deleted": False}
    key = durable.record_key(lead["intake_key"])
    at = store.utcnow_iso(deps.now())
    await store.log_deletion(deps.query, key, client_id, lead_id, at, by)
    await store.remove_lead(deps.query, lead_id)
    logger.info(f"[CLIENT ENGINE] Deleted lead {lead_id} of client {client_id} (by {by}).")
    copy = await deps.copy.delete(key, _tombstone(
        {"client_id": client_id, "lead_id": lead_id, "deleted_at": at, "deleted_by": by}, lead))
    if copy is not False:
        await store.mark_copy_removed(deps.query, key)
    return {"deleted": True, "copy_removed": copy}


async def delete_client_leads(deps: Deps, client_id: int, by: str) -> dict:
    """Every lead of one client, for the end of an agreement. Same path as one
    delete, so each is logged, verified in Drive and retried if it fails."""
    deleted = unverified = 0
    for lead in await store.leads_for_client(deps.query, client_id):
        result = await delete_lead(deps, client_id, lead["id"], by)
        deleted += 1 if result["deleted"] else 0
        unverified += 1 if result.get("copy_removed") is False else 0
    return {"deleted": deleted, "not_yet_removed_from_drive": unverified}


def deletion_message(result: dict, lead_id: int) -> str:
    if not result.get("deleted"):
        return f"Lead {lead_id} was not found for that client."
    lines = [f"Lead {lead_id} deleted and logged."]
    if result.get("copy_removed") is False:
        lines.append("Its Drive copy could NOT be removed yet; Nova will retry.")
    elif result.get("copy_removed"):
        lines.append("Its Drive copy is gone (checked).")
    lines.append("Still holding it: Nova's Telegram alert and Meta Leads Center. "
                 "Clear those by hand.")
    return " ".join(lines)


# ── Stages a person records after intake ─────────────────────────────────

async def mark_replied(deps: Deps, lead_id: int, at: str = "") -> bool:
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or lead.get("first_reply_at"):
        return bool(lead)
    return await _update(deps, lead_id, first_reply_at=at or store.utcnow_iso(deps.now()))


async def record_booking(deps: Deps, lead_id: int, slot: str) -> bool:
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or lead.get("opted_out_at"):
        return False
    fields = {"booked_at": store.utcnow_iso(deps.now()), "booking_slot": (slot or "")[:64]}
    if not lead.get("first_reply_at"):
        fields["first_reply_at"] = fields["booked_at"]   # a booking means they were reached
    return await _update(deps, lead_id, **fields)


async def record_outcome(deps: Deps, lead_id: int, outcome: str) -> bool:
    if outcome not in store.OUTCOMES:
        raise ValueError(f"outcome must be one of {sorted(store.OUTCOMES)}")
    return await _update(deps, lead_id, outcome=outcome, outcome_at=store.utcnow_iso(deps.now()))


async def record_opt_out(deps: Deps, lead_id: int, how: str = "") -> bool:
    """Opt-out wins everywhere: the lead row AND the global suppression list,
    so no lane, client or OROVA's own, can contact the number again."""
    lead = await store.get_lead(deps.query, lead_id)
    if not lead:
        return False
    await _suppress(deps, lead, f"client lead opt-out {how}".strip())
    return await _update(deps, lead_id, opted_out_at=store.utcnow_iso(deps.now()))


async def _suppress(deps: Deps, lead: dict, reason: str) -> None:
    if lead.get("phone"):
        await deps.add_suppression(lead["phone"], reason)
    if lead.get("email"):
        await deps.add_email_suppression(lead["email"], reason)


async def _update(deps: Deps, lead_id: int, **fields) -> bool:
    ok = await store.update_lead(deps.query, lead_id, **fields)
    if ok:
        await save_copy(deps, lead_id)
    return ok
