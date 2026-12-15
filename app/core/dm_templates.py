"""Fixed DM and comment-reply templates for Telegram (/opener, /followup,
/comment). First wording approved for Mark on 4 Dec 2026; reworked on
15 Dec 2026 from the DM playbook (more trades, varied wording, a playbook
check on every draft). The new wording waits for Mark's review in its PR.

No AI and no network: Nova fills a handle, a trade phrase and what Mark
noticed into fixed text, so the copy can't drift. It never contains the demo
number (ADR-0018) or prices. Nova only DRAFTS: Mark copies and sends by hand,
then logs the send with /dm. Nothing here sends anything.
"""
import os
import re
import zlib

from app.core.event_log import DM_DAILY_CAP, DM_FOLLOWUP_AFTER_DAYS, _dm_handle, dm_status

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

# ── DM playbook (15 Dec 2026) ───────────────────────────────────────────────
# What gets a first DM to a small contractor answered, from the research in the
# "OROVA DM playbook" doc and the orova-dm-outreach-voice skill: one real detail,
# one easy question about their business (not a meeting ask), signed, short
# (under ~60 words), no link, number, price or "free", and never the same words
# twice in a batch. So each trade has several question shapes, and the handle
# picks one (a stable hash), which spreads a batch of 5 across different wording.
# Still fixed text, no AI: Nova only fills in what Mark noticed.

TRADE_QUESTIONS = {
    "hvac": (
        "curious, when a no-heat call comes in while you're on a job, who gets back to them first?",
        "are most of your jobs coming from referrals right now, or online?",
        "how are you handling the winter rush, are you managing same-day callbacks? no worries if not.",
        "do your heat pump quotes tend to close, or do a lot of them go quiet after the visit?",
    ),
    "remodel": (
        "are most of your remodel jobs coming from referrals, or from people finding you online?",
        "how far out are you booked right now, is spring already filling up?",
        "when someone asks for a kitchen quote, how many turn out to be serious? all good if you'd rather not say.",
        "when an estimate goes quiet, does anyone on your side follow up, or is that on you?",
    ),
    "builder": (
        "do most of your build clients come through agents and referrals, or homeowners coming to you direct?",
        "are you looking to take on more custom builds next year, or pretty full already?",
        "do you take on rebuilds and additions too, or mostly new builds? no worries if not.",
        "how long does it usually take from a homeowner's first message to them being ready to sign?",
    ),
    "pool": (
        "how booked are you for next season already?",
        "are most of your pool jobs coming from referrals right now, or online?",
        "of the quote requests you get, how many are actually ready to build this year? all good either way.",
    ),
    "roofing": (
        "when a storm call comes in while you're up on a roof, who picks it up?",
        "is most of your work coming from referrals right now, or online?",
        "do many of your quotes go quiet after the inspection? no worries if not.",
    ),
    "general": (
        "are most of your jobs coming from referrals right now, or online?",
        "when a quote request comes in while you're out on a job, who gets back to them?",
        "when an estimate goes quiet, do you chase it, or let it go? no worries if not.",
    ),
}

# What Mark may type after /opener @handle → the question bank it uses.
# Plumbing and electrical aren't OROVA's focus any more, so they get the
# general questions.
TRADE_ALIASES = {
    "hvac": "hvac", "heating": "hvac", "heatpump": "hvac",
    "remodel": "remodel", "remodeling": "remodel", "renovation": "remodel",
    "kitchen": "remodel", "bath": "remodel",
    "builder": "builder", "builders": "builder", "homes": "builder",
    "custom": "builder", "homebuilder": "builder",
    "pool": "pool", "pools": "pool",
    "roofing": "roofing", "roofer": "roofing",
    "general": "general", "gc": "general", "home": "general",
    "plumbing": "general", "plumber": "general",
    "electrical": "general", "electrician": "general",
}
TRADE_ENQUIRY = TRADE_ALIASES  # old name, kept for callers that check a trade word

_LEADS = ("hey, saw", "hey, noticed", "hey, just came across")
_TAKEAWAYS = ("no worries if not.", "all good either way.")
_HAS_TAKEAWAY = ("no worries", "all good")

