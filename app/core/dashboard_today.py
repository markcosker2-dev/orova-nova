"""The dashboard's "Today" screen: one read-only snapshot of what needs Mark.

Extension-first (CLAUDE.md): every number here is a projection of an existing
owner, never a second copy.
  - safety switches  -> app.core.hardening + app.core.approval_gate (env/state)
  - DMs sent by hand -> event_log.dm_status() (the Telegram /dm and /reply log)
  - lead statuses    -> the `leads` table
  - offers / prices  -> knowledge/facts/company.json (ADR-0005)

It reads only. Nothing here sends, calls, writes or changes state. A part that
can't be read comes back as None so the screen says "unknown" instead of
showing a false zero.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

from app.core.database import DatabaseManager

logger = logging.getLogger(__name__)

# Leads in these statuses need a person: the call lane claimed them and the
# outcome was never confirmed (worker.CALL_CLAIM_STATUS / CALL_UNKNOWN_STATUS).
STUCK_STATUSES = ("Calling", "Call Outcome Unknown")
_FACTS_PATH = Path(__file__).resolve().parents[2] / "knowledge" / "facts" / "company.json"


def safety() -> dict:
    import os
    from app.core.approval_gate import autopilot_enabled
    from app.core.hardening import kill_switch_engaged, zero_budget_mode
    return {
        "zero_budget": zero_budget_mode(),
        "kill_switch": kill_switch_engaged(),
        "email_autopilot": autopilot_enabled("email"),
        "reply_autopilot": autopilot_enabled("reply"),
        "calls_autopilot": autopilot_enabled("call"),
        "build": (os.getenv("RENDER_GIT_COMMIT") or os.getenv("BUILD_SHA") or "unknown")[:7],
    }


def offers(path: Path = _FACTS_PATH) -> list | None:
    """The service lines on sale, as plain lines, straight from the knowledge facts.

    Never-Miss-A-Job (Line 2) is listed only while
    `pricing.never_miss_a_job.active` is true (paused 2026-12-15, Mark)."""
    try:
        pricing = json.loads(path.read_text(encoding="utf-8"))["pricing"]
        f = pricing["founding_client_offer"]
        n = pricing["never_miss_a_job"]
        lines = [
            {"name": "Meta leads + fast follow-up (founding)",
             "price": f"${f['fee_monthly_usd']:,}/mo for {f['term_days']} days, {f['slots']} slots",
             "detail": f"Ad spend is paid by the client straight to Meta: ${f['ad_spend_usd']}."},
        ]
        if n.get("active") is True:
            fo = n["founding_offer"]
            lines.append(
                {"name": "Never-Miss-A-Job",
                 "price": " / ".join(f"${n[k]['monthly_usd']:,}" for k in ("starter", "growth", "pro"))
                          + "/mo (Starter / Growth / Pro) plus setup",
                 "detail": f"Founding: {fo['plan'].title()} at ${fo['monthly_usd']:,}/mo for "
                           f"{fo['months']} months, {fo['slots']} slots, no setup fee. No guarantee."})
        return lines
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as e:
        logger.warning(f"[TODAY] offers unreadable: {e}")
        return None


async def lead_counts() -> dict | None:
    try:
        rows = await DatabaseManager.query(
            "SELECT COALESCE(NULLIF(status, ''), 'New') AS status, COUNT(*) AS n FROM leads "
            "WHERE client_id = 0 GROUP BY 1 ORDER BY n DESC", fetchall=True)
        stuck = await DatabaseManager.query(
            "SELECT id, business, status FROM leads WHERE client_id = 0 AND status IN (?, ?) "
            "ORDER BY id DESC LIMIT 25", STUCK_STATUSES, fetchall=True)
        new_week = await DatabaseManager.query(
            "SELECT COUNT(*) AS n FROM leads WHERE client_id = 0 "
            "AND created_at >= datetime('now', '-7 days')", fetchone=True)
    except Exception as e:
        logger.warning(f"[TODAY] lead counts unreadable: {e}")
        return None
    return {
        "by_status": {dict(r)["status"]: dict(r)["n"] for r in rows or []},
        "stuck": [dict(r) for r in stuck or []],
        "added_7d": dict(new_week)["n"] if new_week else 0,
    }


async def dms() -> dict | None:
    from app.core.event_log import DM_DAILY_CAP, dm_status
    st = await dm_status()
    if st is None:
        return None
    try:
        week = await DatabaseManager.query(
            "SELECT event_type, COUNT(*) AS n FROM events WHERE event_type IN "
            "('dm_sent', 'dm_reply', 'dm_declined') AND ts >= datetime('now', '-7 days') "
            "GROUP BY event_type", fetchall=True)
        week_counts = {dict(r)["event_type"]: dict(r)["n"] for r in week or []}
    except Exception as e:
        logger.warning(f"[TODAY] DM week unreadable: {e}")
        week_counts = None
    return {
        "sent_today": st["sent_today"], "cap": DM_DAILY_CAP,
        "followups_due": st["followups_due"],
        "week": week_counts,
    }


async def snapshot() -> dict:
    return {
        "status": "ok",
        "safety": safety(),
        "dms": await dms(),
        "leads": await lead_counts(),
        "offers": offers(),
    }
