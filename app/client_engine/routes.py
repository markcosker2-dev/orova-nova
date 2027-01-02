"""HTTP surface for the Client Engine (ADR-0029).

Public (Meta calls these, so no dashboard key; the POST is signature-checked):
  GET  /api/meta/leadgen/webhook   subscription handshake
  POST /api/meta/leadgen/webhook   new-lead notifications

Dashboard key required:
  POST /api/client-engine/clients/{id}/config      set a client's lead settings
  POST /api/client-engine/clients/{id}/leads       enter a lead by hand (CSV/Leads Center)
  POST /api/client-engine/leads/{id}/replied       the first reply went out (by hand)
  POST /api/client-engine/leads/{id}/booked        {"slot": "..."}
  POST /api/client-engine/leads/{id}/outcome       {"outcome": "attended|no_show|sold|lost|not_a_fit"}
  POST /api/client-engine/leads/{id}/opt-out       the lead asked to stop
  DELETE /api/client-engine/clients/{id}/leads/{lead_id}?confirm={lead_id}
  DELETE /api/client-engine/clients/{id}/leads?confirm={id}
  GET  /api/client-engine/backup-check
  GET  /api/client-engine/clients/{id}/report      ?days=7&spend=&format=json|text|html
  GET  /api/client-engine/demo                     ?format=json|text|html  (sample data only)

Nothing here sends a message to a lead. See contact.py for why.
"""
from __future__ import annotations

import asyncio
import json
import logging
import uuid
from typing import Any, Callable

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

from app.client_engine import demo, meta, pipeline, report, store
from app.client_engine.config import ClientConfig

logger = logging.getLogger(__name__)


async def backup_now() -> None:
    from app.skills.vault_skill import backup_database
    await backup_database()

_CONFIG_FIELDS = set(ClientConfig.__dataclass_fields__) - {"client_id", "business_name",
                                                           "auto_channels"}


