# OROVA Nova Agency Engine - V2.2.1 (Architect Overhaul)
import os
import sys
import json
import logging
import asyncio
import threading
import time
import httpx
import secrets
from typing import Optional
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from fastapi import FastAPI, Request, BackgroundTasks, HTTPException, Header, Depends
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()

# Add app and parent paths for modular imports
root_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, root_path)

from app.core.ai_client import UnifiedAIClient
from app.core.nova_chat import nova_reply
from app.core.router import Router
from app.core.database import DatabaseManager
from app.core.soul import AgentSoul
from app.skills.lead_gen_v3 import find_leads

from app.core.json_logger import configure_structured_logging

class BufferHandler(logging.Handler):
    def emit(self, record):
        try:
            _append_log(self.format(record))
        except NameError:
            pass  # Module still initializing

configure_structured_logging(level=logging.INFO)
logger = logging.getLogger()
logger.addHandler(BufferHandler())

# --- State ---
ai_client = UnifiedAIClient()
router = Router(lead_hunter=find_leads)
LOG_BUFFER = []
TOPIC_AGENT_MAP = {
    "1": "nova", "2": "nova", "3": "nova", "5": "nova", "6": "nova", "7": "nova"
}

# In-memory agent queue for Mission Control (simple, volatile)
AGENT_QUEUE = []
BACKGROUND_LOOP = None
_keep_alive_client = None  # Module-level sentinel for keep-alive httpx client
# What happened to the database on this boot, for the "back online" Telegram
# note. Render's free disk is wiped on every deploy, so this says whether the
# history (DM log, events) came back or started empty.
_boot_restore_note = "kept the existing database (no restore needed)"
_task_loop_event = asyncio.Event()  # Thread-safe event for task loop coordination
_shutdown_event = asyncio.Event()  # Graceful shutdown signal

def _get_background_loop():
    global BACKGROUND_LOOP
    if BACKGROUND_LOOP is not None and BACKGROUND_LOOP.is_running():
        return BACKGROUND_LOOP
    try:
        return asyncio.get_running_loop()
    except RuntimeError:
        return None


# Strong references to fire-and-forget tasks.
#
# asyncio keeps only a WEAK reference to a running task, so a task whose only
# other reference is a local in a request handler becomes collectable the
# moment that handler returns. The interpreter is free to destroy it mid-flight
# and the work simply never happens. This is documented behaviour, and it cost
# a silent no-op: POST /api/actions/hunt-leads returned "Lead hunt job
# initiated" and produced ZERO log lines — not even a failure, because a task
# torn down this way surfaces as CANCELLED and the error callback skipped
# cancelled tasks.
#
# Hold the reference until the task finishes, then drop it.
_BACKGROUND_TASKS: set = set()

# True while a bulk sheet resync is in flight. Single-process by design —
# Render runs one uvicorn worker, and a cross-process lock would be a bigger
# claim than the deployment actually supports.
_RESYNC_RUNNING: bool = False


def _keep(task, label: str):
    """Anchor a fire-and-forget task and make its ending audible."""
    _BACKGROUND_TASKS.add(task)
    task.add_done_callback(_BACKGROUND_TASKS.discard)

    def _report(t):
        if t.cancelled():
            # Never silent again. A cancelled background task is the exact
            # failure that looked like success here.
            logger.error(f"[{label}] Background task was CANCELLED before completing")
            return
        exc = t.exception()
        if exc:
            logger.error(f"[{label}] Background task failed: {exc!r}")

    task.add_done_callback(_report)
    return task


def _schedule_background(coro):
    """Schedule a fire-and-forget coroutine on the background loop.

    Callers hand in an already-created coroutine, so every path that can't
    schedule it must close() it — otherwise it leaks with a "never awaited"
    RuntimeWarning and the write silently vanishes. loop.create_task is only
    legal from the loop's own thread; _append_log fires from logging handlers
    on worker threads, so cross-thread callers must go through
    run_coroutine_threadsafe.
    """
    loop = _get_background_loop()
    if loop is None or not loop.is_running():
        coro.close()
        return None
    try:
        running = asyncio.get_running_loop()
    except RuntimeError:
        running = None
    try:
        if running is loop:
            return loop.create_task(coro)
        return asyncio.run_coroutine_threadsafe(coro, loop)
    except Exception:
        coro.close()
        return None


def _append_log(msg: str):
    # BufferHandler feeds this from the ROOT logger, so third-party URL logs
    # (httpx etc.) land here too — scrub before the dashboard-readable buffer
    # and the agent_logs state row ever see a credential.
    from app.core.json_logger import redact_secrets
    msg = redact_secrets(msg)
    LOG_BUFFER.append({"ts": datetime.now().strftime("%H:%M:%S"), "msg": msg})
    if len(LOG_BUFFER) > 100:
        LOG_BUFFER.pop(0)
    _schedule_background(DatabaseManager.set_state('agent_logs', LOG_BUFFER[-500:]))



from app.core.telegram_queue import tg_queue

# [P1] Mandatory Client Isolation Dependency
async def require_client(x_client_id: Optional[str] = Header(None), client_id: Optional[int] = None) -> int:
    resolved = None
    if x_client_id and x_client_id.isdigit(): resolved = int(x_client_id)
    elif client_id is not None: resolved = client_id
    if resolved is None or resolved < 1:
        raise HTTPException(status_code=401, detail="Valid client_id required")
    return resolved

from app.skills.agentmail_skill import check_replies
from app.skills.vault_skill import backup_database, restore_latest
from app.skills.sheets_sync import (restore_leads_from_sheets,
                                    restore_consent_from_sheets,
                                    update_lead_status_sheets)


async def _ensure_auxiliary_restore_schema() -> bool:
    """Rebuild tables lost by a swap/reset without discarding restored data."""
    from app.core.event_log import ensure_events_table
    from app.core.self_learning import ensure_tables

    ok = True
    for label, ensure in (("events", ensure_events_table), ("learning", ensure_tables)):
        try:
            if not await ensure():
                ok = False
                logger.error("[RESTORE] %s schema could not be ensured", label)
        except Exception as error:
            ok = False
            logger.error("[RESTORE] %s schema failed (%s)", label, type(error).__name__)
    return ok


