import asyncio
import os
import re
import logging
import uuid
import httpx
from typing import Optional, Union
from app.core.hardening import rate_limiter, tracer, RequestSanitizer, operator_chat_allowed
from app.core.guardrails import Guardrails
from app.core.identity import IDENTITY_PROBE_RE as _IDENTITY_PROBE_RE, IDENTITY_DEFLECT as _IDENTITY_DEFLECT

logger = logging.getLogger(__name__)

_EMAIL_RE = re.compile(r"[\w.+\-]+@[\w\-]+\.[a-zA-Z]{2,}", re.IGNORECASE)


def _command_text(message: str) -> str:
    return re.sub(r"^(/[a-z_]+)@[a-z0-9_]+(?=\s|$)", r"\1", message.strip().lower())


def bounded_chat_history(history) -> list:
    """Keep only bounded text turns, including restored or caller-supplied state."""
    if not isinstance(history, list):
        return []
    turns = []
    for turn in history:
        if (isinstance(turn, dict) and turn.get("role") in ("user", "assistant")
                and isinstance(turn.get("content"), str)):
            content = RequestSanitizer.sanitize_string(
                turn["content"], max_len=5000 if turn["role"] == "user" else 3000)
            if turn["role"] == "user":
                content = Guardrails.sanitize_input(content)[:5000]
            turns.append({"role": turn["role"], "content": content})
    return turns[-12:]


