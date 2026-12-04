"""Fixed DM and comment-reply templates for Telegram (/opener, /followup,
/comment). Wording approved for Mark on 4 Dec 2026.

No AI and no network: Nova fills a handle, a trade phrase and what Mark
noticed into fixed text, so the copy can't drift. It never contains the demo
number (ADR-0018) or prices. Nova only DRAFTS: Mark copies and sends by hand,
then logs the send with /dm. Nothing here sends anything.
"""
import os

from app.core.event_log import _dm_handle, dm_status

SIGN_OFF = "— Mark, OROVA"

# Keyword → PDF in social/lead_magnet/. Nova serves these at /get/<keyword>
# (app/main.py), so prospects get a short link on Nova's own domain instead
# of a raw GitHub file URL. The Dockerfile copies the PDFs into the image.
LEAD_MAGNET_FILES = {
    "checklist": "OROVA_2-line_lead_reply_checklist.pdf",
    "texts": "OROVA_3_texts_that_win_jobs_back.pdf",
    "leak": "OROVA_missed_leads_cost_worksheet.pdf",
}


def public_link(keyword: str) -> str:
    base = (os.getenv("RENDER_EXTERNAL_URL") or "https://orova-nova.onrender.com").rstrip("/")
    return f"{base}/get/{keyword}"

# Trade word → how an enquiry is usually called in that trade.
TRADE_ENQUIRY = {
    "hvac": "a service call",
    "roofing": "a roof quote request",
    "roofer": "a roof quote request",
    "plumbing": "a service call",
    "plumber": "a service call",
    "electrical": "a quote request",
    "electrician": "a quote request",
    "general": "a quote request",
    "gc": "a quote request",
}

# Reel comment keyword → (what it is, public link). SETUP is answered by Mark
# personally. LEAK sends the worksheet until the calculator page is public.
COMMENT_ASSETS = {
    "checklist": "the 2-line lead reply checklist",
    "texts": "the 3 texts that win jobs back",
    "leak": "the missed-leads cost worksheet",
}

_USAGE = (
    "DM drafts (I draft, you send by hand, then log it with /dm @handle):\n"
    "/opener @handle hvac|roofing|plumbing|electrical|general what-you-noticed\n"
    "/followup @handle (once, 3+ days after the first DM)\n"
    "/comment @handle CHECKLIST|TEXTS|LEAK")

_FOOTER = "\n\nDraft only, nothing was sent. Copy it, send it yourself, then log it with /dm @{h}."


def opener(trade: str, noticed: str) -> str:
    noticed = noticed.strip().rstrip(".")
    noticed = noticed[:1].lower() + noticed[1:]
    return (f"hey, noticed {noticed}. curious, when {TRADE_ENQUIRY[trade]} comes in "
            f"while you're out on a job, who usually gets back to them? {SIGN_OFF}")


def followup() -> str:
    return ("hey, just bumping this in case it got buried. if it's not a fit, no worries, "
            f"just say so and I won't message again. {SIGN_OFF}")


def comment_reply(keyword: str) -> str:
    what, link = COMMENT_ASSETS[keyword], public_link(keyword)
    return f"hey, thanks for commenting! here's {what}: {link} takes 2 min. {SIGN_OFF}"


async def handle_template_command(text: str) -> str | None:
    """Parse /opener, /followup and /comment. None when `text` is none of them."""
    parts = (text or "").strip().split(maxsplit=3)
    if not parts:
        return None
    cmd = parts[0].lower().split("@", 1)[0]
    if cmd not in ("/opener", "/followup", "/comment"):
        return None
    handle = _dm_handle(parts[1]) if len(parts) > 1 else None
    if not handle:
        return _USAGE

    if cmd == "/comment":
        key = parts[2].lower() if len(parts) > 2 else ""
        if key == "setup":
            return "SETUP gets a personal reply from you, so there's no template. Answer them yourself."
        if key not in COMMENT_ASSETS:
            return f"Unknown keyword. {_USAGE}"
        return comment_reply(key) + _FOOTER.format(h=handle)

    st = await dm_status()
    prior = (st or {}).get("handles", {}).get(handle, {})
    if prior.get("declined"):
        return f"@{handle} already said no. No draft: don't message them again."

    if cmd == "/followup":
        if st is None:
            return "I couldn't read the DM log, so I can't check this is their only follow-up. Try again."
        if not prior.get("sent"):
            return f"No DM to @{handle} is logged yet, so there's nothing to follow up. Use /opener."
        if prior.get("replied"):
            return f"@{handle} already replied. Answer them by hand instead of a follow-up."
        if prior["sent"] >= 2:
            return f"@{handle} already had a follow-up. One is the limit, so no draft."
        return followup() + _FOOTER.format(h=handle)

    if len(parts) < 4 or parts[2].lower() not in TRADE_ENQUIRY:
        return _USAGE
    draft = opener(parts[2].lower(), parts[3])
    if prior.get("sent"):
        draft = f"Note: you already DMed @{handle}. For a second message use /followup.\n\n" + draft
    return draft + _FOOTER.format(h=handle)