@asynccontextmanager
async def lifespan(app: FastAPI):
    # [ENV] Report which capabilities are switched off for want of config, before
    # anything tries to use them. Replaces the deleted app/config.py: the config
    # failures that actually bit this system were silently-absent vars (an unset
    # postal address shipping non-compliant email, a retired Retell field, a flag
    # gating a dead endpoint), none of which typing would have caught.
    from app.core.hardening import log_env_contract_once, check_env_contract, health_checks
    log_env_contract_once()
    health_checks.register("env_contract", check_env_contract)

    # [WORKER] Start autonomous scheduler thread (FastAPI lifespan bootstraps all lanes)
    from app.worker import start_worker_scheduler, stop_worker_scheduler
    start_worker_scheduler()

    # [P5/P6] Run migrations and optimizations
    DatabaseManager.init_db()
    await DatabaseManager.run_phase5_migrations()
    DatabaseManager.mark_ready()
    await AgentSoul.initialize()

    # [R-08] Reload persisted CEO auto-execute proposals from DB
    try:
        from app.core.ceo_brain import _reload_pending_proposals
        count = await _reload_pending_proposals()
        logger.info(f"[CEO_BRAIN] Reloaded {count} pending auto-execute proposals from DB")
    except Exception as e:
        logger.warning(f"[CEO_BRAIN] Could not reload pending proposals: {e}")

    # [SELF-LEARNING] Bootstrap learning tables for trace/pattern/skill storage
    try:
        from app.core.self_learning import ensure_tables as ensure_learning_tables
        await ensure_learning_tables()
        logger.info("[SELF_LEARN] Learning tables initialized")
    except Exception as e:
        logger.warning(f"[SELF_LEARN] Table init failed: {e}")

    # [ADR-0007] Unified SDR event log (append-only pipeline ground truth)
    try:
        from app.core.event_log import ensure_events_table
        if await ensure_events_table():
            logger.info("[EVENTS] Event log ready")
    except Exception as e:
        logger.warning(f"[EVENTS] init failed (non-fatal): {e}")

    if await DatabaseManager.is_empty():
        # Drive snapshot FIRST: it restores everything (leads, outcomes,
        # learned strategies, memories). Sheets only holds leads, so trying
        # it first silently discards all learning data on every cold boot.
        logger.info("♻️ Database appears empty. Attempting Google Drive snapshot restore (full fidelity)...")
        # restore_latest() validates the snapshot and, when valid, swaps it in
        # cleanly (closes the pool + clears WAL sidecars). We re-init the pool
        # here. Guarded end-to-end: a bad snapshot must NEVER crash startup — an
        # unguarded open of a malformed DB exited the process with status 3
        # (2026-07-13), which kept every deploy from going live.
        restore_res = await restore_latest()
        restored_ok = False
        if restore_res.get("ok"):
            try:
                DatabaseManager._init_sqlite_fallback()
                await DatabaseManager.run_phase5_migrations()
                # The pre-swap bootstrap belongs to the replaced DB. An old
                # valid snapshot can predate BOTH event and learning tables.
                # Auxiliary failure is reported, never a reason to erase it.
                await _ensure_auxiliary_restore_schema()
                logger.info(f"♻️ Restored database snapshot from Drive: {restore_res.get('filename')}")
                restored_ok = True
                globals()["_boot_restore_note"] = (
                    f"restored everything from Drive backup {restore_res.get('filename')}")
            except Exception as adopt_err:
                logger.error(f"⚠️ Restored snapshot could not be opened ({adopt_err}); falling back to a fresh DB + Sheets.")
        if not restored_ok:
            # Give the Sheets fallback a clean, open, empty DB. restore_latest may
            # have closed the pool during a swap, so re-init unconditionally.
            try:
                DatabaseManager.reset_sqlite_fresh()
                # Re-create the non-core schema (2026-08-02). reset_sqlite_fresh
                # DELETES the database file, which destroys the events and
                # learning tables built earlier in this same boot — and only the
                # restore-SUCCESS branch above re-ensured them. Since the Drive
                # token expires every 7 days, this failure branch is the COMMON
                # path, which is why production logged `[EVENTS] log
                # 'lead_discovered' failed (non-fatal): no such table: events`
                # on a live hunt: ADR-0007's canonical event log did not exist.
                if await _ensure_auxiliary_restore_schema():
                    logger.info("[EVENTS] Event + learning tables rebuilt on the fresh DB")
            except Exception as reset_err:
                logger.critical(f"⚠️ DB reset after a failed restore failed: {reset_err}")
            # INFO, not WARNING (2026-08-02). Drive is the OPTIONAL tier — its
            # token expires every 7 days while the OAuth consent screen sits in
            # Testing, so this line fired on essentially every boot and read
            # like an incident when it is the documented steady state. Sheets
            # is the durable tier (app/core/durability.py); the real failure to
            # shout about is the Sheets path below, not this one.
            logger.info(f"ℹ️ No Drive snapshot ({restore_res.get('error') or 'unusable'}) — "
                        f"optional tier. Restoring leads from Google Sheets...")
            # Protect the good backup (2026-12-10). If Drive holds (or may
            # hold) a snapshot we could not adopt, this boot's thin database
            # must never be uploaded as the newest nova_backup_*: the next
            # deploy would restore it and the loss would become permanent.
            if restore_res.get("protect", True):
                from app.skills.vault_skill import set_degraded
                set_degraded(str(restore_res.get("error") or "restore failed")[:200])
                logger.critical(
                    "🚨 DRIVE RESTORE FAILED while backups may exist "
                    f"({restore_res.get('error')}). Running on a Sheets-only database. "
                    "Backups from this boot go to nova_degraded_* so the last good "
                    "snapshot stays the one that gets restored.")
            leads = await restore_leads_from_sheets()
            if restore_res.get("protect", True):
                globals()["_boot_restore_note"] = (
                    "FAILED to restore the Drive backup "
                    f"({str(restore_res.get('error') or 'unknown error')[:120]}). "
                    "Leads came back from Sheets, but the DM log and other history are "
                    "MISSING. The good Drive backup is protected: new backups are saved "
                    "as nova_degraded_* and are not restored. Send /restore to retry, "
                    "and do not merge anything until this is fixed")
            else:
                globals()["_boot_restore_note"] = (
                    "WARNING: no usable Drive backup, so leads came back from Sheets but "
                    "the DM log and other history started EMPTY")
            # The consent ledger lives in DatabaseManager state, which this
            # ephemeral disk has just destroyed. Rebuild it from the Consent
            # tab, or every lawfully-consented number is refused until someone
            # re-records it by hand.
            try:
                from app.core.call_consent import _CONSENT_KEY as _CK
                _consent = await restore_consent_from_sheets()
                if _consent:
                    await DatabaseManager.set_state(_CK, _consent)
            except Exception as _cerr:
                logger.warning(f"[CONSENT] Ledger restore failed ({_cerr}) — "
                               f"consented numbers will be refused until "
                               f"re-recorded. This blocks lawful calls; it "
                               f"never permits unlawful ones.")
            if leads:
                restored = 0
                for lead in leads:
                    # Per-lead guard: ONE malformed Sheet row must never kill
                    # the lifespan. An unguarded AttributeError here (int
                    # phone from a numeric Sheet cell) exited every fresh
                    # deploy with status 3 on 2026-07-21 — three consecutive
                    # update_failed deploys while the old image kept serving.
                    try:
                        if await DatabaseManager.asave_lead(lead) not in (-1, -2):
                            restored += 1
                    except Exception as row_err:
                        logger.error(f"⚠️ Skipping unrestorable Sheets lead "
                                     f"{str(lead.get('business', '?'))[:40]!r}: {row_err}")
                # Report the restore at a level that matches what it MEANS.
                # This line used to be flat INFO, so "Restored 1/4 leads" —
                # which on 2026-08-07 meant a 15-lead database had come back as
                # one row, twice in a day — read exactly like a healthy boot.
                # A recovery that thin is the loudest signal this system can
                # emit, and it was whispering.
                lost = len(leads) - restored
                msg = (f"♻️ Restored {restored}/{len(leads)} leads from Google Sheets "
                       f"(leads only — learning data starts fresh)")
                if restored == 0:
                    logger.error(f"🚨 RESTORE RECOVERED NOTHING. {msg}. The Leads sheet "
                                 f"had {len(leads)} candidate rows and none survived the "
                                 f"storage gate. Lead inventory is now empty.")
                elif restored < 5:
                    logger.warning(
                        f"🚨 BACKUP IS THIN — {msg}. Only {restored} lead(s) came back"
                        + (f"; {lost} sheet row(s) were rejected by the storage gate "
                           f"(usually test fixtures polluting the backup)" if lost else "")
                        + ". If production held more than this before the restart, the "
                          "durable tier is not capturing writes — check the "
                          "[DURABILITY] verification line on the next hunt.")
                else:
                    logger.info(msg)
            else:
                logger.warning("⚠️ No restoration source available. Starting with an empty database.")

        # Re-run after restore so any pending_proposal:* rows from the restored DB
        # are rescheduled into the CEO brain scheduler.
        try:
            from app.core.ceo_brain import _reload_pending_proposals
            count = await _reload_pending_proposals()
            logger.info(f"[CEO_BRAIN] Reloaded {count} pending auto-execute proposals after DB restore")
        except Exception as e:
            logger.warning(f"[CEO_BRAIN] Could not reload pending proposals after restore: {e}")

    # [HYGIENE] Lead data-integrity sweep — every boot, AFTER any restore.
    # Junk lives in the Drive snapshot and the Sheet (the live DB held the
    # repo's own sample_webhook_payload.json fixture as a "lead"), so cleaning
    # SQLite once is not enough: each deploy restores the junk again.
    try:
        from app.core.lead_hygiene import quarantine_invalid_leads
        await quarantine_invalid_leads()
    except Exception as e:
        logger.warning(f"[HYGIENE] boot sweep failed (non-fatal): {e}")

    # [CLIENT ENGINE] Replay the second copy of client leads (ADR-0033) over
    # whatever was restored: it is newer than any hourly snapshot, and it
    # carries the deletions a snapshot doesn't know about.
    try:
        from app.client_engine import pipeline as client_pipeline
        replay = await asyncio.wait_for(
            client_pipeline.restore_from_copy(client_pipeline.Deps()), timeout=120)
        if not replay["ok"]:
            logger.error("[CLIENT ENGINE] Could not read the client lead copies at boot; "
                         "retried with the hourly backup.")
        elif replay["restored"] or replay["deleted"]:
            logger.info(f"[CLIENT ENGINE] Replayed {replay['restored']} lead(s), "
                        f"removed {replay['deleted']} deleted one(s)")
    except Exception as e:
        logger.error(f"[CLIENT ENGINE] Lead copy replay failed: {type(e).__name__}")

    # [HERMESCLAW] Register all autonomous API endpoints
    from app.core.hermesclaw_endpoints import register_hermesclaw_routes
    register_hermesclaw_routes(app)
    
    # [P6] Do NOT install a SIGTERM handler here (fixed 2026-11-27).
    # loop.add_signal_handler(SIGTERM, ...) REPLACED uvicorn's own handler, so
    # a Render redeploy only drained the DB pool: uvicorn never began its
    # graceful shutdown, the lifespan shutdown below (Drive backup) never ran,
    # and Render SIGKILLed the process. uvicorn owns SIGTERM; DB connections
    # are closed at the END of the lifespan shutdown, after the backup.
    global BACKGROUND_LOOP
    BACKGROUND_LOOP = asyncio.get_running_loop()
    
    # [P6] Register Telegram Webhook
    tg_token = os.getenv("TELEGRAM_BOT_TOKEN")
    render_url = os.getenv("RENDER_EXTERNAL_URL")
    if tg_token and render_url:
        webhook_url = f"{render_url}/telegram"
        try:
            async with httpx.AsyncClient() as client:
                from app.core.hardening import telegram_webhook_secret
                tg_webhook_secret = telegram_webhook_secret()
                payload = {"url": webhook_url, "allowed_updates": ["message"]}
                if tg_webhook_secret:
                    payload["secret_token"] = tg_webhook_secret
                res = await client.post(
                    f"https://api.telegram.org/bot{tg_token}/setWebhook",
                    json=payload,
                    timeout=10
                )
                if res.status_code == 200:
                    logger.info(f"✅ Telegram webhook registered: {webhook_url}")
                else:
                    logger.warning(f"⚠️  Telegram webhook registration failed: {res.text}")
        except Exception as e:
            logger.warning(f"⚠️  Could not register Telegram webhook: {e}")
    else:
        logger.warning("⚠️ Telegram webhook not registered: TELEGRAM_BOT_TOKEN or RENDER_EXTERNAL_URL missing")
    
    # Hourly Drive backups run ONLY in the worker's Lane 5 (cloud_backup_job,
    # app/worker.py). A second timer here (vault_scheduler_loop) ran the same
    # backup every hour too, and from 2026-12-10 that saved two copies to Drive
    # each hour. Do not start another backup timer here.
    
    # [P2] Start Bounded Telegram Queue
    await tg_queue.start(process_telegram_message)
    
    # ⏱️ Start task execution loop
    asyncio.create_task(_task_execution_loop())
    
    # Keep-alive ping for Render free tier (reuse single client)
    keep_alive_url = os.getenv("RENDER_EXTERNAL_URL")
    if keep_alive_url:
        global _keep_alive_client
        _keep_alive_client = httpx.AsyncClient(timeout=5.0)
        async def _ping():
            while True:
                try:
                    await _keep_alive_client.get(keep_alive_url)
                except Exception:
                    pass
                await asyncio.sleep(60)
        asyncio.create_task(_ping())

    # "Back online" note to Mark's own chat after each boot (deploy/restart),
    # so a deploy is visible without opening /health. Plain text; never fatal.
    async def _announce_boot():
        try:
            from app.worker import send_telegram_report
            build = (os.getenv("RENDER_GIT_COMMIT") or os.getenv("BUILD_SHA") or "unknown")[:7]
            await send_telegram_report(
                f"Nova is back online (build {build}). On start it {_boot_restore_note}. "
                "Send /selftest to check every command.", parse_mode=None)
        except Exception as e:
            logger.warning(f"[BOOT] back-online note failed: {e}")
    if os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("RENDER_EXTERNAL_URL"):
        asyncio.create_task(_announce_boot())
    
    # Restore persisted agent queue and logs into memory (best-effort)
    try:
        q = await DatabaseManager.get_state('agent_queue', [])
        logs = await DatabaseManager.get_state('agent_logs', [])
        if isinstance(q, list) and q:
            AGENT_QUEUE.clear()
            AGENT_QUEUE.extend(q[:200])
        if isinstance(logs, list) and logs:
            LOG_BUFFER.clear()
            LOG_BUFFER.extend(logs[-200:])
    except Exception:
        pass

    logger.info("🚀 NOVA Gateway Online | Swarm Survivability Layer Active")
    yield
    # ── Graceful Shutdown ──
    # Flush a DB snapshot to Drive first: Render's disk is ephemeral, so
    # anything since the last hourly backup is lost unless we save now.
    # Render allows ~30s after SIGTERM; cap well under that.
    try:
        backup_res = await asyncio.wait_for(backup_database(), timeout=20)
        logger.info(f"💾 Shutdown backup: {backup_res.get('ok', False)}")
    except Exception as e:
        logger.warning(f"⚠️ Shutdown backup failed (non-fatal): {e}")
    _shutdown_event.set()
    _task_loop_event.set()  # Signal task loop to exit
    stop_worker_scheduler()  # Signal worker daemon thread to exit
    await tg_queue.stop()
    # Close keep-alive client if it exists
    try:
        if _keep_alive_client is not None:
            await _keep_alive_client.aclose()
    except Exception:
        pass
    # Close shared lead-gen httpx client
    try:
        from app.skills.lead_gen_v3 import _close_http_client
        await _close_http_client()
    except Exception:
        pass
    # Close the pool here, AFTER the shutdown backup: uvicorn re-raises the
    # captured SIGTERM once shutdown finishes, which skips atexit hooks.
    try:
        DatabaseManager._close_all_connections()
    except Exception:
        pass
    logger.info("🛑 NOVA Gateway Offline — graceful shutdown complete")

app = FastAPI(title="OROVA Indestructible Agency Bridge", lifespan=lifespan)

# HermesClaw autonomous-feature endpoints (/api/morning_brief, /api/learned_strategies,
# /api/improvement_loop, /api/proofread, /api/worker/trigger/lane/{n}, ...).
# This router was defined but never mounted — the dashboard's CEO Brain,
# Self-Improvement, Proofreader, and Worker Lanes screens 404'd without it.
from app.core.hermesclaw_endpoints import router as hermesclaw_router
app.include_router(hermesclaw_router)

# [S-06] Request body size limit — reject bodies > 1MB to prevent OOM on 512MB tier
MAX_BODY_BYTES = 1 * 1024 * 1024  # 1 MB

@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    """Reject oversized request bodies and enforce HTTPS in production."""
    # Body size check
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > MAX_BODY_BYTES:
        return JSONResponse(status_code=413, content={"status": "error", "detail": "Request body too large (max 1MB)"})
    # HTTPS enforcement in production
    if os.getenv("APP_ENV") == "production":
        forwarded_proto = request.headers.get("x-forwarded-proto", "")
        if forwarded_proto == "http":
            https_url = str(request.url).replace("http://", "https://", 1)
            return JSONResponse(status_code=301, headers={"Location": https_url})
    response = await call_next(request)
    # Add HSTS header in production
    if os.getenv("APP_ENV") == "production":
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
    return response

# [S-12] Per-route rate limiting middleware — stricter limits for write/agent endpoints
@app.middleware("http")
async def per_route_rate_limit(request: Request, call_next):
    """Apply per-route rate limits using PerRouteRateLimiter from hardening."""
    from app.core.hardening import api_rate_limiter
    
    # Skip rate limiting for health checks
    if request.url.path in ("/health", "/api/health"):
        return await call_next(request)
    
    # Identify the caller. Cloudflare, in front of Render, sets
    # CF-Connecting-IP itself. A caller can write the first X-Forwarded-For
    # entry, and with it get a fresh allowance on every request.
    client_ip = request.headers.get("cf-connecting-ip", "").strip()
    if not client_ip:
        client_ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    if not client_ip:
        client_ip = request.client.host if request.client else "unknown"
    client_id = f"api_{client_ip}"
    
    if not api_rate_limiter.is_allowed(client_id, request.url.path):
        retry_after = api_rate_limiter.get_retry_after(client_id, request.url.path)
        logger.warning(f"[RateLimit] {client_id} exceeded limit on {request.url.path} — retry after {retry_after:.1f}s")
        return JSONResponse(
            status_code=429,
            content={
                "status": "error",
                "detail": "Rate limit exceeded. Please try again later.",
                "retry_after": round(retry_after, 1),
            },
            headers={"Retry-After": str(int(retry_after) + 1)},
        )
    
    return await call_next(request)

# [P5] CORS — allow dashboard origin (filter out empty strings to prevent wildcard-with-credentials)
_cors_origins = [
    "http://localhost:13210",
    "http://127.0.0.1:13210",
    "http://localhost:9119",
    os.getenv("RENDER_EXTERNAL_URL", ""),
]
_cors_origins = [o for o in _cors_origins if o]  # Remove empty strings

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization", "X-Dashboard-Secret", "X-API-Key", "X-Telegram-Bot-Api-Secret-Token"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"status": "error", "detail": exc.detail},
            headers=getattr(exc, 'headers', None),
        )
    error_msg = f"GLOBAL ERROR: {str(exc)}"
    logger.error(error_msg)
    if '_append_log' in globals():
        _append_log(f"❌ {error_msg}")
    # Return a generic message to the client — the exception detail is logged
    # server-side above, so surfacing str(exc) to the caller only leaks
    # internals (CodeQL py/stack-trace-exposure).
    return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})