async def _json_body(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Body must be JSON")
    if not isinstance(body, dict):
        raise HTTPException(status_code=400, detail="Body must be a JSON object")
    return body


def _render(r: dict, fmt: str):
    if fmt == "html":
        return HTMLResponse(report.to_html(r))
    if fmt == "text":
        return PlainTextResponse(report.to_text(r))
    return JSONResponse(r)


def build_router(auth_dependency: Callable[..., Any],
                 deps_factory: Callable[[], pipeline.Deps] = pipeline.Deps) -> APIRouter:
    router = APIRouter()
    auth = Depends(auth_dependency)

    # ── Meta webhook ─────────────────────────────────────────────────────
    @router.get("/api/meta/leadgen/webhook")
    async def meta_verify(request: Request):
        q = request.query_params
        challenge = meta.verify_subscription(q.get("hub.mode", ""), q.get("hub.verify_token", ""),
                                             q.get("hub.challenge", ""))
        if challenge is None:
            raise HTTPException(status_code=403, detail="Verification failed")
        return PlainTextResponse(challenge)

    @router.post("/api/meta/leadgen/webhook")
    async def meta_leadgen(request: Request):
        raw = await request.body()
        if not meta.signature_valid(raw, request.headers.get("x-hub-signature-256", "")):
            # Fails closed when META_APP_SECRET is unset, too.
            raise HTTPException(status_code=403, detail="Invalid signature")
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            raise HTTPException(status_code=400, detail="Body must be JSON")
        notes = meta.parse_webhook(payload)
        deps = deps_factory()

        # Answer only once each lead has its second copy: Meta retries a
        # failed delivery, and the intake key makes the retry harmless.
        retry = False
        for note in notes:
            try:
                result = await pipeline.process_meta_notification(deps, note)
                retry = retry or result.get("durable") is False
            except Exception as e:
                logger.error(f"[CLIENT ENGINE] Meta lead failed: {type(e).__name__}")
                retry = True
        if retry:
            raise HTTPException(status_code=503, detail="Lead not safely stored yet; retry")
        return {"status": "ok", "received": len(notes)}

    # ── Client settings and manual intake ────────────────────────────────
    @router.post("/api/client-engine/clients/{client_id}/config")
    async def set_config(client_id: int, request: Request, background: BackgroundTasks,
                         authorized: bool = auth):
        body = await _json_body(request)
        deps = deps_factory()
        current = await store.get_config(deps.query, client_id)
        if current is None:
            raise HTTPException(status_code=404, detail="Client not found")
        unknown = set(body) - _CONFIG_FIELDS
        if unknown:
            raise HTTPException(status_code=400, detail=f"Unknown or locked settings: {sorted(unknown)}")
        merged = json.loads(current.to_json())
        merged.update(body)
        cfg = ClientConfig.from_row(client_id, current.business_name, merged)
        if cfg.meta_page_id:
            other = await store.config_for_page(deps.query, cfg.meta_page_id)
            if other and other.client_id != client_id:
                raise HTTPException(status_code=409, detail="That Meta Page belongs to another client")
        await store.save_config(deps.query, cfg)
        # A lead copy can't rebuild the client's settings, so back these up now.
        background.add_task(backup_now)
        return {"status": "ok", "config": json.loads(cfg.to_json())}

    @router.post("/api/client-engine/clients/{client_id}/leads")
    async def manual_lead(client_id: int, request: Request, authorized: bool = auth):
        """A lead copied from Meta Leads Center or a CSV. `answers` uses the
        form's own keys; `consent` is the list of checkbox responses, if any."""
        body = await _json_body(request)
        answers = body.get("answers")
        if not isinstance(answers, dict) or not answers:
            raise HTTPException(status_code=400, detail="answers (object) is required")
        consent = body.get("consent") or []
        if not isinstance(consent, list):
            raise HTTPException(status_code=400, detail="consent must be a list")
        deps = deps_factory()
        cfg = await store.get_config(deps.query, client_id)
        if cfg is None:
            raise HTTPException(status_code=404, detail="Client not found")
        ref = str(body.get("leadgen_id") or "").strip()
        key = f"meta:{ref}" if ref.isdigit() else f"manual:{uuid.uuid4().hex}"
        result = await pipeline.process_lead(
            deps, cfg, intake_key=key, answers=answers, consent=consent, source="manual",
            submitted_at=str(body.get("submitted_at") or ""),
            is_test=body.get("test") is True)
        if result.get("deleted"):
            raise HTTPException(status_code=409, detail="That lead was deleted")
        lead = result["lead"]
        return {"status": "ok", "created": result["created"], "lead_id": lead["id"],
                "rating": lead["rating"], "reply_draft": lead["reply_draft"],
                "decision": lead["reply_decision"], "second_copy": result["durable"]}

    # ── Stages recorded by a person ──────────────────────────────────────
    async def _lead_or_404(deps, lead_id: int) -> dict:
        lead = await store.get_lead(deps.query, lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        return lead

    @router.post("/api/client-engine/leads/{lead_id}/replied")
    async def lead_replied(lead_id: int, authorized: bool = auth):
        deps = deps_factory()
        await _lead_or_404(deps, lead_id)
        await pipeline.mark_replied(deps, lead_id)
        return {"status": "ok"}

    @router.post("/api/client-engine/leads/{lead_id}/booked")
    async def lead_booked(lead_id: int, request: Request, authorized: bool = auth):
        body = await _json_body(request)
        deps = deps_factory()
        await _lead_or_404(deps, lead_id)
        if not await pipeline.record_booking(deps, lead_id, str(body.get("slot") or "")):
            raise HTTPException(status_code=409, detail="Lead opted out; not booked")
        return {"status": "ok"}

    @router.post("/api/client-engine/leads/{lead_id}/outcome")
    async def lead_outcome(lead_id: int, request: Request, authorized: bool = auth):
        body = await _json_body(request)
        deps = deps_factory()
        await _lead_or_404(deps, lead_id)
        try:
            await pipeline.record_outcome(deps, lead_id, str(body.get("outcome") or ""))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        return {"status": "ok"}

    @router.post("/api/client-engine/leads/{lead_id}/opt-out")
    async def lead_opt_out(lead_id: int, authorized: bool = auth):
        deps = deps_factory()
        await _lead_or_404(deps, lead_id)
        await pipeline.record_opt_out(deps, lead_id, "recorded on dashboard")
        return {"status": "ok"}

    @router.delete("/api/client-engine/clients/{client_id}/leads/{lead_id}")
    async def delete_lead(client_id: int, lead_id: int, confirm: int = 0,
                          authorized: bool = auth):
        """`confirm` must repeat the lead id."""
        if confirm != lead_id:
            raise HTTPException(status_code=400,
                                detail=f"Deleting is permanent. Add ?confirm={lead_id}")
        result = await pipeline.delete_lead(deps_factory(), client_id, lead_id, by="api")
        if not result["deleted"]:
            raise HTTPException(status_code=404, detail="Lead not found for that client")
        return {"status": "ok", "copy_removed": result["copy_removed"],
                "note": pipeline.deletion_message(result, lead_id)}

    @router.delete("/api/client-engine/clients/{client_id}/leads")
    async def delete_all_leads(client_id: int, confirm: int = 0, authorized: bool = auth):
        """End of an agreement. `confirm` must repeat the client id."""
        if confirm != client_id:
            raise HTTPException(status_code=400,
                                detail=f"Deleting is permanent. Add ?confirm={client_id}")
        result = await pipeline.delete_client_leads(deps_factory(), client_id, by="api")
        return {"status": "ok", **result}

    @router.get("/api/client-engine/backup-check")
    async def backup_check(authorized: bool = auth):
        """Client lead rows still held by each database backup in Drive."""
        from app.skills.vault_skill import client_rows_in_backups
        try:
            backups = await asyncio.to_thread(client_rows_in_backups)
        except Exception as e:
            logger.error(f"[CLIENT ENGINE] Backup check failed: {type(e).__name__}")
            raise HTTPException(status_code=503, detail="Could not read the backups")
        dirty = [b for b in backups if b["client_rows"] != 0]
        return {"status": "ok", "checked": len(backups), "clean": not dirty,
                "holding_client_rows_or_unreadable": dirty}

    # ── Reports ──────────────────────────────────────────────────────────
    @router.get("/api/client-engine/clients/{client_id}/report")
    async def client_report(client_id: int, days: int = 7, spend: float = 0.0,
                            format: str = "json", authorized: bool = auth):
        deps = deps_factory()
        r = await report.client_report(deps.query, client_id, days=min(max(days, 1), 92),
                                       spend=spend if spend > 0 else None, now=deps.now())
        if r is None:
            raise HTTPException(status_code=404, detail="Client not found")
        return _render(r, format)

    @router.get("/api/client-engine/demo")
    async def demo_report(format: str = "html", authorized: bool = auth):
        out = await demo.run_demo()
        if format == "json":
            return JSONResponse({"report": out["report"], "owner_alerts": out["alerts"]})
        return _render(out["report"], format)

    return router