class Router:
    def __init__(self, lead_hunter=None):
        self.lead_hunter = lead_hunter
        self.shortcuts = {
            r"/reset": self._reset_instruction,
            r"/help": self._show_help,
            r"/start": self._show_help,
            r"/leads": self._leads_handler,
            r"/contact\s+(\d+)": self._contact_handler,
            r"/focus": self._focus_handler,
            r"/next": self._focus_handler,
            r"/approve_pruning": self._approve_pruning_handler,
            r"/status": self._status_handler,
            r"/cancel\s+(\S+)": self._cancel_handler,
            r"/kill": self._kill_handler,
            r"/resume": self._resume_handler,
            r"/resume\s+yes": self._resume_confirmed_handler,
            r"/brief": self._brief_handler,
            r"/selftest": self._selftest_handler,
            r"/backup": self._backup_handler,
            r"/report": self._report_handler,
            r"/plan": self._plan_handler,
        }

    async def route(self, message: str, chat_id: int, history: list = None, agent_id: str = "nova") -> Union[str, dict]:
        # chat_id=0 is the separately authenticated dashboard, not Telegram.
        if chat_id != 0 and not operator_chat_allowed(chat_id):
            return "Admin access required."
        # [P4] Hardening: Generate request ID for tracing
        request_id = str(uuid.uuid4())[:8]
        client_id_str = f"tg_{chat_id}"
        
        # [P4] Rate limiting check
        if not rate_limiter.is_allowed(client_id_str):
            retry_after = rate_limiter.get_retry_after(client_id_str)
            logger.warning(f"[Router] Rate limit exceeded for {client_id_str}. Retry after {retry_after:.1f}s")
            tracer.trace(request_id, "rate_limit_exceeded", {"client_id": chat_id, "retry_after": retry_after})
            return {"error": "Rate limit exceeded. Please try again later.", "retry_after": retry_after}
        
        # [P4] Sanitize input
        message = RequestSanitizer.sanitize_string(message, max_len=5000).strip()
        # Also run the prompt-injection guardrail
        message = Guardrails.sanitize_input(message)[:5000]
        if not message:
            logger.warning(f"[Router] Empty/invalid message from {chat_id}")
            return "That came through empty, or my safety filter caught it. Can you send it again?"
        
        tracer.trace(request_id, "route_start", {"client_id": chat_id, "agent_id": agent_id, "msg_len": len(message)})
        
        lower_msg = _command_text(message)
        aliases = {
            "status": "/status", "leads": "/leads", "show leads": "/leads",
            "show me the leads": "/leads", "help": "/help",
            "next": "/next", "what next": "/next", "what should i do": "/focus",
            "take the lead": "/focus", "run the day": "/focus",
        }
        lower_msg = aliases.get(lower_msg, lower_msg)

        if re.match(
            r"(?:please\s+)?(?:find|prepare|get|pick)\b.*\bnext\b.*\b(?:lead|prospect|contact)\b",
            lower_msg,
        ):
            lower_msg = "/next"

        if _IDENTITY_PROBE_RE.search(lower_msg):
            logger.info(f"[Router] {request_id} Identity probe intercepted")
            tracer.trace(request_id, "identity_probe")
            return _IDENTITY_DEFLECT

        # Operator access was checked before reading state or matching shortcuts.
        for pattern, handler in self.shortcuts.items():
            m = re.fullmatch(pattern, lower_msg)
            if m:
                groups = m.groups()
                logger.info(f"[Router] {request_id} Shortcut matched '{pattern}'")
                tracer.trace(request_id, "shortcut_matched", {"pattern": pattern})
                return await handler(*groups) if groups else await handler()

        if lower_msg.startswith("/"):
            return "Unknown command or missing argument. " + await self._show_help()
        if re.match(r"(?:please\s+)?(?:find|hunt|send|email|call|contact|message|book)\b", lower_msg):
            return (
                "I stopped before doing that. I can't send, call or book from chat, so "
                "nothing went out. Send /next and I'll pick the best lead and get a first "
                "message ready for you. New hunts run from Mission Control."
            )

        # Free-form message → lean conversational Nova (human tone, grounded
        # in the live pipeline snapshot). No agentic tool-loop. Outbound
        # actions stay with the deterministic shortcuts + approval gate.
        tracer.trace(request_id, "nova_chat", {"message_preview": message[:100]})
        from app.core.nova_chat import nova_reply
        result = await nova_reply(message, chat_id=chat_id, history=history)
        tracer.trace(request_id, "route_complete", {"result_type": type(result).__name__})
        return result

    async def _reset_instruction(self):
        return "Use /forget to clear this chat's recent context. Leads and business records are kept."

    async def _status_handler(self):
        """Handle /status command - return quick pipeline status."""
        from app.core.nova_chat import pipeline_status
        return await pipeline_status()

    async def _leads_handler(self):
        # Today's new-shop picks come first; the stored pipeline is the fallback.
        from app.skills.new_shop_finder import today_list
        picks = await today_list()
        if picks:
            return picks
        from app.core.nova_chat import lead_contact_cards
        return await lead_contact_cards()

    async def _contact_handler(self, lead_id):
        from app.skills.new_shop_finder import card, lead_by_id
        shop = await lead_by_id(int(lead_id))
        if shop:
            return card(shop)
        from app.core.nova_chat import lead_contact_cards
        return await lead_contact_cards(int(lead_id))

    async def _focus_handler(self):
        from app.core.nova_chat import operator_focus
        return await operator_focus()

    async def _selftest_handler(self):
        from app.core.selftest import run_selftest
        return await run_selftest()

    async def _backup_handler(self):
        """/backup: a fresh Drive snapshot, forced even if nothing changed.

        Mark sends this right before approving a merge (merging deploys), and
        scripts/predeploy_check.py wants a backup from the last 90 minutes.
        Same wording as cmd_backup in main.py, in plain text because router
        replies go out without Markdown."""
        from app.skills.vault_skill import backup_database
        try:
            res = await backup_database(force=True)
        except Exception as e:  # noqa: BLE001 - report it, never crash the chat
            logger.error(f"[Router] /backup raised: {e}")
            res = {"ok": False, "error": type(e).__name__}
        if res.get("ok") and res.get("degraded"):
            return (f"⚠️ Saved as degraded: {res.get('filename')}. This boot did not restore "
                    "the Drive backup, so the good snapshot is protected. Do not merge yet.")
        if res.get("ok"):
            return f"✅ Backup Complete: {res.get('filename')}"
        return f"❌ Failed: {res.get('error')}"

    async def _report_handler(self):
        """/report: Mark's 8-section report from Nova's own records. No AI."""
        from app.core.weekly_report import weekly_report
        return await weekly_report()

    async def _plan_handler(self):
        """/plan: the weekly growth plan (records + free web search + free AI)."""
        from app.core.weekly_report import growth_plan
        return await growth_plan()

    async def _brief_handler(self):
        from app.core.nova_chat import operator_brief
        return await operator_brief()

    async def _kill_handler(self):
        """Engage the global kill switch. Deterministic; no confirmation, since
        stopping is always the safe direction."""
        from app.core.hardening import set_kill_switch, kill_switch_engaged
        try:
            await asyncio.to_thread(set_kill_switch, True)
        except Exception as e:
            logger.error(f"[Router] /kill could not write the flag: {e}")
            return ("I couldn't save the kill switch. Set OROVA_KILL_SWITCH=1 in Render "
                    "to stop everything for sure.")
        if not await asyncio.to_thread(kill_switch_engaged):
            return "I saved the kill switch but it doesn't read back as on. Set OROVA_KILL_SWITCH=1 in Render."
        return ("Kill switch ON. Every send, call and outreach lane is stopped; backups keep running. "
                "Send /resume to turn it off.")

    async def _resume_handler(self):
        from app.core.nova_chat import safety_line
        line = await asyncio.to_thread(safety_line)
        return (f"{line}\nTo turn the kill switch off, send /resume yes. "
                "Your other safety settings stay as they are.")

    async def _resume_confirmed_handler(self):
        from app.core.hardening import set_kill_switch, kill_switch_engaged
        from app.core.nova_chat import safety_line
        if os.getenv("OROVA_KILL_SWITCH", "").strip().lower() in {"1", "true", "yes", "on"}:
            return ("The kill switch is set in Render (OROVA_KILL_SWITCH), so it stays on. "
                    "Only removing that setting in Render turns it off.")
        try:
            await asyncio.to_thread(set_kill_switch, False)
        except Exception as e:
            logger.error(f"[Router] /resume could not write the flag: {e}")
            return "I couldn't change the kill switch, so it stays as it was. Try again."
        if await asyncio.to_thread(kill_switch_engaged):
            return "The kill switch still reads as on (the database may be unreachable), so nothing resumed."
        return "Kill switch off.\n" + await asyncio.to_thread(safety_line)

    async def _cancel_handler(self, task_id: str = None):
        """Handle /cancel {task_id} command - cancel pending auto-execution."""
        if not task_id:
            return "❌ Usage: /cancel {task_id}"
        from app.core.ceo_brain import CEOBrain
        brain = CEOBrain()
        cancelled = await brain.cancel_auto_execute(task_id)
        if cancelled:
            return f"✅ Cancelled task `{task_id}`"
        return f"❌ Task `{task_id}` not found or already executing."

    async def _approve_pruning_handler(self):
        # Legacy ID lists have no tenant scope, expiry, reviewed disposition or
        # verified contact history. Never consume them after a deployment.
        return (
            "No leads were archived. Age-only bulk pruning is disabled. "
            "Review the actual contact history and disposition before an individual archive decision; "
            "untouched prospects stay in the CRM."
        )

    async def _greet(self):
        return "👋 I'm Nova, your OROVA AI. Ready to work."

    async def _health_check(self):
        return "✅ System Status: ONLINE"

    async def _show_help(self):
        return ("/brief: today's to-do list\n"
                "/report: this week's report in your format (no AI) · "
                "/plan: weekly growth plan with web sources (free AI, Monday 9 AM too)\n"
                "/dm @handle: log a DM you sent by hand · /reply @handle: log their reply "
                "(add 'stop' if they said no) · /dms: today's count and follow-ups\n"
                "/sort @handle their reply: tag it (interested, question, not now, no) and "
                "draft your answer (free AI, sends nothing, logs the reply)\n"
                "/opener @handle hvac what-you-noticed · /followup @handle · "
                "/comment @handle CHECKLIST|TEXTS|LEAK: DM drafts for you to send by hand\n"
                "/selftest: check every command (sends and logs nothing)\n"
                "/backup: save a fresh database backup now (send it before a merge)\n"
                "/kill: stop every send and call now · /resume: turn the kill switch off\n"
                "/focus or /next — Nova picks and prepares the next safe move\n"
                "/status — actual pipeline counts and blockers\n"
                "/leads — today's new-shop leads (or five uncontacted prospects)\n"
                "/sent 12, /replied 12 — mark a new-shop lead after you message it\n"
                "/contact ID — recorded contact details and a manual first-message draft\n"
                "/forget — clear recent chat context only\n"
                "Nova advances safe preparation autonomously. Sending, calling, spending, "
                "publishing and deployment remain gated; no automatic cold outreach in $0 mode.")

    async def _confirm_presence(self):
        return "Yes, Boss. I am here."

    async def handle_message(self, message: str, chat_id: int, history: list = None) -> str:
        from app.core.database import DatabaseManager
        if chat_id != 0 and not operator_chat_allowed(chat_id):
            return "Admin access required."
        message = RequestSanitizer.sanitize_string(message, max_len=5000).strip()
        message = Guardrails.sanitize_input(message)[:5000]
        key = f"nova_chat:{chat_id}"
        if _command_text(message) == "/forget":
            try:
                await DatabaseManager.set_state(key, [])
            except Exception:
                logger.warning("[Router] Could not clear recent chat context")
                return "I couldn't clear recent chat context. Please try /forget again."
            return "Recent chat context cleared. Your leads and business records are unchanged."
        if history is None:
            try:
                history = await DatabaseManager.get_state(key, [])
            except Exception:
                logger.warning("[Router] Recent chat context unavailable")
                history = []
        history = bounded_chat_history(history)[-10:]
        result = await self.route(message, chat_id, history)
        if isinstance(result, dict):
            result = result.get("error") or result.get("response") or "No action was completed."
        result = result if isinstance(result, str) and result else "No action was completed."
        try:
            await DatabaseManager.set_state(key, (history + [
                {"role": "user", "content": message[:5000]},
                {"role": "assistant", "content": result[:3000]},
            ])[-12:])
        except Exception:
            logger.warning("[Router] Could not retain recent chat context")
        return result

    async def _send_telegram(self, chat_id: int, text: str, parse_mode: Optional[str] = None) -> bool:
        """Send a Telegram message with one retry on failure."""
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            logger.error("[Router] Cannot send Telegram: TELEGRAM_BOT_TOKEN missing")
            return False
        for attempt in range(2):
            try:
                payload = {"chat_id": chat_id, "text": text[:4096]}
                if parse_mode:
                    payload["parse_mode"] = parse_mode
                async with httpx.AsyncClient(timeout=15) as client:
                    res = await client.post(
                        f"https://api.telegram.org/bot{token}/sendMessage",
                        json=payload,
                    )
                if res.status_code == 200:
                    return True
                logger.error(f"[Router] Telegram send failed (attempt {attempt+1}): {res.status_code} {res.text}")
            except Exception as e:
                logger.error(f"[Router] Telegram send exception (attempt {attempt+1}): {e}")
            await asyncio.sleep(1)
        return False