# --- [P6] Admin Command Center ---

async def cmd_backup(update, context):
    """/backup — Manual vault upload."""
    await update.message.reply_text("🔐 *Vault:* Initiating backup...")
    # Forced: Mark taps /backup right before approving a merge, so it must
    # always produce a brand-new snapshot, even if nothing changed.
    res = await backup_database(force=True)
    if res.get("ok") and res.get("degraded"):
        msg = (f"⚠️ *Saved as degraded*: `{res['filename']}`. This boot did not restore "
               "the Drive backup, so the good snapshot is protected. Do not merge yet.")
    else:
        msg = f"✅ *Backup Complete*: `{res['filename']}`" if res["ok"] else f"❌ *Failed*: `{res['error']}`"
    await update.message.reply_text(msg, parse_mode="Markdown")

async def cmd_restore(update, context):
    """/restore — Pull latest from Drive."""
    await update.message.reply_text("⚠️ *Vault Restore:* Pulling latest snapshot...")
    res = await restore_latest()
    msg = f"✅ *Restored*: `{res['filename']}`. Restarting engine..." if res["ok"] else f"❌ *Failed*: `{res['error']}`"
    await update.message.reply_text(msg, parse_mode="Markdown")

async def cmd_stats(update, context):
    """/stats — Report Economics."""
    usage = await DatabaseManager.get_usage_stats()
    totals = usage["totals"]
    msg = (
        f"📊 *OROVA Economic Report*\n"
        f"Total Cost: `${totals['cost']:.4f}`\n"
        f"Total Tokens: `{totals['t_in'] + totals['t_out']:,}`\n"
        f"Total Requests: `{totals['reqs']:,}`\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")

@app.get("/health")
async def health_check():
    """Enhanced health probe for Render's uptime checks — verifies DB + memory.

    `build` carries the serving git SHA (ADR-0010 step 1): Render injects
    RENDER_GIT_COMMIT into the runtime env, so a deploy is only "verified"
    when this matches the merged commit. HTTP 200 alone proved nothing on
    2026-07-21 — the old image served 200 for hours while the new deploy
    silently failed."""
    checks = {
        "status": "Operational",
        "timestamp": datetime.utcnow().isoformat(),
        "build": (os.getenv("RENDER_GIT_COMMIT") or os.getenv("BUILD_SHA") or "unknown")[:12],
    }
    # Check DB connectivity
    try:
        if DatabaseManager.is_ready():
            row = await DatabaseManager.fetchone("SELECT 1 as ok")
            checks["db"] = "ok" if row else "degraded"
        else:
            checks["db"] = "not_ready"
            checks["status"] = "Degraded"
    except Exception as e:
        logger.warning("health db check failed: %s", e)
        checks["db"] = "error"
        checks["status"] = "Degraded"
    # Backup freshness (public: timestamps and booleans only). Lets a
    # pre-merge check confirm a fresh Drive backup without the dashboard key
    # (scripts/predeploy_check.py). A degraded boot is reported, not hidden.
    try:
        from app.skills.vault_skill import backup_status
        checks["backup"] = backup_status()
        if checks["backup"].get("degraded") and checks["status"] == "Operational":
            checks["status"] = "Degraded"
    except Exception:
        checks["backup"] = "unknown"
    # Check memory
    try:
        from app.core.hardening import memory_monitor
        mem = await memory_monitor.check_memory()
        if mem.get("critical"):
            checks["memory"] = "critical"
            checks["status"] = "Critical"
        else:
            checks["memory"] = "ok"
    except Exception:
        checks["memory"] = "unknown"
    return checks

async def _is_valid_session_token(token: str) -> bool:
    """Validate a token issued by /api/keys/new against the stored map.

    This was the missing half of the session-token feature: tokens were
    issued and stored but never checked anywhere, so any browser holding
    one got 403 on every call.
    """
    if not token:
        return False
    try:
        tokens = await DatabaseManager.get_state('dashboard_tokens') or {}
        entry = tokens.get(token)
        return bool(entry and entry.get('expires_at', '') > datetime.utcnow().isoformat())
    except Exception as e:
        logger.warning(f"Session token validation failed: {e}")
        return False


async def require_dashboard_api_key(request: Request):
    """Validate dashboard auth. Accepts X-Dashboard-Secret, X-API-Key,
    ?dashboard_key=..., or a valid X-Session-Token from /api/keys/new.
    Raises 403 if missing or invalid — endpoints receive True if passed.
    Uses constant-time comparison to prevent timing attacks.
    """
    import secrets as _secrets
    expected = os.getenv("DASHBOARD_API_KEY")
    if not expected:
        logger.critical("DASHBOARD_API_KEY not set — dashboard endpoints unavailable")
        raise HTTPException(status_code=503, detail="Service temporarily unavailable")
    # Check multiple header names + query param
    provided = (
        request.headers.get("X-Dashboard-Secret")
        or request.headers.get("X-API-Key")
        or request.query_params.get("dashboard_key")
    )
    if provided and _secrets.compare_digest(provided, expected):
        return True
    if await _is_valid_session_token(request.headers.get("X-Session-Token", "")):
        return True
    if not provided:
        raise HTTPException(status_code=403, detail="Unauthorized: missing API key header")
    raise HTTPException(status_code=403, detail="Unauthorized: invalid API key")

# Client Engine (ADR-0029): a client's inbound Meta leads -> rating, reply
# draft, booking and report. Mounted here because it needs the dashboard auth
# dependency above. Sends nothing to leads.
from app.client_engine.routes import build_router as _client_engine_router
app.include_router(_client_engine_router(require_dashboard_api_key))