FOLLOWUPS = (
    "no worries if now's busy. was mostly curious how you handle quote requests that come in "
    "while you're on a job. if it's not a fit, just say so and I won't message again.",
    "all good if this isn't on your radar. if it's ever useful to compare notes on how you're "
    "getting new jobs, happy to. otherwise I won't message again.",
    "last one from me. if more jobs from online ever matters, I'm around. if not, no worries, "
    "I won't message again.",
)

COMMENT_SHAPES = (
    "hey, thanks for the comment. here's {what}: {link} takes 2 min.",
    "thanks for commenting. here's {what}: {link}",
    "here you go, {what}: {link} hope it's useful.",
)

# Phrases that make a DM read like a template or a pitch (playbook, "What never to do").
BANNED_PHRASES = (
    "hope this finds you", "reaching out", "i help ", "streamline", "quick call",
    "book a call", "free", "limited", "guarantee", "demo", "touching base",
    "just bumping", "circle back", "circling back", "checking in",
)
MAX_WORDS = 60

_LINK_RE = re.compile(r"https?://|www\.|\b[a-z0-9-]+\.(com|net|org|io|co|us)\b", re.I)
_PHONE_RE = re.compile(r"(\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}")
_PRICE_RE = re.compile(r"\$|\b\d[\d,]*\s?(dollars|usd|bucks|/mo|per month|a month)\b", re.I)
_GENERIC_DETAILS = {
    "your page", "your work", "your business", "your posts", "your profile",
    "your website", "your company", "your account", "your instagram", "your facebook",
}


