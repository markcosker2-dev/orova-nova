"""/selftest: Nova checks every Telegram command path against the live
database and reports pass/fail to Mark. Read-only: it writes no events,
changes no switch, calls no AI and sends nothing but the reply itself."""
import asyncio
import logging
import os
import re
from pathlib import Path

logger = logging.getLogger(__name__)

_PHONE = re.compile(r"\d{3}[\s.-]?\d{3}[\s.-]?\d{4}")


async def _check(name, coro_or_fn):
    try:
        result = coro_or_fn()
        if asyncio.iscoroutine(result):
            result = await result
        ok, detail = result if isinstance(result, tuple) else (bool(result), "")
    except Exception as e:  # noqa: BLE001 - a failed check is a result, not a crash
        logger.warning(f"[SELFTEST] {name} raised: {e}")
        ok, detail = False, f"error: {type(e).__name__}"
    return f"{'✅' if ok else '❌'} {name}" + (f" ({detail})" if detail else "")


async def run_selftest() -> str:
    from app.core import dm_templates, nova_chat, weekly_report
    from app.core.event_log import dm_status
    from app.core.hardening import kill_switch_engaged, telegram_webhook_secret, zero_budget_mode

    async def dm_log():
        st = await dm_status()
        return (st is not None, "readable" if st is not None else "can't read the events table")

    async def text_has(fn, needle):
        out = await fn()
        return (needle in out, "")

    def drafts():
        texts = [dm_templates.opener("hvac", "test"), dm_templates.followup()]
        texts += [dm_templates.comment_reply(k) for k in dm_templates.COMMENT_ASSETS]
        bad = [t for t in texts if not t.endswith(dm_templates.SIGN_OFF) or "$" in t or _PHONE.search(t)]
        return (not bad, f"{len(texts)} drafts, no number or price" if not bad else "a draft broke the rules")

    def magnets():
        root = Path(__file__).resolve().parents[2] / "social" / "lead_magnet"
        missing = [k for k, f in dm_templates.LEAD_MAGNET_FILES.items() if not (root / f).is_file()]
        return (not missing, "all 3 PDFs in place" if not missing else "missing: " + ", ".join(missing))

    def schedule_ok():
        import schedule
        names = {getattr(j.job_func.args[0], "__name__", "") for j in schedule.get_jobs()
                 if getattr(j.job_func, "args", None)}
        need = {"ceo_brain_job", "engagement_reminder_job", "weekly_scorecard_job",
                "weekly_plan_job", "cloud_backup_job"}
        gone = need - names
        return (not gone, "brief, 7:47 reminder, Sunday scorecard, Monday plan, backup" if not gone
                else "missing: " + ", ".join(sorted(gone)))

    def switches():
        kill = kill_switch_engaged()
        return (True, f"kill switch {'ON' if kill else 'off'}, $0 mode {'on' if zero_budget_mode() else 'OFF'}")

    def ai_keys():
        n = sum(bool(os.getenv(k)) for k in ("GROQ_API_KEY", "GOOGLE_API_KEY", "OPENROUTER_API_KEY"))
        return (n > 0, f"{n} of 3 free AI providers configured; commands work without AI")

    def webhook():
        return (bool(telegram_webhook_secret()), "secret set" if telegram_webhook_secret() else "no secret")

    lines = await asyncio.gather(
        _check("Database and DM log", dm_log),
        _check("/status", lambda: text_has(nova_chat.pipeline_status, "Safety:")),
        _check("/brief", lambda: text_has(nova_chat.operator_brief, "To do today")),
        _check("7:47 PM reminder", lambda: text_has(nova_chat.engagement_reminder, "engagement check")),
        _check("Sunday scorecard", lambda: text_has(nova_chat.weekly_scorecard, "scorecard")),
        _check("/report", lambda: text_has(weekly_report.weekly_report, "RECOMMENDED NEXT ACTIONS")),
        _check("/opener /followup /comment drafts", drafts),
        _check("Short links (/get)", magnets),
        _check("Schedule", schedule_ok),
        _check("Safety switches", lambda: asyncio.to_thread(switches)),
        _check("AI fallback", ai_keys),
        _check("Telegram webhook", webhook),
    )
    failed = sum(1 for line in lines if line.startswith("❌"))
    head = "All checks passed." if not failed else f"{failed} check(s) failed."
    return f"Self-test: {head} Nothing was sent or logged.\n" + "\n".join(lines)