@app.post('/api/keys/new')
async def issue_dashboard_token(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Issue a short-lived dashboard session token. Requires existing dashboard API key in header.
    Returns {token: 'hex', expires_at: iso}
    """
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    # TTL in seconds (default 3600 = 1 hour)
    ttl = int(payload.get('ttl') or 3600)
    issued_by = request.client.host if request.client else 'unknown'
    token = secrets.token_hex(16)
    expires_at = (datetime.utcnow() + timedelta(seconds=ttl)).isoformat()

    # store token map in state
    try:
        tokens = await DatabaseManager.get_state('dashboard_tokens') or {}
    except Exception:
        tokens = {}
    tokens[token] = { 'created_at': datetime.utcnow().isoformat(), 'expires_at': expires_at, 'issued_by': issued_by }
    _schedule_background(DatabaseManager.set_state('dashboard_tokens', tokens))

    # [S-07] Prune expired tokens on every issuance
    now_iso = datetime.utcnow().isoformat()
    expired_keys = [k for k, v in tokens.items() if v.get('expires_at', '') < now_iso]
    for k in expired_keys:
        del tokens[k]
    if expired_keys:
        _schedule_background(DatabaseManager.set_state('dashboard_tokens', tokens))

    return { 'status': 'ok', 'token': token, 'expires_at': expires_at }


@app.get("/api/health")
async def api_health_check(authorized: bool = Depends(require_dashboard_api_key)):
    """Health probe for Mission Control dashboard — flattens structure for the frontend."""
    from app.core.ai_client import _BREAKER
    from app.core.hardening import memory_monitor, health_checks, tracer

    breaker_status = {k: {"state": "open" if v["open_until"] > time.time() else "closed", "failures": v["failures"]} for k, v in _BREAKER.items()}
    try: q_depth = tg_queue._q.qsize()
    except Exception: q_depth = -1

    memory_status = await memory_monitor.check_memory()
    hardening_health = await health_checks.run_all()
    any_open = any(v["state"] == "open" for v in breaker_status.values())
    memory_critical = memory_status.get("critical", False)

    # Flatten for Mission Control frontend
    total_errors = sum(b["failures"] for b in breaker_status.values())
    return {
        "status": "Critical" if memory_critical else ("Degraded" if any_open else "Operational"),
        "uptime": "Running",
        "errors": total_errors,
        "agents_online": sum(1 for v in breaker_status.values() if v["state"] == "closed"),
        "pending_emails": 0,
        "scheduler": {
            "fast_lane": "Active",
            "slow_lane": "Active",
            "email_drafter": "Active",
            "reply_monitor": "Active"
        },
        "queue_depth": q_depth,
        "memory": memory_status,
        # `hardening_health` was computed above and then dropped on the floor.
        # It already carries the env-capability report: `check_env_contract` is
        # registered into `health_checks` at startup, so `run_all()` returns it
        # under "env_contract" — including `disabled_capabilities`.
        #
        # So the system COULD diagnose itself and then withheld the diagnosis:
        # "meeting booking link: unset" is the single config gap standing
        # between a prospect saying yes and a calendar event existing, and
        # nothing surfaced it at runtime. A health endpoint that runs the check
        # and drops the result is worse than one that never checked, because it
        # reads as healthy.
        #
        # Returning `hardening_health` alone is sufficient — calling
        # `check_env_contract()` a second time here would just run the same
        # scan twice per request for a duplicate copy of the same dict.
        "hardening": hardening_health,
    }

@app.get("/api/hardening/metrics")
async def get_hardening_metrics(authorized: bool = Depends(require_dashboard_api_key)):
    """Get hardening metrics: memory, rate limits, request traces."""
    from app.core.hardening import memory_monitor, tracer
    
    memory_stats = await memory_monitor.get_memory_stats()
    return {
        "status": "ok",
        "memory": memory_stats,
        "rate_limiter_state": dict(tracer.traces),
        "timestamp": datetime.utcnow().isoformat(),
    }

@app.get("/api/trace/{request_id}")
async def get_request_trace(request_id: str, authorized: bool = Depends(require_dashboard_api_key)):
    """Get trace for a specific request ID."""
    from app.core.hardening import tracer
    
    trace = tracer.get_trace(request_id)
    return {"status": "ok", "request_id": request_id, "trace": trace}


@app.get('/api/agents/queue')
async def api_agent_queue(limit: int = 50, authorized: bool = Depends(require_dashboard_api_key)):
    """Return recent agent queue entries (in-memory)."""
    return {"status": "ok", "queue": AGENT_QUEUE[:limit]}


@app.get('/api/agents/logs')
async def api_agent_logs(limit: int = 200, authorized: bool = Depends(require_dashboard_api_key)):
    """Return recent in-memory logs for Mission Control UI."""
    return {"status": "ok", "logs": LOG_BUFFER[-limit:]}


@app.post('/api/agents/cancel')
async def api_agent_cancel(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Cancel a queued agent task. Payload {task_id: 'agent-...'}"""
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    task_id = payload.get('task_id') or request.query_params.get('task_id')
    if not task_id:
        raise HTTPException(status_code=400, detail='task_id required')
    for r in AGENT_QUEUE:
        if r.get('task_id') == task_id:
            if r.get('status') == 'queued':
                r['status'] = 'cancelled'
                r['cancelled_at'] = datetime.utcnow().isoformat()
                _schedule_background(DatabaseManager.set_state('agent_queue', AGENT_QUEUE[:200]))
                _append_log(f"✋ Cancelled agent task {task_id}")
                return {'status': 'ok', 'task_id': task_id, 'cancelled': True}
            return {'status': 'failed', 'reason': 'cannot cancel running or completed task', 'task': r}
    raise HTTPException(status_code=404, detail='task not found')


@app.post('/api/agents/retry')
async def api_agent_retry(request: Request, background: BackgroundTasks, authorized: bool = Depends(require_dashboard_api_key)):
    """Retry a previous task by task_id. Creates a new queued task and returns new task_id."""
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    task_id = payload.get('task_id') or request.query_params.get('task_id')
    if not task_id:
        raise HTTPException(status_code=400, detail='task_id required')
    # find original
    original = next((r for r in AGENT_QUEUE if r.get('task_id') == task_id), None)
    if not original:
        raise HTTPException(status_code=404, detail='original task not found')
    new_task_id = f"agent-{int(time.time()*1000)}"
    record = {"task_id": new_task_id, "agent": original.get('agent'), "goal": original.get('goal'), "client_id": original.get('client_id', 0), "status": "queued", "ts": datetime.utcnow().isoformat()}
    AGENT_QUEUE.insert(0, record)
    if len(AGENT_QUEUE) > 200:
        AGENT_QUEUE.pop()
    _schedule_background(DatabaseManager.set_state('agent_queue', AGENT_QUEUE[:200]))

    async def _run_retry(agent_name, goal_text, cid, tid):
        for r in AGENT_QUEUE:
            if r.get('task_id') == tid:
                r['status'] = 'running'
                r['started_at'] = datetime.utcnow().isoformat()
                break
        _append_log(f"↻ Retrying agent {agent_name} ({tid}): {goal_text}")
        try:
            res = await nova_reply(goal_text, chat_id=cid)
            _append_log(f"✅ Retry completed {agent_name} ({tid})")
            for r in AGENT_QUEUE:
                if r.get('task_id') == tid:
                    r['status'] = 'completed'
                    r['result'] = str(res)[:1000]
                    r['completed_at'] = datetime.utcnow().isoformat()
                    break
        except Exception as e:
            _append_log(f"❌ Retry failed {agent_name} ({tid}): {e}")
            for r in AGENT_QUEUE:
                if r.get('task_id') == tid:
                    r['status'] = 'failed'
                    r['error'] = str(e)
                    r['completed_at'] = datetime.utcnow().isoformat()
                    break
        _schedule_background(DatabaseManager.set_state('agent_queue', AGENT_QUEUE[:200]))

    background.add_task(_run_retry, record['agent'], record['goal'], record['client_id'], new_task_id)
    return {'status': 'queued', 'new_task_id': new_task_id}



@app.get("/api/leads")
async def get_leads(limit: int = 100, include_invalid: bool = False,
                    authorized: bool = Depends(require_dashboard_api_key)):
    """Mission Control leads. Rows quarantined by the hygiene sweep
    (status='Invalid': fixture data, phone-as-name, no business) are excluded
    unless include_invalid=1 — validated records only, per Phase 0."""
    query = """
        SELECT
            id, business,
            COALESCE(owner, '') as owner,
            url, 
            COALESCE(website, '') as website,
            COALESCE(email, '') as email, 
            COALESCE(phone, '') as phone, 
            vertical, status, 
            COALESCE(notes, '') as notes, 
            COALESCE(icebreaker, 'Pending...') as icebreaker,
            COALESCE(score, 0) as score,
            COALESCE(email_status, '') as email_status,
            COALESCE(owner_title, '') as owner_title,
            COALESCE(linkedin_url, '') as linkedin_url,
            COALESCE(owner_source, '') as owner_source,
            COALESCE(email_source, '') as email_source,
            COALESCE(phone_source, '') as phone_source,
            COALESCE(phone_verified, 0) as phone_verified,
            COALESCE(owner_confidence, 0) as owner_confidence,
            COALESCE(evidence_json, '') as evidence_json,
            COALESCE(ad_signals, '') as ad_signals,
            COALESCE(state, '') as state,
            -- Named principals on the licence. Without this the dashboard and
            -- /api/leads cannot show sole-owner status, which is the field
            -- that decides which pain the call script opens on.
            COALESCE(principal_count, 0) as principal_count,
            -- General liability cover — the AFFORDABILITY half of the ICP and
            -- the largest single scoring component. Omitting it here meant a
            -- $2M contractor and a $1M one were indistinguishable in the
            -- dashboard, and the only way to tell them apart was to reverse
            -- the arithmetic out of the score. 0 = never looked up.
            COALESCE(insurance_amt, 0) as insurance_amt,
            client_id, created_at
        FROM leads
        {where}
        ORDER BY id DESC LIMIT ?
    """.format(where="" if include_invalid else "WHERE COALESCE(status,'') != 'Invalid'")
    leads = await DatabaseManager.query(query, (limit,), fetchall=True)
    rows = [dict(r) for r in leads]
    # Per-field contact confidence, computed from stored verification signals
    # (email_status, E.164 validity, LinkedIn corroboration) — never stored,
    # so it can't go stale or be fabricated by an ingest payload. The evidence
    # ledger (why we believe the decision maker) is parsed for the UI.
    import json as _json
    from app.skills.lead_validator import contact_confidence, outreach_ready, score_lead_icp
    from app.skills.light_enrich import ad_signal_tier
    for r in rows:
        r["confidence"] = contact_confidence(r)
        # Owner bar (2026-07-22): decision-maker name + direct email + phone.
        r["outreach_ready"] = outreach_ready(r)
        try:
            r["evidence"] = _json.loads(r.get("evidence_json") or "[]")
        except Exception:
            r["evidence"] = []
        r.pop("evidence_json", None)
        # Paid-marketing signals read off the prospect's own homepage. None
        # (vs. all-false) means the page was never read — the UI must be able
        # to tell "no ads" from "not checked", so an unset column stays None.
        raw_signals = r.pop("ad_signals", "") or ""
        try:
            r["ad_signals"] = _json.loads(raw_signals) if raw_signals else None
        except Exception:
            r["ad_signals"] = None
        # Computed view, never stored: hot = advertises AND buys leads (the
        # ADR-0012 ICP), warm = one, cold = neither, null = never checked.
        r["ad_tier"] = ad_signal_tier(r["ad_signals"])
        # "Why worth contacting" — the ICP scorer's own verdict, surfaced.
        try:
            r["icp_reason"] = score_lead_icp(r).get("recommendation", "")
        except Exception:
            r["icp_reason"] = ""
    return {"status": "ok", "leads": rows}

@app.get("/api/metrics")
async def get_metrics(client_id: int = 0, authorized: bool = Depends(require_dashboard_api_key)):
    metrics = await DatabaseManager.aget_metrics(client_id)
    flat = {k: metrics.get(k, 0) for k in ["leads_found", "emails_sent", "replies_received", "meetings_booked", "calls_made", "proposals_sent"]}
    return {"status": "ok", "metrics": metrics, **flat}


@app.post("/api/agents/run")
async def run_agent(request: Request, background: BackgroundTasks, authorized: bool = Depends(require_dashboard_api_key)):
    """Queue an agent run. Payload: {"agent": "nova", "goal": "Find 10 leads"}. Returns queued task id."""
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    agent = payload.get("agent") or request.query_params.get("agent") or "nova"
    goal = payload.get("goal") or f"Run routine for {agent}"
    try:
        client_id = int(request.query_params.get("client_id") or payload.get("client_id") or 0)
    except Exception:
        client_id = 0

    task_id = f"agent-{int(time.time()*1000)}"
    # enqueue a lightweight task record
    record = {"task_id": task_id, "agent": agent, "goal": goal, "client_id": client_id, "status": "queued", "ts": datetime.utcnow().isoformat()}
    AGENT_QUEUE.insert(0, record)
    # keep queue bounded
    if len(AGENT_QUEUE) > 200:
        AGENT_QUEUE.pop()
    _schedule_background(DatabaseManager.set_state('agent_queue', AGENT_QUEUE[:200]))

    async def _run_bg(agent_name: str, goal_text: str, cid: int, tid: str):
        # mark running
        for r in AGENT_QUEUE:
            if r.get("task_id") == tid:
                r["status"] = "running"
                r["started_at"] = datetime.utcnow().isoformat()
                break
        _append_log(f"▶ Queued agent run {agent_name} ({tid}): {goal_text}")
        try:
            res = await nova_reply(goal_text, chat_id=cid)
            _append_log(f"✅ Agent {agent_name} completed ({tid}): {str(res)[:240]}")
            for r in AGENT_QUEUE:
                if r.get("task_id") == tid:
                    r["status"] = "completed"
                    r["result"] = str(res)[:1000]
                    r["completed_at"] = datetime.utcnow().isoformat()
                    break
            _schedule_background(DatabaseManager.set_state('agent_queue', AGENT_QUEUE[:200]))
        except Exception as e:
            _append_log(f"❌ Agent {agent_name} failed ({tid}): {e}")
            for r in AGENT_QUEUE:
                if r.get("task_id") == tid:
                    r["status"] = "failed"
                    r["error"] = str(e)
                    r["completed_at"] = datetime.utcnow().isoformat()
                    break
            _schedule_background(DatabaseManager.set_state('agent_queue', AGENT_QUEUE[:200]))

    background.add_task(_run_bg, agent, goal, client_id, task_id)
    return {"status": "queued", "task_id": task_id, "agent": agent, "goal": goal}

@app.get("/api/agents")
async def get_agent_status(authorized: bool = Depends(require_dashboard_api_key)):
    agents = {
        "Nova":     {"name": "Nova", "role": "CEO", "status": "online"},
        "Hawk":     {"name": "Hawk", "role": "Lead Hunter", "status": "online"},
        "Closer":   {"name": "Closer", "role": "Sales Director", "status": "online"},
        "Quill":    {"name": "Quill", "role": "Content Strategist", "status": "online"},
        "Sentinel": {"name": "Sentinel", "role": "Operations", "status": "online"},
        "Oracle":   {"name": "Oracle", "role": "Data Intel", "status": "online"}
    }
    return {"status": "ok", "agents": agents}

@app.get("/api/logs")
async def get_logs(authorized: bool = Depends(require_dashboard_api_key)):
    return {"status": "ok", "logs": LOG_BUFFER}

@app.get("/api/performance")
async def get_performance(client_id: int = 0, authorized: bool = Depends(require_dashboard_api_key)):
    stats = await DatabaseManager.get_performance_stats(client_id)
    return {"status": "ok", "performance": stats}

@app.post("/api/leads/{lead_id}/research")
async def action_research_lead(lead_id: int,
                               authorized: bool = Depends(require_dashboard_api_key)):
    """Run the dossier for one lead and SAVE the icebreaker.

    `nova.py brief --research` used to run build_dossier locally, print the
    result and throw it away: every run re-scraped the same site, re-spent the
    LLM call, and `icebreaker` stayed 0/10 in the database forever — the very
    metric that exposed the bot-wall false positive in #190.

    Running it here instead fixes all of that at once: the result persists, it
    executes where the provider keys actually are, and the caller needs no
    Python dependencies.
    """
    row = await DatabaseManager.query(
        "SELECT id, business, website, icebreaker FROM leads WHERE id = ?",
        (lead_id,), fetchone=True)
    if not row:
        raise HTTPException(status_code=404, detail=f"No lead {lead_id}")
    lead = dict(row)
    if not (lead.get("website") or "").startswith("http"):
        return {"status": "ok", "skipped": True,
                "message": "no website on file — nothing to research"}
    from app.skills.dossier import build_dossier
    res = await build_dossier(lead) or {}
    ice = (res.get("icebreaker") or "").strip()
    if ice:
        await DatabaseManager.query(
            "UPDATE leads SET icebreaker = ? WHERE id = ?", (ice, lead_id))
        # A field that is not in the sheet cannot survive the next deploy.
        try:
            from app.core.durability import persist_leads_durably
            await persist_leads_durably(recent_count=1, source="research")
        except Exception as e:
            logger.warning(f"[RESEARCH] saved but not synced to Sheets: {e}")
    return {"status": "ok", "lead_id": lead_id, "icebreaker": ice,
            "observations": res.get("observations") or [],
            "premium_signals": res.get("premium_signals") or [],
            "saved": bool(ice)}


@app.post("/api/leads/{lead_id}/approve")
async def approve_lead(lead_id: int, authorized: bool = Depends(require_dashboard_api_key)):
    # 1. Get the lead data
    lead = await DatabaseManager.query("SELECT * FROM leads WHERE id = ?", (lead_id,), fetchone=True)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    lead_dict = dict(lead)
    
    # 2. Run Opportunity Scanner (Moved from worker to here for efficiency)
    from app.skills.opportunity_scanner import scan_opportunity
    if lead_dict.get("url"):
        logger.info(f"[APPROVE] Deep-scanning approved lead: {lead_dict['business']}")
        opp = await scan_opportunity(lead_dict["url"], lead_dict["business"])
        
        notes = f"{lead_dict.get('notes') or ''} | GAPS: {', '.join(opp.get('gaps', []))}"
        score = opp.get("score", 0)
        icebreaker = opp.get("hook", "")
        
        await DatabaseManager.query(
            "UPDATE leads SET status = 'Approved', notes = ?, score = ?, icebreaker = ? WHERE id = ?",
            (notes, score, icebreaker, lead_id)
        )
    else:
        await DatabaseManager.query("UPDATE leads SET status = 'Approved' WHERE id = ?", (lead_id,))
    
    # 3. Sync to Google Sheets
    await update_lead_status_sheets(lead_id, "Approved")
    return {"status": "ok", "message": f"Lead {lead_id} approved and deep-scanned"}




@app.get("/api/observability/metrics")
async def get_metrics_prometheus(authorized: bool = Depends(require_dashboard_api_key)):
    """Get Prometheus-format metrics."""
    from app.core.monitoring import metrics_collector
    return {"prometheus": metrics_collector.export_prometheus()}

@app.get("/api/observability/errors")
async def get_errors(authorized: bool = Depends(require_dashboard_api_key)):
    """Get error tracking summary."""
    from app.core.monitoring import error_tracker
    return {"status": "ok", "errors": error_tracker.get_error_summary()}

@app.get("/api/observability/performance")
async def get_observability_performance(authorized: bool = Depends(require_dashboard_api_key)):
    """Get performance profiling stats."""
    from app.core.monitoring import profiler
    return {"status": "ok", "performance": profiler.get_all_stats()}

@app.get("/api/errors/recent")
async def get_recent_errors(authorized: bool = Depends(require_dashboard_api_key)):
    """Get recent error tracking data for the dashboard."""
    from app.core.monitoring import error_tracker
    summary = error_tracker.get_error_summary()
    return {"status": "ok", "errors": summary}

@app.get("/api/observability/dashboard")
async def get_observability_dashboard(authorized: bool = Depends(require_dashboard_api_key)):
    """Get complete observability dashboard data."""
    from app.core.monitoring import observability
    dashboard_data = await observability.get_dashboard_data()
    return {"status": "ok", **dashboard_data}

async def process_telegram_message(data: dict):
    """Worker for the Backpressure Queue."""
    try:
        msg_obj = data.get("message", {})
        if not msg_obj:
            logger.warning("[Telegram] Received update with no message object")
            return
        
        # Extract chat_id and text
        chat_id = msg_obj.get("chat", {}).get("id")
        text = msg_obj.get("text") or msg_obj.get("caption", "")
        msg_type = msg_obj.get("text") and "text" or (msg_obj.get("caption") and "caption" or "unknown")
        
        if not chat_id:
            logger.warning("[Telegram] Missing chat_id in message")
            return

        from app.core.hardening import operator_chat_allowed
        if not operator_chat_allowed(chat_id):
            logger.warning("[Telegram] Ignored message outside configured operator chats")
            return
        
        if not text:
            # Send informative reply for media/unsupported types
            logger.info(f"[Telegram] Unsupported message type ({msg_type}), no text/caption — sending acknowledgement")
            try:
                await tg_queue.add_message(chat_id, "🤖 I received your message but I only process text right now. Please send a text message!")
            except Exception:
                pass
            return
        
        # Resolve Topic/Agent
        topic_id = str(msg_obj.get("message_thread_id", "1"))
        agent_role = TOPIC_AGENT_MAP.get(topic_id, "nova")
        
        logger.info(f"[Telegram] Processing: chat_id={chat_id}, text={text[:50]}..., agent={agent_role}")

        # Intercept firewall approval replies ('approve APPROVAL-0001' etc.)
        # before routing to the brain — these must be deterministic.
        try:
            from app.skills.approval_workflow import handle_approval_response
            approval_reply = await handle_approval_response(text)
            if approval_reply:
                await tg_queue.add_message(chat_id, f"🛡️ {approval_reply}")
                return
        except Exception as e:
            logger.warning(f"[Telegram] Approval intercept failed (continuing to brain): {e}")

        # Client lead status ('/lead replied|booked|delete ...'); records only.
        try:
            from app.client_engine.commands import handle_lead_command
            lead_reply = await handle_lead_command(text)
            if lead_reply:
                await tg_queue.add_message(chat_id, f"📇 {lead_reply}")
                return
        except Exception as e:
            logger.error(f"[Telegram] Lead command failed: {type(e).__name__}")
            if text.startswith("/lead"):
                await tg_queue.add_message(chat_id, "That /lead command failed. Nothing is confirmed.")
                return

        # Intercept meeting-outcome capture ('/outcome 12 held ...') the same
        # way — the learning loop's ground truth must never depend on the brain.
        try:
            from app.core.event_log import handle_outcome_command
            outcome_reply = await handle_outcome_command(text)
            if outcome_reply:
                await tg_queue.add_message(chat_id, f"📊 {outcome_reply}")
                return
        except Exception as e:
            logger.warning(f"[Telegram] Outcome intercept failed (continuing to brain): {e}")

        # Hand-sent DM log ('/dm @handle', '/reply @handle', '/dms'), same
        # deterministic intercept as /outcome; it only records, never sends.
        try:
            from app.core.event_log import handle_dm_command
            dm_reply = await handle_dm_command(text)
            if dm_reply:
                await tg_queue.add_message(chat_id, f"✉️ {dm_reply}")
                return
        except Exception as e:
            logger.warning(f"[Telegram] DM-log intercept failed (continuing to brain): {e}")

        # Reply sorting ('/sort @handle their reply'): tags the reply, drafts
        # Mark's answer on free models and logs it. Sends nothing.
        try:
            from app.core.reply_sort import handle_sort_command
            sort_reply = await handle_sort_command(text)
            if sort_reply:
                await tg_queue.add_message(chat_id, sort_reply)
                return
        except Exception as e:
            logger.warning(f"[Telegram] Reply-sort intercept failed (continuing to brain): {e}")

        # New-shop lead status ('/sent 12', '/replied 12'); records only.
        try:
            from app.skills.new_shop_finder import handle_status_command
            status_reply = await handle_status_command(text)
            if status_reply:
                await tg_queue.add_message(chat_id, f"✉️ {status_reply}")
                return
        except Exception as e:
            logger.warning(f"[Telegram] New-shop status intercept failed (continuing to brain): {e}")

        # Fixed DM / comment-reply drafts ('/opener', '/followup', '/comment').
        # No AI; it drafts text for Mark to send by hand and sends nothing.
        try:
            from app.core.dm_templates import handle_template_command
            draft = await handle_template_command(text)
            if draft:
                await tg_queue.add_message(chat_id, draft)
                return
        except Exception as e:
            logger.warning(f"[Telegram] DM-template intercept failed (continuing to brain): {e}")

        # Route to Brain
        result = await router.handle_message(text, chat_id=chat_id, history=None)
        
        # Send response back to Telegram
        if result:
            sent = await router._send_telegram(chat_id, str(result)[:4096])
            if not sent:
                logger.warning(f"[Telegram] Failed to send response to chat_id={chat_id}")
        else:
            # Handler returned falsy — send an acknowledgement instead of silent drop
            logger.warning(f"[Telegram] Empty result from handler for chat_id={chat_id}, sending fallback")
            await tg_queue.add_message(chat_id, "I got your message but came up empty on a reply. Mind sending it again?")
    except Exception as e:
        logger.error(f"[Swarm] Worker failed: {e}", exc_info=True)

def _flag(value) -> bool:
    """A yes/no field from a call summary. A relay can turn False into "false",
    which plain bool() reads as yes."""
    if isinstance(value, str):
        return value.strip().lower() in ("true", "yes", "1")
    return bool(value)


def retell_call_lane(call: dict) -> str:
    """Whose call was this? Decides where the result may be written.

      outbound    OROVA's own call to a prospect
      inbound     someone rang OROVA's line (demo or callback)
      client      about a client's lead: never OROVA's pipeline or calendar
      other_line  someone rang a line that isn't OROVA's (a client's number)
      test        a browser practice call, no phone involved
    """
    if (call.get("call_type") or "").strip().lower() == "web_call":
        return "test"
    metadata = call.get("metadata") or {}
    if metadata.get("client_lead_id") or str(metadata.get("client_id") or "0") != "0":
        return "client"
    if (call.get("direction") or "").strip().lower() != "inbound":
        return "outbound"
    ours = _digits10(os.getenv("RETELL_FROM_NUMBER", ""))
    rang = _digits10(call.get("to_number") or "")
    return "other_line" if (ours and rang and rang != ours) else "inbound"


def _digits10(phone: str) -> str:
    return "".join(ch for ch in phone if ch.isdigit())[-10:]


async def _retell_call_already_handled(call_id: str) -> bool:
    """Retell resends a webhook it thinks failed. Without this, one booked call
    could make two calendar events and count twice."""
    if not call_id:
        return False
    try:
        seen = await DatabaseManager.get_state("retell_calls_handled", []) or []
        if call_id in seen:
            return True
        await DatabaseManager.set_state("retell_calls_handled", (seen + [call_id])[-500:])
    except Exception as e:
        logger.warning(f"[Retell] Repeat check unavailable: {type(e).__name__}")
    return False


async def _handle_client_call(call: dict, lane: str, *, summary: str, booked: bool,
                              opted_out: bool, when: str) -> None:
    """A client's lead was on the line. Save an opt-out on their lead and tell
    Mark. Nothing is marked booked: no calendar has confirmed it yet."""
    lead_ref = str((call.get("metadata") or {}).get("client_lead_id") or "")
    if opted_out and lead_ref.isdigit():
        try:
            from app.client_engine import pipeline
            await pipeline.record_opt_out(pipeline.Deps(), int(lead_ref), "on an AI call")
        except Exception as e:
            logger.error(f"[Retell] FAILED to mark client lead opted out: {type(e).__name__}")
    who = f"client lead #{lead_ref}" if lead_ref else (
        "a caller on a line that isn't OROVA's" if lane == "other_line" else "a client's lead")
    lines = [f"AI call finished with {who}."]
    if opted_out:
        lines.append("They asked not to be contacted. Don't call or text them.")
    elif booked:
        lines.append(f"They asked for a visit: {when or 'no time given'}. Not booked yet. "
                     "Confirm the time with the client first.")
    if summary:
        lines.append(summary[:300])
    try:
        from app.worker import send_telegram_report
        await send_telegram_report("\n".join(lines), parse_mode=None)
    except Exception as e:
        logger.warning(f"[Retell] Client call alert failed: {type(e).__name__}")


@app.post("/api/retell/webhook")
async def retell_webhook(request: Request):
    """Post-call ingest from Retell (directly or relayed via Make).

    Records call outcomes into the self-improvement loop, updates the lead,
    and pings Telegram on hot leads / booked appointments.
    """
    raw_body = await request.body()

    # Signature check when called directly by Retell; Make relays instead
    # send X-API-Key (same dashboard secret used by other internal callers).
    api_key = os.getenv("RETELL_API_KEY", "")
    signature = request.headers.get("x-retell-signature", "")
    relay_key = request.headers.get("x-api-key", "")
    verified = False
    if relay_key and secrets.compare_digest(relay_key, os.getenv("DASHBOARD_API_KEY", "")):
        verified = True
    elif api_key and signature:
        try:
            from retell.lib.webhook_auth import verify as retell_verify
            verified = retell_verify(raw_body.decode("utf-8"), api_key, signature)
        except Exception as e:
            logger.warning(f"[Retell] Signature verification error: {e}")
    if not verified:
        return JSONResponse(status_code=401, content={"status": "unauthorized"})

    data = await request.json()
    event = data.get("event", "")
    call = data.get("call", data) or {}

    if event not in ("call_analyzed", "call_ended"):
        return {"status": "ignored", "event": event}
    # call_ended fires before analysis; only act on the analyzed payload
    if event == "call_ended":
        return {"status": "ok", "awaiting": "call_analyzed"}

    metadata = call.get("metadata") or {}
    lead_id = metadata.get("lead_id")
    client_id = int(metadata.get("client_id") or 0)
    analysis = call.get("call_analysis") or {}
    custom = analysis.get("custom_analysis_data") or {}
    temperature = (custom.get("lead temperature") or "").strip().lower()
    booked = _flag(custom.get("appointment booked"))
    opted_out = _flag(custom.get("opt out requested"))
    summary = analysis.get("call_summary") or ""

    lane = retell_call_lane(call)
    if lane == "test":
        return {"status": "ignored", "reason": "browser test call"}

    # ── Opt-out → DNC (TCPA) ─────────────────────────────────────────────
    # Both Retell agents are told to honour "take me off your list", but until
    # now nothing PERSISTED that: the post-call field was captured and then
    # dropped, so the suppression gate in outbound_dialer never learned about
    # it and the same person could be dialled again. That is the failure this
    # closes.
    #
    # Direction matters and getting it wrong is catastrophic: on an INBOUND leg
    # `to_number` is OUR line, so suppressing it would blacklist the agency's
    # own number and silently kill every future outbound call. Take the
    # prospect's side of the leg, and refuse to suppress our own number even if
    # the payload claims we should.
    direction = (call.get("direction") or "").strip().lower()
    prospect_number = (call.get("from_number") if direction == "inbound"
                       else call.get("to_number")) or ""
    if opted_out:
        our_numbers = {n for n in (os.getenv("RETELL_FROM_NUMBER", ""),) if n}
        if prospect_number and prospect_number not in our_numbers:
            try:
                from app.core.dnc import add_suppression
                await add_suppression(prospect_number, reason="opt-out on call")
                logger.info(f"[Retell] Opt-out honoured — number suppressed "
                            f"(direction={direction or 'unknown'})")
            except Exception as e:
                # Never swallow this silently: a lost opt-out is a compliance
                # problem, not a cosmetic one.
                logger.error(f"[Retell] FAILED to record opt-out suppression: {e}")
        else:
            logger.error("[Retell] Opt-out requested but no usable prospect "
                         f"number (direction={direction or 'unknown'}) — "
                         "MUST be actioned manually.")

    # Repeats stop here, after the opt-out above, which is safe to save twice.
    if await _retell_call_already_handled(str(call.get("call_id") or "")):
        return {"status": "ok", "duplicate": True}

    if lane in ("client", "other_line"):
        await _handle_client_call(call, lane, summary=summary, booked=booked,
                                  opted_out=opted_out,
                                  when=str(custom.get("appointment date and time") or ""))
        return {"status": "ok", "lane": lane}

    result = "meeting" if booked else (
        "replied" if temperature == "hot" else (
            "answered" if analysis.get("call_successful") else "no_answer"))

    try:
        from app.core.self_improvement import OutcomeTracker
        await OutcomeTracker.record_outcome(
            action="inbound_call" if lane == "inbound" else "call",
            strategy="inbound_call" if lane == "inbound" else "cold_call", result=result,
            recipient=prospect_number, lead_id=int(lead_id or 0),
            client_id=client_id,
            metadata={"temperature": temperature, "booked": booked, "objection": custom.get("specific objection", "")},
        )
    except Exception as e:
        logger.warning(f"[Retell] Outcome record failed: {e}")

    if lead_id:
        try:
            new_status = "Meeting Booked" if booked else ("Hot Lead" if temperature == "hot" else "Called")
            await DatabaseManager.query(
                "UPDATE leads SET status = ?, notes = COALESCE(notes, '') || ? WHERE id = ? AND client_id = ?",
                (new_status, f" | Call: {summary[:200]}", int(lead_id), client_id),
            )
        except Exception as e:
            logger.warning(f"[Retell] Lead update failed: {e}")

    # Booked appointment → put it on Mark's Google Calendar automatically so
    # a Nova-promised slot can never be silently missed or double-booked.
    calendar_note = ""
    if booked:
        when = custom.get("appointment date and time", "")
        try:
            from app.skills.calendar_skill import create_event
            prospect = custom.get("name") or prospect_number or "prospect"
            how = "when they called in" if lane == "inbound" else "on a cold call"
            loop = asyncio.get_running_loop()
            cal_res = await loop.run_in_executor(None, lambda: create_event(
                summary=f"OROVA demo — {prospect}",
                start_time=when,
                duration_minutes=15,
                description=f"Booked by Nova {how}.\nPhone: {custom.get('contact number') or prospect_number}\nCall summary: {summary[:400]}",
            ))
            calendar_note = "\n📅 Calendar event created" if cal_res.get("success") else f"\n⚠️ Calendar event failed ({cal_res.get('error', 'unparseable time')}) — book manually!"
        except Exception as e:
            logger.warning(f"[Retell] Calendar booking failed: {e}")
            calendar_note = "\n⚠️ Calendar event failed — book manually!"

    if booked or temperature == "hot":
        try:
            from app.worker import send_telegram_report
            from app.core import telegram_voice
            await send_telegram_report(
                telegram_voice.call_outcome(
                    name=custom.get('name', '') or '',
                    phone=custom.get('contact number') or prospect_number,
                    when=custom.get('appointment date and time', '') or '',
                    summary=summary or '',
                    booked=bool(booked)) + (calendar_note or '')
            )
        except Exception as e:
            logger.warning(f"[Retell] Telegram alert failed: {e}")

    return {"status": "ok", "result": result}


@app.post("/api/cal/webhook")
async def cal_webhook(request: Request):
    """Inbound booking events from Cal.com (BOOKING_CREATED/CANCELLED/RESCHEDULED).

    Completes the reply→qualify→booking funnel (WP4): when a HOT lead books via the
    link Nova sent, this creates the Google Calendar hold and alerts Mark.
    """
    raw_body = await request.body()

    # Cal.com signs the raw body with HMAC-SHA256 (X-Cal-Signature-256) when a
    # webhook secret is configured. Without the secret anyone could post a fake
    # booking to Mark's calendar, so unsigned requests are refused.
    secret = os.getenv("CAL_WEBHOOK_SECRET", "")
    if secret:
        import hmac
        import hashlib
        sig = request.headers.get("x-cal-signature-256", "")
        expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
        if not (sig and secrets.compare_digest(sig, expected)):
            logger.warning("[Cal.com] Rejected webhook with invalid signature")
            return JSONResponse(status_code=401, content={"status": "unauthorized"})
    else:
        logger.error("[Cal.com] Booking refused: set CAL_WEBHOOK_SECRET to the secret "
                     "on the Cal.com webhook")
        return JSONResponse(status_code=503, content={"status": "not_configured"})

    try:
        payload = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "bad_request"})

    from app.skills.cal_booking import handle_cal_booking_webhook
    result = await handle_cal_booking_webhook(payload)
    return {"status": "ok", "result": result}