def _pick(key: str, n: int, salt: int = 0) -> int:
    """Stable pick in range(n) for a handle, so redrafting gives the same text
    but different handles get different wording."""
    return (zlib.crc32((key or "").lower().encode()) // (1 + salt * 7)) % n if n else 0


def _clean_detail(noticed: str, keep_case: bool = False) -> str:
    noticed = (noticed or "").strip().rstrip(".!")
    return noticed if keep_case else noticed[:1].lower() + noticed[1:]


def detail_problems(noticed: str) -> list[str]:
    """Why what Mark noticed can't go in an opener (link, number, price), or is
    too generic to prove the message was written for them."""
    d = (noticed or "").strip()
    out = []
    if _LINK_RE.search(d):
        out.append("it has a link or web address in it")
    if _PHONE_RE.search(d):
        out.append("it has a phone number in it")
    if _PRICE_RE.search(d):
        out.append("it has a price in it")
    return out


def detail_is_generic(noticed: str) -> bool:
    d = _clean_detail(noticed).lower()
    return d in _GENERIC_DETAILS or len(d.split()) < 2


def review_draft(text: str, allow_link: bool = False) -> list[str]:
    """Check a draft against the playbook. Empty list means it passes."""
    t = (text or "").strip()
    low = t.lower()
    problems = []
    if not t.endswith(SIGN_OFF):
        problems.append("not signed '— Mark, OROVA'")
    if not allow_link and _LINK_RE.search(t):
        problems.append("has a link")
    if _PHONE_RE.search(t):
        problems.append("has a phone number")
    if _PRICE_RE.search(t):
        problems.append("has a price")
    words = len(t.replace(SIGN_OFF, "").split())
    if words > MAX_WORDS:
        problems.append(f"too long ({words} words, keep it under {MAX_WORDS})")
    if t.count("?") > 1:
        problems.append("more than one question")
    if "!" in t:
        problems.append("has an exclamation mark")
    for phrase in BANNED_PHRASES:
        if phrase in low:
            problems.append(f"uses '{phrase.strip()}'")
    if "{" in t or "}" in t:
        problems.append("has a blank left in it")
    return problems


def opener(trade: str, noticed: str, key: str = "", shift: int = 0,
           lead_in: str | None = None, keep_case: bool = False) -> str:
    """One opener: a lead-in with what Mark noticed, one question for the
    trade, and the sign-off. `key` (the handle) picks the wording; `shift`
    gives the next shape for an alternative; `lead_in` fixes the opening
    words when the detail only reads one way (the finder's licence drafts);
    `keep_case` keeps a business name at the start of the detail capitalised."""
    questions = TRADE_QUESTIONS[TRADE_ALIASES.get(trade, "general")]
    i = (_pick(key, len(questions)) + shift) % len(questions)
    q = questions[i]
    lead = lead_in or _LEADS[(_pick(key, len(_LEADS), 1) + shift) % len(_LEADS)]
    if not any(w in q for w in _HAS_TAKEAWAY) and _pick(key, 3, 2) == 0:
        q = f"{q} {_TAKEAWAYS[_pick(key, len(_TAKEAWAYS), 3)]}"
    return f"{lead} {_clean_detail(noticed, keep_case)}. {q} {SIGN_OFF}"


def followup(key: str = "") -> str:
    return f"{FOLLOWUPS[_pick(key, len(FOLLOWUPS))]} {SIGN_OFF}"


def comment_reply(keyword: str, key: str = "") -> str:
    what, link = COMMENT_ASSETS[keyword], public_link(keyword)
    shape = COMMENT_SHAPES[_pick(key, len(COMMENT_SHAPES))]
    return f"{shape.format(what=what, link=link)} {SIGN_OFF}"


# Reel comment keyword → what it is. SETUP is answered by Mark personally.
# LEAK sends the worksheet until the calculator page is public.
COMMENT_ASSETS = {
    "checklist": "the 2-line lead reply checklist",
    "texts": "the 3 texts that win jobs back",
    "leak": "the missed-leads cost worksheet",
}

_USAGE = (
    "DM drafts (I draft, you send by hand, then log it with /dm @handle):\n"
    "/opener @handle hvac|remodel|builder|pool|roofing|general what-you-noticed\n"
    f"/followup @handle (once, {DM_FOLLOWUP_AFTER_DAYS}+ days after the first DM)\n"
    "/comment @handle CHECKLIST|TEXTS|LEAK")

_FOOTER = "\n\nDraft only, nothing was sent. Copy it, send it yourself, then log it with /dm @{h}."
_OPENER_FOOTER = (
    "\n\nDraft only, nothing was sent. Warm up first: follow them and like or comment on a "
    "recent post, then send this by hand 1 to 3 days later and log it with /dm @{h}.")
_FOLLOWUP_FOOTER = (
    "\n\nDraft only, nothing was sent. On Instagram, if they never accepted your message "
    "request this may not reach them: a genuine comment on their newest post, or Facebook, "
    "is the other way. Send it yourself, then log it with /dm @{h}. After this one, stop.")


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
        return comment_reply(key, handle) + _FOOTER.format(h=handle)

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
        last, today = prior.get("last_sent"), st.get("today")
        if last and today and (today - last).days < DM_FOLLOWUP_AFTER_DAYS:
            gap = (today - last).days
            return (f"Too soon: your DM to @{handle} went {gap} day{'s' if gap != 1 else ''} ago. "
                    f"Give it {DM_FOLLOWUP_AFTER_DAYS} days, then ask me again.")
        return followup(handle) + _FOLLOWUP_FOOTER.format(h=handle)

    trade = parts[2].lower() if len(parts) > 2 else ""
    if len(parts) < 4 or trade not in TRADE_ALIASES:
        return _USAGE
    noticed = parts[3]
    bad = detail_problems(noticed)
    if bad:
        return (f"No draft: what you noticed can't go in a first DM because {' and '.join(bad)}. "
                "Use a detail from their page instead, like a recent job or post.")
    draft = opener(trade, noticed, handle)
    other = opener(trade, noticed, handle, shift=1)
    notes = []
    if prior.get("sent"):
        notes.append(f"Note: you already DMed @{handle}. For a second message use /followup.")
    if st and st.get("sent_today", 0) >= DM_DAILY_CAP:
        notes.append(f"You've logged {st['sent_today']} DMs today, your limit is {DM_DAILY_CAP}. "
                     "Keep this one for tomorrow.")
    if detail_is_generic(noticed):
        notes.append("That detail could fit any business. A specific post or job works much better.")
    problems = review_draft(draft)
    if problems:
        notes.append("Check before sending: " + "; ".join(problems) + ".")
    head = ("\n".join(notes) + "\n\n") if notes else ""
    alt = f"\n\nAnother angle:\n{other}" if other != draft else ""
    return head + draft + alt + _OPENER_FOOTER.format(h=handle)