@app.get("/get/{keyword}")
async def lead_magnet_pdf(keyword: str):
    """Public lead-magnet PDFs (already public in the repo) behind a short link
    for Reel-comment DMs. Allow-listed names only; no user path reaches disk."""
    from pathlib import Path
    from fastapi.responses import FileResponse
    from app.core.dm_templates import LEAD_MAGNET_FILES
    fname = LEAD_MAGNET_FILES.get((keyword or "").lower())
    path = Path(__file__).resolve().parents[1] / "social" / "lead_magnet" / fname if fname else None
    if not path or not path.is_file():
        return JSONResponse(status_code=404, content={"status": "not_found"})
    return FileResponse(path, media_type="application/pdf", filename=fname,
                        content_disposition_type="inline")


@app.post("/telegram")
async def telegram_webhook(request: Request):
    """Ingest point for Telegram via Queue."""
    from app.core.hardening import telegram_webhook_secret, operator_chat_allowed
    tg_webhook_secret = telegram_webhook_secret()
    header_token = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not tg_webhook_secret or not secrets.compare_digest(header_token, tg_webhook_secret):
        return JSONResponse(status_code=403, content={"status": "unauthorized"})
    try:
        data = await request.json()
    except (ValueError, UnicodeDecodeError):
        return JSONResponse(status_code=400, content={"status": "invalid_update"})
    if not isinstance(data, dict):
        return JSONResponse(status_code=400, content={"status": "invalid_update"})
    msg = data.get("message") or {}
    if not isinstance(msg, dict) or not isinstance(msg.get("chat"), dict):
        return {"status": "ignored"}
    if not operator_chat_allowed(msg.get("chat", {}).get("id")):
        return {"status": "ignored"}
    logger.info(f"[Telegram] Webhook received update: {list(data.keys())}")
    accepted = await tg_queue.enqueue(data)
    if not accepted:
        return JSONResponse(status_code=503, content={"status": "queue_full", "detail": "Server under heavy load, try again"})
    return {"status": "ok"}

# --- Additional Dashboard API Endpoints ---

@app.get("/api/firewall/stats")
async def get_firewall_stats(authorized: bool = Depends(require_dashboard_api_key)):
    """Get Semantic Firewall statistics for dashboard."""
    from app.core.semantic_firewall import get_semantic_firewall
    fw = get_semantic_firewall()
    stats = fw.get_stats()
    recent = fw.get_audit_log(limit=50)
    return {"status": "ok", "stats": stats, "recent": [
        {"tool": e.tool_name, "decision": e.decision.value, "reason": e.reasons[-1] if e.reasons else "",
         "timestamp": e.timestamp, "depth": e.agent_depth}
        for e in recent
    ]}

@app.get("/api/firewall/rules")
async def get_firewall_rules(authorized: bool = Depends(require_dashboard_api_key)):
    """Get list of firewall rules and their priority."""
    from app.core.semantic_firewall import BUILTIN_RULES
    return {"status": "ok", "rules": [
        {"name": name, "priority": priority}
        for name, _, priority in BUILTIN_RULES
    ]}

@app.get("/api/circuit-breaker/stats")
async def get_circuit_breaker_stats(authorized: bool = Depends(require_dashboard_api_key)):
    """Get Execution Circuit Breaker statistics."""
    from app.core.circuit_breaker import execution_circuit_breaker
    stats = execution_circuit_breaker.get_stats()
    return {"status": "ok", **stats}

@app.get("/api/decision-traces/recent")
async def get_recent_traces(limit: int = 10, authorized: bool = Depends(require_dashboard_api_key)):
    """Get recent decision traces."""
    from app.core.decision_trace import trace_manager
    recent = trace_manager.get_recent_traces(n=limit)
    failures = trace_manager.get_failure_summary()
    return {"status": "ok", "traces": recent, "failure_summary": failures}

@app.get("/api/decision-traces/performance")
async def get_trace_performance(authorized: bool = Depends(require_dashboard_api_key)):
    """Get aggregated performance from decision traces."""
    from app.core.decision_trace import trace_manager
    perf = trace_manager.get_performance_summary(n=50)
    return {"status": "ok", "performance": perf}


@app.get("/api/clients")
async def get_clients(authorized: bool = Depends(require_dashboard_api_key)):
    query = "SELECT id, business_name as name, niche, target_location as location FROM clients WHERE is_active = 1"
    try:
        rows = await DatabaseManager.query(query, fetchall=True)
        return {"status": "ok", "clients": [dict(r) for r in rows]}
    except Exception as e:
        logger.error(f"Error fetching clients: {e}")
        return {"status": "ok", "clients": []}

@app.post("/api/clients")
async def create_client(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    name = data.get("name")
    niche = data.get("niche")
    location = data.get("location")
    if not name:
        raise HTTPException(status_code=400, detail="Missing client name")
        
    query = "INSERT INTO clients (business_name, niche, target_location) VALUES (?, ?, ?)"

    def _insert() -> int:
        # One connection for both: last_insert_rowid() on another pooled
        # connection answered 0.
        with DatabaseManager.connection() as conn:
            cursor = conn.execute(query, (name, niche, location))
            conn.commit()
            return cursor.lastrowid

    try:
        new_id = await asyncio.to_thread(_insert)
        return {"status": "ok", "client": {"id": new_id, "name": name, "niche": niche, "location": location}}
    except Exception as e:
        logger.error(f"Error creating client: {e}")
        logger.error(f"[API] Internal error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/tasks")
async def get_tasks(authorized: bool = Depends(require_dashboard_api_key)):
    tasks_file = os.path.join(root_path, "tasks.json")
    if os.path.exists(tasks_file):
        try:
            with open(tasks_file, "r", encoding="utf-8") as f:
                return {"status": "ok", "tasks": json.load(f)}
        except Exception as e:
            logger.warning(f"Error reading tasks.json: {e}")
    return {"status": "ok", "tasks": []}

@app.post("/api/tasks")
async def save_tasks(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    tasks_file = os.path.join(root_path, "tasks.json")
    
    current_tasks = []
    if os.path.exists(tasks_file):
        try:
            with open(tasks_file, "r", encoding="utf-8") as f:
                current_tasks = json.load(f)
        except Exception:
            pass

    if isinstance(data, list):
        current_tasks = data
    elif isinstance(data, dict):
        task_id = data.get("id")
        found = False
        for i, t in enumerate(current_tasks):
            if t.get("id") == task_id:
                if isinstance(current_tasks[i], dict):
                    current_tasks[i].update(data)
                else:
                    current_tasks[i] = data
                found = True
                break
        if not found:
            current_tasks.append(data)
            
    try:
        with open(tasks_file, "w", encoding="utf-8") as f:
            json.dump(current_tasks, f, indent=2)
        return {"status": "ok", "message": "Tasks saved successfully"}
    except Exception as e:
        logger.error(f"[API] Internal error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/tasks/delete")
async def delete_task(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    task_id = data.get("id")
    tasks_file = os.path.join(root_path, "tasks.json")
    if not task_id:
        raise HTTPException(status_code=400, detail="Missing task ID")
        
    if os.path.exists(tasks_file):
        try:
            with open(tasks_file, "r", encoding="utf-8") as f:
                tasks = json.load(f)
            tasks = [t for t in tasks if t.get("id") != task_id]
            with open(tasks_file, "w", encoding="utf-8") as f:
                json.dump(tasks, f, indent=2)
            return {"status": "ok", "message": "Task deleted"}
        except Exception as e:
            logger.error(f"[API] Internal error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
    return {"status": "ok", "message": "No tasks to delete"}

@app.get("/api/content")
async def get_content(authorized: bool = Depends(require_dashboard_api_key)):
    content_file = os.path.join(root_path, "content.json")
    if os.path.exists(content_file):
        try:
            with open(content_file, "r", encoding="utf-8") as f:
                return {"status": "ok", "content": json.load(f)}
        except Exception as e:
            logger.warning(f"Error reading content.json: {e}")
    return {"status": "ok", "content": []}

@app.post("/api/content")
async def save_content(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    content_file = os.path.join(root_path, "content.json")
    
    current_content = []
    if os.path.exists(content_file):
        try:
            with open(content_file, "r", encoding="utf-8") as f:
                current_content = json.load(f)
        except Exception:
            pass

    if isinstance(data, list):
        current_content = data
    elif isinstance(data, dict):
        content_id = data.get("id")
        found = False
        for i, c in enumerate(current_content):
            if c.get("id") == content_id:
                if isinstance(current_content[i], dict):
                    current_content[i].update(data)
                else:
                    current_content[i] = data
                found = True
                break
        if not found:
            current_content.append(data)
            
    try:
        with open(content_file, "w", encoding="utf-8") as f:
            json.dump(current_content, f, indent=2)
        return {"status": "ok", "message": "Content saved"}
    except Exception as e:
        logger.error(f"[API] Internal error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/content/delete")
async def delete_content(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    content_id = data.get("id")
    content_file = os.path.join(root_path, "content.json")
    if not content_id:
        raise HTTPException(status_code=400, detail="Missing content ID")
        
    if os.path.exists(content_file):
        try:
            with open(content_file, "r", encoding="utf-8") as f:
                content = json.load(f)
            content = [c for c in content if c.get("id") != content_id]
            with open(content_file, "w", encoding="utf-8") as f:
                json.dump(content, f, indent=2)
            return {"status": "ok", "message": "Content deleted"}
        except Exception as e:
            logger.error(f"[API] Internal error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
    return {"status": "ok", "message": "No content to delete"}

@app.get("/api/memory")
async def get_memory(authorized: bool = Depends(require_dashboard_api_key)):
    memory_file = os.path.join(root_path, "memories.json")
    if os.path.exists(memory_file):
        try:
            with open(memory_file, "r", encoding="utf-8") as f:
                return {"status": "ok", "memories": json.load(f)}
        except Exception as e:
            logger.warning(f"Error reading memories.json: {e}")
    return {"status": "ok", "memories": []}

@app.post("/api/memory")
async def save_memory(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    memory_file = os.path.join(root_path, "memories.json")
    
    current_memories = []
    if os.path.exists(memory_file):
        try:
            with open(memory_file, "r", encoding="utf-8") as f:
                current_memories = json.load(f)
        except Exception:
            pass

    if isinstance(data, list):
        current_memories = data
    elif isinstance(data, dict):
        mem_id = data.get("id")
        found = False
        for i, m in enumerate(current_memories):
            if m.get("id") == mem_id:
                if isinstance(current_memories[i], dict):
                    current_memories[i].update(data)
                else:
                    current_memories[i] = data
                found = True
                break
        if not found:
            current_memories.append(data)
            
    try:
        with open(memory_file, "w", encoding="utf-8") as f:
            json.dump(current_memories, f, indent=2)
        return {"status": "ok", "message": "Memory saved"}
    except Exception as e:
        logger.error(f"[API] Internal error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/memory/delete")
async def delete_memory(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    mem_id = data.get("id")
    memory_file = os.path.join(root_path, "memories.json")
    if not mem_id:
        raise HTTPException(status_code=400, detail="Missing memory ID")
        
    if os.path.exists(memory_file):
        try:
            with open(memory_file, "r", encoding="utf-8") as f:
                memories = json.load(f)
            memories = [m for m in memories if m.get("id") != mem_id]
            with open(memory_file, "w", encoding="utf-8") as f:
                json.dump(memories, f, indent=2)
            return {"status": "ok", "message": "Memory deleted"}
        except Exception as e:
            logger.error(f"[API] Internal error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
    return {"status": "ok", "message": "No memory to delete"}

@app.get("/api/chat/history")
async def get_chat_history(authorized: bool = Depends(require_dashboard_api_key)):
    from app.core.router import bounded_chat_history
    history = await DatabaseManager.get_state("nova_chat:0", [])
    return {"status": "ok", "history": bounded_chat_history(history)}

@app.post("/api/chat")
async def chat_with_agent(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    message = data.get("message", "")
    if not message:
        return {"status": "error", "response": "Empty message"}
    try:
        response = await router.handle_message(message, chat_id=0, history=None)
        return {"status": "ok", "response": response}
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return {"status": "error", "response": "Chat system error — see server logs"}

# ── CSV header mapping (module level so it is testable without a DB) ────────
CSV_HEADER_ALIASES = {
    "business": ("business", "company", "company_name", "name", "business_name"),
    "owner": ("owner", "owner_name", "contact", "contact_name", "first_last"),
    "email": ("email", "email_address", "owner_email", "contact_email"),
    "phone": ("phone", "phone_number", "tel", "telephone", "mobile"),
    "website": ("website", "url", "site", "web", "domain"),
    # Licence registries name the trade "Classification(s)" — that IS the
    # vertical, and on CA it is better data than the WA registry offers
    # (WA has no category field at all).
    "vertical": ("vertical", "niche", "industry", "category",
                 "classification", "classifications"),
    # Drives owner_finder's registry routing; save_lead upper-cases it on
    # write. CSLB supplies it directly, so guessing it later is strictly worse.
    "state": ("state", "state_code", "province"),
}


def _norm_csv_header(h: str) -> str:
    """Strip every non-alphanumeric so header shapes converge.

    Applied to BOTH the incoming header and the alias. The previous version
    only swapped spaces and dashes for underscores, which silently failed on
    exactly the shape licence registries emit: a real CSLB export headed
    `BusinessName` normalised to "businessname" and never matched the alias
    "business_name", so the entire import aborted with "No business/company
    column found". `PhoneNumber` and `Classification(s)` failed the same way —
    and phone is the ONLY channel a licence-registry lead can be reached on,
    since those files carry no email by statute (B&P Code §27).
    """
    import re as _re_local
    return _re_local.sub(r"[^a-z0-9]", "", (h or "").lower())


def map_csv_headers(fieldnames) -> dict:
    """{canonical_field: actual_header} for the headers we recognise."""
    lowered = {_norm_csv_header(h): h for h in (fieldnames or [])}
    header_map = {}
    for field, names in CSV_HEADER_ALIASES.items():
        for n in names:
            key = _norm_csv_header(n)
            if key in lowered:
                header_map[field] = lowered[key]
                break
    return header_map


@app.post("/api/leads/pull-sheet-edits")
async def pull_sheet_edits(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Read owner-entered EMAILS out of the Leads tab into the database.

    The sheet was write-only: restore_leads_from_sheets runs in exactly one
    place, the "database appears empty" branch at startup, so once the DB holds
    any lead nothing ever reads the sheet again. Emails typed in by hand would
    have sat there forever while every outreach lane saw a blank field.

    Narrow on purpose — `email` only, and only into a lead that has none. The
    database is the canonical owner of prospect data and the sheet is its
    projection; a projection able to overwrite arbitrary columns of its source
    is not a projection. Addresses pass the same validator as any other ingest
    path, so a typo or role address is rejected here exactly as elsewhere.
    """
    from app.skills.sheets_sync import pull_manual_edits_from_sheets
    result = await pull_manual_edits_from_sheets()
    return {"status": "ok", **result}


@app.post("/api/leads/import-csv")
async def import_leads_csv(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Import prospect lists from a CSV body (SDR Stage 1: any source → pipeline).

    Body = raw CSV text. Header names are matched flexibly (business/company/name,
    owner, email, phone, website/url, niche/vertical). Every row passes the same
    quality gates as hunted leads (_is_valid_business_email / _is_plausible_name),
    gets a deterministic ICP score, and is deduped by email or business name.
    Returns a per-row summary so Mark can see exactly what was accepted.

    Imported rows land on 'Research Hold' by default. 'New' is the status
    Nova's /leads and /focus treat as ready to contact, so a default of 'New'
    released every imported row for outreach while outreach was paused.
    `?status=New` opts in explicitly; no other status is accepted.
    """
    requested_status = (request.query_params.get("status") or "Research Hold").strip()
    if requested_status not in ("Research Hold", "New"):
        return {"status": "error",
                "error": "status must be 'Research Hold' (default) or 'New'."}
    import csv as _csv
    import io as _io
    import re as _re
    from app.skills.lead_gen_v3 import _is_valid_business_email, _is_plausible_name
    from app.skills.lead_validator import score_lead_icp

    raw = (await request.body()).decode("utf-8-sig", errors="replace")
    if not raw.strip():
        return {"status": "error", "error": "Empty body — POST raw CSV text."}

    reader = _csv.DictReader(_io.StringIO(raw))
    if not reader.fieldnames:
        return {"status": "error", "error": "CSV has no header row."}
    # Flexible header mapping — see map_csv_headers above. Lives at module
    # level so the alias table can be tested against a real registry export
    # without booting a database.
    header_map = map_csv_headers(reader.fieldnames)

    if "business" not in header_map:
        return {"status": "error", "error": f"No business/company column found in header: {reader.fieldnames}"}

    # Dedup against existing leads (email or business name, case-insensitive).
    existing = await DatabaseManager.query(
        "SELECT COALESCE(email,'') AS email, COALESCE(business,'') AS business FROM leads",
        (), fetchall=True,
    )
    seen_emails = {(dict(r).get("email") or "").lower() for r in existing if dict(r).get("email")}
    seen_names = {(dict(r).get("business") or "").lower() for r in existing if dict(r).get("business")}

    imported, skipped = [], []
    for i, row in enumerate(reader, start=2):  # start=2: header is line 1
        get = lambda f: (row.get(header_map[f], "") or "").strip() if f in header_map else ""
        business = get("business")
        if not business:
            skipped.append({"line": i, "reason": "no business name"})
            continue
        if business.lower() in seen_names:
            skipped.append({"line": i, "business": business, "reason": "duplicate business"})
            continue
        email = get("email")
        if email and not _is_valid_business_email(email):
            skipped.append({"line": i, "business": business, "reason": f"invalid email '{email}'"})
            email = ""  # keep the lead, drop the bad email
        if email and email.lower() in seen_emails:
            skipped.append({"line": i, "business": business, "reason": "duplicate email"})
            continue
        owner = get("owner")
        if owner and not _is_plausible_name(owner):
            owner = ""  # drop junk names, keep the lead
        lead = {
            "business": business,
            "owner": owner,
            "email": email.lower() if email else "",
            "phone": get("phone"),
            "website": get("website"),
            "vertical": get("vertical") or "CSV Import",
            "state": get("state"),
            "source": "csv_import",
            "status": requested_status,
            "icebreaker": "Pending review...",
        }
        lead["score"] = score_lead_icp(lead)["score"]
        lead_id = await DatabaseManager.asave_lead(lead, default_vertical=lead["vertical"], client_id=0)
        # Unified event log (ADR-0007): CSV import is a Scout source too.
        from app.core.event_log import alog_event
        await alog_event(lead_id, "lead_discovered", "scout",
                         payload={"source": "csv_import", "score": lead["score"]})
        seen_names.add(business.lower())
        if email:
            seen_emails.add(email.lower())
        imported.append({"line": i, "id": lead_id, "business": business, "score": lead["score"]})

    logger.info(f"[CSV IMPORT] imported={len(imported)} skipped={len(skipped)}")

    # Durability: imported leads lived only on the ephemeral disk — an OOM
    # restart destroyed a 5-lead import on 2026-07-21. Persist like the hunt
    # does (Drive, then Sheets fallback). Fail-open.
    if imported:
        try:
            from app.core.durability import persist_leads_durably
            await persist_leads_durably(recent_count=len(imported), source="csv_import")
        except Exception as e:
            logger.warning(f"[CSV IMPORT] persistence failed (non-fatal): {e}")

    return {"status": "ok", "imported": len(imported), "skipped": len(skipped),
            "leads": imported[:50], "skipped_detail": skipped[:50]}


@app.post("/api/actions/hunt-leads")
async def action_hunt_leads(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Kick a lead hunt. Optional JSON body/query params `niche` and
    `location` override the TARGET_NICHE env rotation — the env value on
    Render has been stale-generic since 2026-07-15 and only Mark can edit
    it, so an explicit niche here is the unblocked path to on-ICP hunts.

    `state` sets the JURISDICTION (e.g. "WA", "OR") and is what selects the
    licence registry. It is separate from `location` on purpose: `location` is
    a search term, `state` is a legal jurisdiction, and conflating the two is
    how discovery ended up deciding which registry to query by substring-
    matching a search string."""
    from app.worker import run_lead_hunt_slow_lane, start_worker_scheduler, stop_worker_scheduler
    import asyncio as _asyncio
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    niche = (payload.get("niche") or request.query_params.get("niche") or "").strip() or None
    location = (payload.get("location") or request.query_params.get("location") or "").strip() or None
    state = (payload.get("state") or request.query_params.get("state") or "").strip().upper() or None
    logger.info(f"[HUNT] job accepted — niche={niche!r} location={location!r} "
                f"state={state!r}; handing off to the slow lane")
    _keep(_asyncio.create_task(
        run_lead_hunt_slow_lane(client_id=0, niche=niche, location=location, state=state)
    ), "HUNT")
    return {"status": "ok", "message": "Lead hunt job initiated",
            "niche": niche or "(TARGET_NICHE rotation)", "location": location or "(default)",
            "state": state or "(TARGET_STATE env / inferred)"}

@app.post("/api/actions/resync-sheet")
async def action_resync_sheet(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Rewrite EVERY stored lead into the Leads tab. Body/query `limit`.

    The hunt only ever syncs the handful of leads it just touched
    (`persist_leads_durably(recent_count=count)`), which is right for a hunt
    and wrong after a SCHEMA change. When #173 added the Insurance column, the
    30 rows already in the sheet kept the old 18-column layout — so the next
    deploy restored them without cover, and only the 10 rows a later hunt
    happened to re-touch carried the new field. Cover went 30 -> 10 across one
    deploy while the row count reconciled at 40/40.

    That is the same class of silent field loss the column was added to stop,
    so the column alone was half a fix. This is the other half: the operation
    that makes an existing sheet match a changed schema.

    Runs in the BACKGROUND — a full rewrite is one Sheets call per lead and
    would exceed Render's proxy timeout well before it finished."""
    from app.core.durability import persist_leads_durably
    import asyncio as _asyncio

    # One at a time. #175 paced this loop to stay under Google's 60 reads/min,
    # and that budget is for the WHOLE user, not per call — so two overlapping
    # resyncs (a double-click, a client retry on a slow 200) run two paced
    # loops at once and put the quota straight back over the line the pacing
    # exists to hold. The failure would look exactly like the one #175 fixed,
    # which is the worst kind: a regression wearing the costume of a bug you
    # already solved.
    global _RESYNC_RUNNING
    if _RESYNC_RUNNING:
        raise HTTPException(
            status_code=409,
            detail="A sheet resync is already running. Wait for the "
                   "[DURABILITY:resync] completion line before starting another.")

    try:
        payload = await request.json()
    except Exception:
        payload = {}
    try:
        limit = int(payload.get("limit") or request.query_params.get("limit") or 500)
    except Exception:
        limit = 500
    limit = max(1, min(limit, 5000))

    async def _run_resync():
        global _RESYNC_RUNNING
        try:
            return await persist_leads_durably(recent_count=limit, source="resync")
        finally:
            # Cleared in `finally`, not in a done-callback, so a crash or a
            # cancellation cannot wedge the endpoint permanently closed.
            _RESYNC_RUNNING = False

    _RESYNC_RUNNING = True
    logger.info(f"[RESYNC] rewriting up to {limit} leads into the Leads tab")
    _keep(_asyncio.create_task(_run_resync()), "RESYNC")
    return {"status": "ok", "message": "Sheet resync started",
            "limit": limit,
            "check": "[DURABILITY:resync] log lines, then GET /api/leads"}


@app.post("/api/actions/reenrich-leads")
async def action_reenrich_leads(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    """Persistence lane: re-run the decision-maker waterfall on stored leads
    whose buyer is missing or weakly identified, upgrading them in place.
    Body/query `limit` (default 25) caps how many are processed.

    Runs in the BACKGROUND (hunt-leads pattern): the synchronous version
    exceeded Render's proxy timeout on multi-lead runs and OOM-restarted
    the 512MB instance (live 2026-07-21). `sync=1` keeps the old inline
    behavior for single-lead verification calls only (limit forced to 1).
    Results land in /api/leads and the [WATERFALL] log lines either way."""
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    try:
        limit = int(payload.get("limit") or request.query_params.get("limit") or 3)
    except Exception:
        limit = 3
    # Cap at 5 per run: the waterfall's per-lead page crawls are memory-heavy
    # and a large batch OOM-restarts the 512MB instance (live 2026-07-21).
    # Small safe batches; the loop also self-halts on the memory gate.
    limit = max(1, min(limit, 5))
    sync = str(payload.get("sync") or request.query_params.get("sync") or "") in ("1", "true")

    from app.skills.contact_waterfall import reenrich_stored_leads
    if sync:
        result = await reenrich_stored_leads(limit=1)
        return {"status": "ok", "mode": "sync", **result}

    import asyncio as _asyncio
    # Same defect as hunt-leads: an unanchored task is collectable the instant
    # this handler returns.
    logger.info(f"[WATERFALL] reenrich accepted — limit={limit}")
    _keep(_asyncio.create_task(reenrich_stored_leads(limit=limit)), "WATERFALL")
    return {"status": "ok", "mode": "background", "message": f"Reenrich queued for up to {limit} leads",
            "check": "GET /api/leads and [WATERFALL] log lines for results"}

@app.post("/api/actions/send-emails")
async def action_send_emails(authorized: bool = Depends(require_dashboard_api_key)):
    try:
        res = await check_replies(limit=5, advance_checkpoint=False)
        if res.get("status") == "error":
            return {"status": "error", "message": res.get("message", "AgentMail check failed")}
        return {"status": "ok", "message": res.get("message", f"Outreach process checked. Found {res.get('count', 0)} replies.")}
    except Exception as e:
        logger.error(f"[API] Internal error: {e}", exc_info=True)
        return {"status": "error", "message": "Internal error — see server logs"}

@app.post("/api/actions/generate-report")
async def action_generate_report(authorized: bool = Depends(require_dashboard_api_key)):
    try:
        res = await backup_database()
        if not isinstance(res, dict) or res.get("ok") is not True:
            return {"status": "error", "message": "Database backup failed. No complete snapshot was confirmed; check the backup configuration and server logs."}
        return {"status": "ok", "report": f"Database snapshot uploaded: {res.get('filename', 'orova.db')}"}
    except Exception as e:
        logger.error(f"[API] Internal error: {e}", exc_info=True)
        return {"status": "error", "message": "Internal error — see server logs"}

@app.get("/api/notifications")
async def get_notifications(authorized: bool = Depends(require_dashboard_api_key)):
    notif_file = os.path.join(root_path, "notifications.json")
    if os.path.exists(notif_file):
        try:
            with open(notif_file, "r", encoding="utf-8") as f:
                return {"status": "ok", "notifications": json.load(f)}
        except Exception:
            pass
    return {"status": "ok", "notifications": []}

@app.post("/api/notifications/read")
async def read_notifications(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    data = await request.json()
    notif_id = data.get("id")
    notif_file = os.path.join(root_path, "notifications.json")
    if os.path.exists(notif_file):
        try:
            with open(notif_file, "r", encoding="utf-8") as f:
                notifications = json.load(f)
            if notif_id == "all":
                for n in notifications:
                    n["read"] = True
            else:
                for n in notifications:
                    if n.get("id") == notif_id:
                        n["read"] = True
            with open(notif_file, "w", encoding="utf-8") as f:
                json.dump(notifications, f, indent=2)
            return {"status": "ok", "message": "Notifications updated"}
        except Exception as e:
            logger.error(f"[API] Internal error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
    return {"status": "ok"}

@app.get("/api/pending-emails")
async def get_pending_emails(authorized: bool = Depends(require_dashboard_api_key)):
    return {"status": "ok", "count": 0, "pending": []}


@app.get("/api/metrics/history")
async def get_metrics_history(authorized: bool = Depends(require_dashboard_api_key)):
    return {"status": "ok", "history": []}

@app.get("/api/skills")
async def get_skills_list(authorized: bool = Depends(require_dashboard_api_key)):
    return {"status": "ok", "skills": [
        { "name": "find_leads", "category": "Search", "status": "active", "agent": "Hawk" },
        { "name": "deep_research", "category": "Research", "status": "active", "agent": "Hawk" },
        { "name": "run_seo_audit", "category": "Research", "status": "active", "agent": "Hawk" },
        { "name": "analyze_competitor", "category": "Research", "status": "active", "agent": "Hawk" },
        { "name": "send_outreach", "category": "Email", "status": "active", "agent": "Closer" },
        { "name": "create_drip_campaign", "category": "Email", "status": "active", "agent": "Quill" },
        { "name": "write_cold_email", "category": "Copy", "status": "active", "agent": "Quill" },
        { "name": "write_ad_copy", "category": "Copy", "status": "active", "agent": "Quill" },
        { "name": "write_content", "category": "Copy", "status": "active", "agent": "Quill" },
        { "name": "create_instagram_post", "category": "Social", "status": "active", "agent": "Pixel" },
        { "name": "generate_ai_image", "category": "Creative", "status": "active", "agent": "Pixel" },
        { "name": "pipeline_report", "category": "Analytics", "status": "active", "agent": "Oracle" },
        { "name": "conversion_analysis", "category": "Analytics", "status": "active", "agent": "Oracle" },
        { "name": "roi_calculator", "category": "Analytics", "status": "active", "agent": "Oracle" },
        { "name": "trigger_retell_call", "category": "Outreach", "status": "active", "agent": "Closer" },
        { "name": "generate_proposal", "category": "Sales", "status": "active", "agent": "Closer" },
        { "name": "run_pipeline", "category": "Orchestration", "status": "active", "agent": "Nova" }
    ]}

@app.get("/api/pipelines")
async def get_pipelines_list(authorized: bool = Depends(require_dashboard_api_key)):
    return {"status": "ok", "pipelines": [
        { "name": "full_outreach", "label": "Full Outreach", "desc": "Find → Research → Draft → Approve", "steps": 3 },
        { "name": "morning_report", "label": "Morning Report", "desc": "Replies → Analytics → CEO Report", "steps": 3 },
        { "name": "competitor_blitz", "label": "Competitor Blitz", "desc": "Find → SEO Audit → Compare", "steps": 3 },
        { "name": "lead_enrich", "label": "Lead Enrichment", "desc": "Extract → Research → Save to Sheet", "steps": 3 }
    ]}

@app.post("/api/pipelines/run")
async def run_pipeline_action(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    # This legacy endpoint has no dispatcher. Never confirm nonexistent work.
    return {"status": "blocked", "message": "This pipeline launcher is not connected. No job was started."}

@app.post("/api/actions/approve-email")
async def approve_email(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    # The old UI changed a local label to 'sent' without sending anything or
    # using the approval chokepoint. It cannot authorize AgentMail cold email.
    return {"status": "blocked", "message": "This legacy email control is not connected to the approval workflow. Nothing was sent or queued; cold AgentMail outreach remains blocked."}

@app.post("/api/actions/deny-email")
async def deny_email(request: Request, authorized: bool = Depends(require_dashboard_api_key)):
    return {"status": "blocked", "message": "This legacy email control is not connected. Use reject APPROVAL-ID for an actual pending approval. No approval record was changed."}


# ═══════════════════════════════════════════════════════
# TASK EXECUTION LOOP — Background worker for `/api/tasks`
# ═══════════════════════════════════════════════════════

async def _task_execution_loop():
    """Background loop — polls tasks.json every 30 s and runs tasks."""
    _task_loop_event.set()
    logger.info("⏱️ Task execution loop started (poll interval: 30s)")
    while not _shutdown_event.is_set():
        try:
            tasks_file = os.path.join(root_path, "tasks.json")
            if not os.path.exists(tasks_file):
                await asyncio.sleep(30)
                continue
            try:
                with open(tasks_file, "r", encoding="utf-8") as f:
                    all_tasks = json.load(f)
            except Exception:
                await asyncio.sleep(30)
                continue

            changed = False
            for task in all_tasks:
                if task.get("status") not in ("todo", "backlog"):
                    continue
                task_id = task.get("id") or task.get("task_id")
                if not task_id:
                    continue
                description = task.get("title", "") + "\n" + task.get("description", "")
                assignee = task.get("assignee", "Nova")
                assignee_id = ("nova" if "nova" in str(assignee).lower() else
                               "hawk" if "hawk" in str(assignee).lower() else
                               "closer" if "closer" in str(assignee).lower() else
                               "nova")
                logger.info(f"[TASK LOOP] Executing task {task_id}: {description[:80]}... (agent={assignee_id})")
                try:
                    prompt = (
                        f"You are a task executor agent. "
                        f"Complete this task concisely and return the result as a plain-text summary:\n"
                        f"{description}"
                    )
                    result = await router.handle_message(prompt, chat_id=0, history=None)
                    task["status"] = "done"
                    task["result"] = str(result)[:1000]
                    changed = True
                    logger.info(f"[TASK LOOP] Task {task_id} marked done.")
                except Exception as exc:
                    task["status"] = "blocked"
                    task["result"] = str(exc)[:500]
                    changed = True
                    logger.error(f"[TASK LOOP] Task {task_id} blocked: {exc}")

            if changed:
                with open(tasks_file, "w", encoding="utf-8") as f:
                    json.dump(all_tasks, f, indent=2)
        except Exception as e:
            logger.error(f"[TASK LOOP] Loop error: {e}")
        await asyncio.sleep(30)

# --- Static Frontend ---
MC_PATH = os.path.join(root_path, "mission-control")
if os.path.exists(MC_PATH):
    app.mount("/", StaticFiles(directory=MC_PATH, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    # Use $PORT from environment, default to 18790
    port = int(os.environ.get("PORT", 18790))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port)

