import os
import re
import json
import asyncio
import socket
import logging
import urllib.parse
import httpx
from bs4 import BeautifulSoup, NavigableString
from typing import Dict, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor

from app.skills.notes_skill import log_skill_note

logger = logging.getLogger(__name__)

# ─── MX VERIFICATION (FREE, NO API KEY) ──────────────────────────
async def _verify_mx(domain: str) -> bool:
    """
    Check if a domain has MX records (i.e., can receive email).
    Uses dnspython in a thread executor to avoid blocking the event loop.
    Returns True if MX records exist, False otherwise.
    """
    if not domain or "." not in domain:
        return False
    try:
        import dns.resolver
        loop = asyncio.get_running_loop()
        def _check():
            try:
                answers = dns.resolver.resolve(domain, "MX", lifetime=3)
                return bool(answers)
            except Exception:
                return False
        result = await loop.run_in_executor(None, _check)
        if result:
            return True
        # Fallback: try socket.gethostbyname as a basic connectivity check
        try:
            await loop.run_in_executor(None, lambda: socket.gethostbyname(domain))
            return True  # Domain exists, assume it can receive mail
        except Exception:
            return False
    except Exception:
        return False

# ─── SINGLETONS, EXECUTORS AND HELPERS ────────────────────────────
_ai_client = None
_ai_client_lock = asyncio.Lock()

async def _get_ai_client_async():
    global _ai_client
    if _ai_client is None:
        async with _ai_client_lock:
            if _ai_client is None:
                from app.core.ai_client import UnifiedAIClient
                _ai_client = UnifiedAIClient()
    return _ai_client


_shared_client = None
_shared_client_loop = None


async def _get_shared_client() -> httpx.AsyncClient:
    """The shared client for the running event loop.

    Worker lanes run each job in its own short-lived loop, and a client can't
    outlive the loop it was used on ("Event loop is closed"). A new loop gets a
    new client; same reason as lead_gen_v3._get_http_client (PR #288)."""
    global _shared_client, _shared_client_loop
    loop = asyncio.get_running_loop()
    if _shared_client is None or _shared_client.is_closed or _shared_client_loop is not loop:
        # No await between the check and the assignment, so no lock is needed.
        _shared_client = httpx.AsyncClient(
            follow_redirects=True,
            timeout=8.0,
            verify=True,
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        )
        _shared_client_loop = loop
    return _shared_client


_firecrawl_executor = ThreadPoolExecutor(max_workers=3, thread_name_prefix="firecrawl")
# Fan-out cap owned by app/core/hardening.CONCURRENCY_LIMITS (see the note
# there): was a hard-coded 10 against a page list of at most 5-7, so it never
# blocked and guarded nothing.
from app.core.hardening import concurrency_limit as _concurrency_limit
_crawl_semaphore = asyncio.Semaphore(_concurrency_limit("page_crawl"))
_NON_DIGIT_RE = re.compile(r'\D')



def _mask_email(email: str) -> str:
    """j***@domain.com — enough to debug, no PII in third-party log storage."""
    if not email or "@" not in email:
        return "<none>"
    local, _, domain = email.partition("@")
    return f"{local[:1]}***@{domain}"


def _mask_phone(phone: str) -> str:
    """Last 4 digits only."""
    digits = _NON_DIGIT_RE.sub("", phone or "")
    return f"***{digits[-4:]}" if len(digits) >= 4 else "<invalid>"

def _score_and_select_email(emails: list, domain: str) -> Optional[str]:
    if not emails:
        return None
    # 1. Prioritize domain matches
    domain_matches = [e for e in emails if e.lower().endswith(f"@{domain}")]
    if domain_matches:
        # Prioritize non-generic domain matches
        non_generic = [e for e in domain_matches if not any(g in e.lower() for g in ["info@", "contact@", "sales@", "hello@", "support@"])]
        if non_generic:
            return non_generic[0]
        return domain_matches[0]
    # 2. Then non-generic emails
    non_generic = [e for e in emails if not any(g in e.lower() for g in ["info@", "contact@", "sales@", "hello@", "support@"])]
    if non_generic:
        return non_generic[0]
    # 3. Fallback to the first one
    return emails[0]


def _normalize_phone_to_e164(phone: str) -> str:
    """Validate and format phone to E.164 using the `phonenumbers` library.
    
    Falls back to basic digit-based formatting if phonenumbers is unavailable.
    Retains fake-number pre-checks (repeated digits, sequential, 999-prefix).
    """
    if not phone:
        return ""
    digits = _NON_DIGIT_RE.sub('', phone)
    if len(digits) < 10:
        return ""
    
    # Pre-check: reject obvious fakes before hitting the library
    raw_number = digits[-10:]
    if len(set(raw_number)) == 1:
        logger.warning(f"[PHONE] Rejecting fake number with repeated digits: {_mask_phone(phone)}")
        return ""
    sequential_patterns = ["1234567890", "9876543210", "0123456789", "2345678901", "0987654321"]
    if raw_number in sequential_patterns:
        logger.warning(f"[PHONE] Rejecting fake sequential number: {_mask_phone(phone)}")
        return ""
    if raw_number.startswith("999"):
        logger.warning(f"[PHONE] Rejecting fake number starting with 999: {_mask_phone(phone)}")
        return ""
    
    # ── phonenumbers library (proper validation) ──
    try:
        import phonenumbers
        parsed = phonenumbers.parse(phone, "US")  # Default region US
        if phonenumbers.is_valid_number(parsed):
            e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
            logger.debug(f"[PHONE] phonenumbers validated: {_mask_phone(e164)}")
            return e164
        # Not a valid number — log and reject
        logger.warning(f"[PHONE] phonenumbers rejected invalid: {_mask_phone(phone)}")
        return ""
    except Exception:
        pass  # Fall through to basic formatting
    
    # ── Fallback: basic digit formatting (no library) ──
    if len(digits) == 10:
        return f"+1{digits}"
    elif len(digits) == 11 and digits.startswith("1"):
        return f"+{digits}"
    elif len(digits) > 10:
        return f"+{digits}"
    return ""

# ═══════════════════════════════════════════════════════════════════════════════
# ENRICHMENT ENGINE V4 — Patched Core
# ═══════════════════════════════════════════════════════════════════════════════

EMAIL_REGEX = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
PHONE_REGEX = r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
# Extended phone: international, extensions, dotted formats
PHONE_REGEX_EXTENDED = (
    r'(?:\+?1[\s.\-]?)?\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}'
    r'(?:\s*(?:ext|extension|x|#)\s*\d{2,6})?'
)

JUNK_EMAIL_PATTERNS = [
    'example', '.png', '.jpg', '.gif', '.svg', '.webp', '.css', '.js',
    'sentry', 'webpack', 'wixpress', 'noreply', 'no-reply', 'donotreply',
    'test@', 'email@', 'your@', 'name@', 'user@', 'admin@', 'support@',
    'privacy@', 'legal@', 'abuse@', 'postmaster@', 'mailer-daemon',
]

# Strings that do NOT occur on an ordinary site — seeing one means the page
# really is an interstitial rather than the site.
_HARD_BLOCK_SIGNALS = [
    "cf-browser-verification",
    "challenge-form",
    "checking your browser",
    "enable javascript and cookies",
    "ddos-guard",
    "just a moment",
    "ray id",
]

# Words that also appear on ordinary sites, so they cannot be trusted alone.
#
# Measured 2026-08-22 against every reachable prospect site in production:
# a bare "captcha" substring discarded 9 of 10. All ten returned HTTP 200 with
# real content; the match was invariably an attribute on the business's own
# CONTACT FORM — `captcha="true" data-captcha-position="bottomleft"`.
#
# That is worse than a random 90% loss, because a contact form is exactly what
# a GOOD contractor site has: the detector preferentially destroyed the best
# prospects. It silently emptied every consumer of _fetch_page —
# build_dossier (icebreaker 0/10), contact_waterfall (owner_title 0/10), and
# the light_enrich crawl — and each one fails open, so nothing ever raised.
#
# Same shape as the Houzz ad-signal false positive: a detector that fires on
# almost everything is not a detector. Live-test signals against ~10 real
# sites before trusting them.
_WEAK_BLOCK_SIGNALS = [
    "captcha",
    "bot protection",
]

# A genuine interstitial IS the whole response: a few KB of challenge markup
# with no site content. The smallest REAL prospect site measured was 19KB, and
# Cloudflare-style challenges run well under 10KB, so 12KB separates them with
# room on both sides.
_WEAK_BLOCK_MAX_CHARS = 12_000

# Kept as the union for anything that imports the old name.
BLOCK_SIGNALS = _HARD_BLOCK_SIGNALS + _WEAK_BLOCK_SIGNALS

TITLE_KEYWORDS = [
    "owner", "founder", "co-founder", "ceo", "chief executive",
    "president", "principal", "operator", "managing director",
    "managing partner", "partner", "director",
]

OWNER_PATTERNS = [
    r'(?:owner|co[-\s]?owner|founder|co[-\s]?founder|ceo|chief\s+executive|president|principal|operator|partner)[:\s,\-–]+([A-Za-z\'\-]+(?:\s+[A-Za-z\'\-]+){1,3})',
    r'([A-Za-z\'\-]+(?:\s+[A-Za-z\'\-]+){1,3})[,\s\-–]+(?:owner|co[-\s]?owner|founder|co[-\s]?founder|ceo|chief\s+executive|president|principal|operator)',
    r"I(?:'m| am)\s+([A-Za-z\'\-]+\s+[A-Za-z\'\-]+),?\s*(?:owner|founder|ceo|president|principal)",
    r'(?:founded|owned|run|operated|started|led)\s+by\s+([A-Za-z\'\-]+(?:\s+[A-Za-z\'\-]+){1,2})',
    r'(?:meet|introducing)\s+([A-Za-z\'\-]+(?:\s+[A-Za-z\'\-]+){1,2})[,\s]+(?:our\s+)?(?:owner|founder|ceo|president)',
]

FALSE_POSITIVE_NAMES = frozenset({
    'About Us', 'Contact Us', 'Read More', 'Learn More', 'Our Team',
    'Get Started', 'Meet Our', 'Our Story', 'Click Here', 'Sign Up',
    'Log In', 'View More', 'See All', 'Find Out', 'Call Now',
    'Free Quote', 'Get Quote', 'Request Quote', 'Schedule Now',
    'Book Now', 'Learn More', 'See More',
})

LOCATION_BLACKLIST = frozenset({
    "Silver Lake", "Los Angeles", "New York", "Brooklyn", "Chicago", "San Francisco", "Seattle", "Portland", "Austin", "Denver", "Miami", "Boston", "Santa Monica", "Beverly Hills", "Hollywood", "Pasadena", "Long Beach", "Anaheim", "Irvine", "San Diego", "Oakland", "Berkeley", "Sacramento", "Fresno", "Kansas City", "Phoenix", "Las Vegas", "Atlanta", "Dallas", "Houston", "Nashville", "Phoenix", "Philadelphia", "Pittsburgh", "Cincinnati", "Columbus", "Charlotte", "Raleigh", "Orlando", "Tampa", "St. Louis", "Minneapolis", "Detroit", "Cleveland", "Indianapolis", "Jacksonville", "Memphis", "Baltimore", "Milwaukee", "Albuquerque", "Tucson", "Omaha", "Tulsa", "Arlington", "Tallahassee", "Baton Rouge", "Richmond", "Des Moines", "Little Rock", "Jackson", "Frankfort", "Montgomery", "Juneau", "Honolulu", "Anchorage",
})

MEDIA_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp', '.ico', '.pdf', '.mp4', '.mov'}
CDN_PATTERNS = ['cloudinary', 'cloudfront', 'amazonaws', 'akamai', 'imgix', 'twimg', 'fbcdn', 'yelpcdn.com']


# ─── AD-SIGNAL DETECTION ──────────────────────────────────────────
# Nova cannot query the Meta Ad Library: the API serves political/issue ads
# only, the UI is a React app needing a browser Render's free tier can't run,
# and scraping Meta risks the ad account the entire business depends on
# (vault/10-brain/traction-playbook.md :: "Why Nova can't scrape the Ad
# Library"). The same signal is already sitting in the prospect's own homepage
# HTML for free: a Meta Pixel proves they run Meta ads, and an Angi/HomeAdvisor/
# Thumbtack listing proves they already PAY for leads and names the competitor
# we would be displacing. Together those satisfy the ICP qualifier "already
# paying for leads and unhappy" (ADR-0012).

# Matched as HOSTS INSIDE A URL, never as bare substrings. Two separate traps:
#   1. "angi" is a substring of "changing"/"ranging"/"hanging"/"exchanging" —
#      ordinary remodeler copy, so the bare name is unusable;
#   2. even "angi.com" as a plain substring over-fires. It matches the longer
#      host "notangi.com", and it matches prose like "unlike angi.com, we
#      don't sell your info" — which is a business saying it does NOT pay for
#      leads, the exact opposite of the signal we want.
# Anchoring to a URL host means only an actual link or badge counts. A text
# mention is not evidence anyone is paying, and must not be treated as such.
#
# PAY-PER-LEAD marketplaces: the business buys leads here, so a link or badge
# IS the ADR-0012 qualifier ("already paying for leads") and names the
# competitor we would displace.
_PAY_PER_LEAD_MARKETPLACES = {
    "angi": ("angi.com", "angieslist.com"),
    "homeadvisor": ("homeadvisor.com",),
    "thumbtack": ("thumbtack.com",),
    "porch": ("porch.com",),
    "bark": ("bark.com",),
}

# DIRECTORY / portfolio platforms: a profile is normally FREE, so a link
# proves presence, not spend. Separated after live-testing 9 real California
# remodeler homepages on 2026-07-25 — houzz appeared on 8 of 9, i.e. almost no
# discriminating power, and while it was pooled with the marketplaces it
# inflated "paying_for_leads" to 8/9 and made the ICP qualifier meaningless.
# Kept as context, deliberately NOT counted as paying.
_DIRECTORY_PLATFORMS = {
    "houzz": ("houzz.com",),
}


def _host_res(groups: dict) -> dict:
    return {
        name: re.compile(
            r"(?:https?:)?//(?:[a-z0-9-]+\.)*"
            + r"(?:" + "|".join(re.escape(d) for d in domains) + r")"
            + r"(?![a-z0-9.-])"
        )
        for name, domains in groups.items()
    }


_PAY_PER_LEAD_RES = _host_res(_PAY_PER_LEAD_MARKETPLACES)
_DIRECTORY_RES = _host_res(_DIRECTORY_PLATFORMS)

# Pixel-specific markers. Bare "connect.facebook.net" is deliberately NOT one:
# that host also serves sdk.js for like buttons and social login, neither of
# which means anyone is buying ads.
_META_PIXEL_MARKERS = ("fbevents.js", "fbq(")
# The noscript beacon, which must keep its query separator. Bare
# "facebook.com/tr" is a substring of ordinary page links like
# facebook.com/treehouseremodeling or facebook.com/tributes — and a business
# linking its own Facebook page is the single most common thing on these
# sites, so the loose form would have fired almost everywhere.
_META_PIXEL_BEACON_RE = re.compile(r"facebook\.com/tr/?\?")

# Google ADS, not Google Analytics. A bare gtag() carrying a G- measurement ID
# is plain analytics and sits on roughly half the web — flagging that as "runs
# ads" would make the field worthless. AW- is the Ads conversion-ID prefix; it
# is required to be quote/slash/equals-delimited and followed by real digits so
# a CSS class like "aw-header" can't trip it.
_GOOGLE_ADS_HOSTS = ("googleadservices.com", "googleads.g.doubleclick.net")
_GOOGLE_ADS_RE = re.compile(r"""['"/=]aw-\d{6,}""")

# Lead-gen CTA. Live-tested 2026-07-25: this fired on 9 of 9 real remodeler
# homepages, so its PRESENCE carries almost no information — every contractor
# offers a free estimate. Kept because its ABSENCE is still meaningful (a site
# with no capture mechanism at all is not running acquisition), but it must
# never be treated as a qualifying signal on its own.
_LEADGEN_CTA_MARKERS = (
    "free estimate", "free quote", "free consultation", "free design consultation",
    "get a quote", "request a quote", "schedule a consultation",
    "book a consultation", "get your free",
)


def detect_ad_signals(html: str) -> dict:
    """Pure: read paid-marketing signals out of a page's HTML.

    Returns {meta_pixel, google_ads, paying_for_leads, directories,
    marketing_mature}. `paying_for_leads` names which PAY-PER-LEAD marketplaces
    are referenced — the competitor to displace, and the ADR-0012 qualifier.
    `directories` names free-profile platforms separately, because a Houzz
    profile proves presence, not spend. Never raises and never infers — a page
    that says nothing returns all-falsey rather than a guess.
    """
    signals = {"meta_pixel": False, "google_ads": False,
               "paying_for_leads": [], "directories": [],
               "marketing_mature": False}
    if not html or not isinstance(html, str):
        return signals

    lower = html.lower()
    signals["meta_pixel"] = (any(m in lower for m in _META_PIXEL_MARKERS)
                             or bool(_META_PIXEL_BEACON_RE.search(lower)))
    signals["google_ads"] = (any(h in lower for h in _GOOGLE_ADS_HOSTS)
                             or bool(_GOOGLE_ADS_RE.search(lower)))
    signals["paying_for_leads"] = sorted(
        name for name, rx in _PAY_PER_LEAD_RES.items() if rx.search(lower)
    )
    signals["directories"] = sorted(
        name for name, rx in _DIRECTORY_RES.items() if rx.search(lower)
    )
    signals["marketing_mature"] = any(c in lower for c in _LEADGEN_CTA_MARKERS)
    return signals


# Derived view over the stored facts — never persisted, per the
# single-source-of-truth rule (store facts, compute views). This is what turns
# a bag of booleans into a call order.
#   hot   — proven Meta advertiser AND proven lead buyer. The exact ICP:
#           "already paying for leads and unhappy" (ADR-0012). 2 of 9 on the
#           live 2026-07-25 sample.
#   warm  — one of the two, not both.
#   cold  — neither; no evidence of paid acquisition.
#   None  — never checked. Deliberately distinct from "cold".
def ad_signal_tier(signals: Optional[dict]) -> Optional[str]:
    if not signals or not isinstance(signals, dict):
        return None
    advertises = bool(signals.get("meta_pixel") or signals.get("google_ads"))
    buys_leads = bool(signals.get("paying_for_leads"))
    if advertises and buys_leads:
        return "hot"
    if advertises or buys_leads:
        return "warm"
    return "cold"


def ad_signals_json(html: str) -> str:
    """detect_ad_signals serialized for the leads.ad_signals column.

    Always returns JSON when a page was actually read, so "" keeps meaning
    "never checked" and {...all false} means "checked, found nothing" — the
    two are different facts and the column must not conflate them.
    """
    if not html:
        return ""
    try:
        return json.dumps(detect_ad_signals(html))
    except Exception as e:
        # Falling back to "" collapses this into "never checked", which is the
        # one conflation this function exists to prevent — so it must not be
        # silent. detect_ad_signals returns only bools and a list[str], so
        # reaching here means something genuinely unexpected.
        logger.warning(f"[AD-SIGNALS] Serialization failed, recording as unchecked: {e}")
        return ""


async def _fetch_page(url: str) -> Optional[Dict[str, str]]:
    """
    Fetch a page and return {"html": ..., "markdown": ...}.
    BUG FIX: Returns a dict so callers can choose html (for BeautifulSoup) or markdown (for regex).
    """
    UA_POOL = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    ]

    _client = await _get_shared_client()

    for ua in UA_POOL[:2]:
        try:
            headers = {
                "User-Agent": ua,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Accept-Encoding": "gzip, deflate, br",
                "DNT": "1",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            }
            resp = await _client.get(url, headers=headers, timeout=12.0)

            if resp.status_code not in (200, 203):
                logger.debug(f"[FETCH] HTTP {resp.status_code} for {url}")
                continue

            html = resp.text
            lower = html.lower()

            if _is_blocked(lower):
                logger.info(f"[FETCH] Bot-wall detected for {url}, trying next UA...")
                continue

            if len(html) < 500:
                logger.debug(f"[FETCH] Response too small ({len(html)} chars) for {url}")
                continue

            return {"html": html, "markdown": ""}

        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.debug(f"[FETCH] HTTPX error for {url}: {e}")
            continue

    logger.info(f"[FETCH] Falling back to Firecrawl for {url}")
    try:
        scrape_data = await asyncio.get_running_loop().run_in_executor(
            _firecrawl_executor, _firecrawl_scrape, url
        )
        markdown = scrape_data.get("markdown", "")
        html = scrape_data.get("html", "")

        if not markdown and not html:
            return None
        if _is_blocked((html or markdown).lower()):
            return None

        return {"html": html, "markdown": markdown}

    except Exception as e:
        logger.warning(f"[FETCH] Firecrawl fallback failed for {url}: {e}")

    return None


def _is_blocked(html_lower: str) -> bool:
    """Is this response a bot-wall rather than the site?

    Hard signals decide on their own. Generic ones ("captcha") only count when
    the response is small enough to BE the challenge — on a full page they are
    almost always the site's own contact form. See _WEAK_BLOCK_SIGNALS.
    """
    if any(sig in html_lower for sig in _HARD_BLOCK_SIGNALS):
        return True
    if len(html_lower) <= _WEAK_BLOCK_MAX_CHARS:
        return any(sig in html_lower for sig in _WEAK_BLOCK_SIGNALS)
    return False


def _extract_emails(html: str) -> list:
    """Extract valid emails from HTML: checks JSON-LD, mailto links, raw text regex, and obfuscations."""
    if not html:
        return []

    found = set()
    soup = BeautifulSoup(html, "html.parser")

    # Single full-text extraction — reuse across all regex passes
    full_text = soup.get_text(separator=" ")
    entity_decoded_text = full_text.replace("&#64;", "@").replace("&#x40;", "@").replace("&commat;", "@")

    # 1. JSON-LD structured data
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            _walk_json_for_emails(data, found)
        except Exception:
            pass

    # 2. mailto: href
    for tag in soup.find_all("a", href=True):
        href = tag["href"].strip()
        if href.lower().startswith("mailto:"):
            email = href[7:].split("?")[0].strip()
            if email:
                found.add(email.lower())

    # 3. HTML entity decode pass on the decoded text
    for e in re.findall(EMAIL_REGEX, entity_decoded_text):
        found.add(e.lower())

    # 4. data-* attributes
    for tag in soup.find_all(True):
        for attr, val in tag.attrs.items():
            if isinstance(val, str) and "email" in attr.lower():
                matches = re.findall(EMAIL_REGEX, val)
                for m in matches:
                    found.add(m.lower())

    # 6. Obfuscated text patterns
    obf_patterns = [
        r'([a-zA-Z0-9._%+\-]+)\s*[\[\(]?\s*(?:at|AT)\s*[\]\)]?\s*([a-zA-Z0-9.\-]+)\s*[\[\(]?\s*(?:dot|DOT)\s*[\]\)]?\s*([a-zA-Z]{2,})',
        r'([a-zA-Z0-9._%+\-]+)\s+at\s+([a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})',
    ]
    for pat in obf_patterns:
        for m in re.finditer(pat, full_text, re.IGNORECASE):
            groups = m.groups()
            if len(groups) == 3:
                found.add(f"{groups[0]}@{groups[1]}.{groups[2]}".lower())
            elif len(groups) == 2:
                candidate = f"{groups[0]}@{groups[1]}".lower()
                if re.match(EMAIL_REGEX, candidate):
                    found.add(candidate)

    # 7. Reversed span trick
    for tag in soup.find_all(["span", "div"], attrs={"class": re.compile(r'email|contact|mail', re.I)}):
        inner = tag.get_text(separator="")
        reversed_text = inner[::-1]
        for e in re.findall(EMAIL_REGEX, reversed_text):
            found.add(e.lower())

    clean = [
        e for e in found
        if not any(j in e for j in JUNK_EMAIL_PATTERNS)
        and re.match(r'^[^@]+@[^@]+\.[a-z]{2,}$', e)
        and len(e) < 80
    ]

    return clean


def _walk_json_for_emails(obj: Any, found: set) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in ("email", "contactemail", "e-mail"):
                if isinstance(v, str) and "@" in v:
                    found.add(v.lower())
            else:
                _walk_json_for_emails(v, found)
    elif isinstance(obj, list):
        for item in obj:
            _walk_json_for_emails(item, found)


def _extract_owner_name(html: str) -> Optional[str]:
    """Multi-strategy owner/founder name extraction including JSON-LD and fixed DOM adjacency."""
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    # 1. JSON-LD / Schema.org
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            name = _walk_json_for_person(data)
            if name and name not in FALSE_POSITIVE_NAMES:
                return name
        except Exception:
            pass

    # 2. Meta tags
    for attr_name in ("author", "article:author", "og:author"):
        tag = soup.find("meta", attrs={"name": attr_name}) or soup.find("meta", attrs={"property": attr_name})
        if tag and tag.get("content"):
            val = tag["content"].strip()
            if _is_plausible_name(val):
                return val

    # 3. DOM adjacency scan — FIXED (capped to prevent CPU blocking)
    heading_tags = soup.find_all(["h1", "h2", "h3", "h4", "p", "span"], limit=300)
    for tag in heading_tags:
        direct_text = "".join(
            child for child in tag.children if isinstance(child, NavigableString)
        ).strip()

        if not _is_plausible_name(direct_text):
            continue

        context_parts = []
        sib = tag.find_next_sibling()
        if sib:
            context_parts.append(sib.get_text(separator=" ", strip=True).lower())
        parent_sib = tag.parent.find_next_sibling() if tag.parent else None
        if parent_sib:
            context_parts.append(parent_sib.get_text(separator=" ", strip=True).lower())
        nxt = tag.find_next()
        if nxt and nxt != sib:
            context_parts.append(nxt.get_text(separator=" ", strip=True).lower())

        combined_context = " ".join(context_parts)
        if any(kw in combined_context for kw in TITLE_KEYWORDS):
            name = direct_text.strip()
            if name not in FALSE_POSITIVE_NAMES and _is_plausible_name(name):
                logger.debug(f"[OWNER] DOM adjacency hit: {name}")
                return name
            # Skip false positives like "About Us" — keep scanning

        tag_lower = direct_text.lower()
        if any(kw in tag_lower for kw in TITLE_KEYWORDS):
            prev_sib = tag.find_previous_sibling()
            if prev_sib:
                prev_text = "".join(
                    c for c in prev_sib.children if isinstance(c, NavigableString)
                ).strip()
                if _is_plausible_name(prev_text) and prev_text not in FALSE_POSITIVE_NAMES:
                    logger.debug(f"[OWNER] Reverse DOM hit: {prev_text}")
                    return prev_text
        # END — do NOT fall through to Strategy 4 with garbage from TITLE_KEYWORD headings

    # 4. Full-text regex (case-insensitive)
    full_text = soup.get_text(separator=" ", strip=True)
    for pattern in OWNER_PATTERNS:
        for match in re.finditer(pattern, full_text, re.IGNORECASE):
            raw = match.group(1).strip()
            name = " ".join(w.capitalize() for w in raw.split())
            if _is_plausible_name(name) and name not in FALSE_POSITIVE_NAMES:
                logger.debug(f"[OWNER] Regex hit: {name}")
                return name

    # 5. About/Team section heuristic
    for section_id in ["about", "team", "our-team", "meet", "founder", "leadership"]:
        section = soup.find(id=re.compile(section_id, re.I)) or \
                  soup.find(class_=re.compile(section_id, re.I))
        if section:
            for heading in section.find_all(["h2", "h3", "h4", "strong", "b"]):
                text = heading.get_text(strip=True)
                if text not in FALSE_POSITIVE_NAMES and _is_plausible_name(text):
                    surrounding = heading.find_parent().get_text(separator=" ", strip=True).lower()
                    if any(kw in surrounding for kw in TITLE_KEYWORDS):
                        return text

    # 6. spaCy NER fallback — extract PERSON entities from visible text
    #    Only runs if all 5 strategies above failed. Gracefully degrades if spaCy
    #    or the en_core_web_sm model is not installed.
    try:
        import spacy
        try:
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            # Model not installed — skip silently
            logger.debug("[OWNER] spaCy model en_core_web_sm not installed, skipping NER")
            return None
        
        # Extract visible text (limit to ~50KB to keep NER fast)
        full_text = soup.get_text(separator=" ", strip=True)[:50000]
        if not full_text:
            return None
        
        doc = nlp(full_text)
        person_entities = [
            ent.text.strip()
            for ent in doc.ents
            if ent.label_ == "PERSON"
        ]
        
        for name in person_entities:
            if (
                _is_plausible_name(name)
                and name not in FALSE_POSITIVE_NAMES
                and name not in LOCATION_BLACKLIST
            ):
                # Verify the name appears near a title keyword in the source
                # (avoid false positives from customer testimonials, etc.)
                name_lower = name.lower()
                idx = full_text.lower().find(name_lower)
                if idx >= 0:
                    window = full_text[max(0, idx - 200):idx + len(name) + 200].lower()
                    if any(kw in window for kw in TITLE_KEYWORDS):
                        logger.debug(f"[OWNER] spaCy NER hit: {name}")
                        return name
        
        logger.debug(f"[OWNER] spaCy NER found {len(person_entities)} PERSON entities, none passed filters")
    except ImportError:
        logger.debug("[OWNER] spaCy not installed, skipping NER strategy")
    except Exception as e:
        logger.debug(f"[OWNER] spaCy NER error (non-fatal): {e}")

    return None


def _walk_json_for_person(obj: Any) -> Optional[str]:
    if isinstance(obj, dict):
        schema_type = obj.get("@type", "")

        if schema_type in ("Person", "Employee"):
            job = obj.get("jobTitle", "").lower()
            name = obj.get("name", "")
            if any(kw in job for kw in TITLE_KEYWORDS) and _is_plausible_name(name):
                return name.strip()

        for key in ("founder", "employee", "author", "member", "contactPoint", "makesOffer"):
            val = obj.get(key)
            if val:
                result = _walk_json_for_person(val)
                if result:
                    return result

        for v in obj.values():
            if isinstance(v, (dict, list)):
                result = _walk_json_for_person(v)
                if result:
                    return result

    elif isinstance(obj, list):
        for item in obj:
            result = _walk_json_for_person(item)
            if result:
                return result

    return None


def _is_plausible_name(text: str) -> bool:
    # Canonical check lives in lead_validator.is_plausible_person_name —
    # this copy was the WEAKEST of three ("Good People"/"We Proudly" passed
    # its 8-word stoplist, live 2026-07-20). Keeps only its local denylists.
    from app.skills.lead_validator import is_plausible_person_name
    if text in FALSE_POSITIVE_NAMES or text in LOCATION_BLACKLIST:
        return False
    return is_plausible_person_name(text)


async def _ddg_enrich_contact(biz_name: str, domain: str) -> Tuple[Optional[str], Optional[str]]:
    """Block-free snippet mining for owner name + email using Tavily (first choice) or Bing scraper, parsed via Gemini 2.0 LLM or regex fallback."""
    found_owner = None
    found_email = None

    queries = {
        "owner": [
            f'"{biz_name}" owner OR founder OR CEO',
            f'site:linkedin.com "{biz_name}" owner OR founder',
            f'"{biz_name}" president OR principal OR proprietor',
            f'"owner of" "{biz_name}"',
            f'site:bbb.org "{biz_name}" owner OR principal',
            f'site:manta.com "{biz_name}" owner',
        ],
        "email": [
            f'"{biz_name}" "@{domain}"',
            f'"{biz_name}" contact email "{domain}"',
            f'"{biz_name}" email OR contact',
            f'site:{domain} contact OR email',
        ],
    }

    tavily_key = os.getenv("TAVILY_API_KEY")
    results = {"owner": [], "email": []}

    # 🚀 Try Tavily First (If Key Present)
    if tavily_key:
        logger.info(f"[ENRICH] Using Tavily for contact enrichment of {biz_name}...")
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                owner_tasks = []
                email_tasks = []
                
                async def _fetch_tavily_owner(q):
                    payload = {"api_key": tavily_key, "query": q, "max_results": 3, "search_depth": "light"}
                    resp = await client.post("https://api.tavily.com/search", json=payload)
                    if resp.status_code == 200:
                        for res in resp.json().get("results", []):
                            results["owner"].append({
                                "title": res.get("title", ""),
                                "snippet": res.get("content", ""),
                            })
                            
                async def _fetch_tavily_email(q):
                    payload = {"api_key": tavily_key, "query": q, "max_results": 2, "search_depth": "light"}
                    resp = await client.post("https://api.tavily.com/search", json=payload)
                    if resp.status_code == 200:
                        for res in resp.json().get("results", []):
                            results["email"].append({
                                "title": res.get("title", ""),
                                "snippet": res.get("content", ""),
                            })
                            
                for q in queries["owner"][:2]:
                    owner_tasks.append(_fetch_tavily_owner(q))
                for q in queries["email"][:2]:
                    email_tasks.append(_fetch_tavily_email(q))
                    
                await asyncio.gather(*(owner_tasks + email_tasks), return_exceptions=True)
        except Exception as e:
            logger.warning(f"[ENRICH] Tavily contact search failed: {e}")

    # 🌐 Fallback to Direct Bing & DuckDuckGo Scrapers (100% Free, Block-proof)
    if not results["owner"] and not results["email"]:
        logger.info(f"[ENRICH] Using free block-proof search scrapers for {biz_name}...")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        async def _fetch_ddg_and_bing(client, query, category):
            # DDG Search
            try:
                ddg_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote_plus(query)}"
                resp = await client.get(ddg_url)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    items = soup.select("div.result, div.web-result")
                    for item in items:
                        a_tag = item.select_one("a.result__a, a.result__url")
                        snippet_tag = item.select_one("a.result__snippet, div.result__snippet")
                        if a_tag:
                            results[category].append({
                                "title": a_tag.get_text(strip=True),
                                "snippet": snippet_tag.get_text(strip=True) if snippet_tag else "",
                            })
            except Exception as e:
                logger.debug(f"[ENRICH] DDG {category} search error: {e}")

            # Bing Search
            try:
                search_url = f"https://www.bing.com/search?q={urllib.parse.quote_plus(query)}"
                resp = await client.get(search_url)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    items = soup.select("li.b_algo")
                    for item in items:
                        title_el = item.select_one("h2 a")
                        snippet_el = item.select_one("div.b_caption p, p")
                        results[category].append({
                            "title": title_el.get_text(strip=True) if title_el else "",
                            "snippet": snippet_el.get_text(strip=True) if snippet_el else "",
                        })
            except Exception as e:
                logger.debug(f"[ENRICH] Bing {category} search error: {e}")

        try:
            async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=5.0) as client:
                tasks = []
                for q in queries["owner"][:2]:
                    tasks.append(_fetch_ddg_and_bing(client, q, "owner"))
                for q in queries["email"][:2]:
                    tasks.append(_fetch_ddg_and_bing(client, q, "email"))
                
                await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            logger.warning(f"[ENRICH] Direct search scrapers failed: {e}")

    # 🤖 1. HAWK AI LLM Extraction (Super Accurate, Free Gemini-2.0-flash-lite)
    if results["owner"] or results["email"]:
        logger.info(f"[ENRICH] Running Hawk AI LLM parsing on search snippets for {biz_name}...")
        combined_snippets = []
        for i, r in enumerate(results["owner"] + results["email"], 1):
            combined_snippets.append(
                f"Result {i}:\nTitle: {r.get('title')}\nSnippet: {r.get('snippet')}\n"
            )
        
        snippets_text = "\n".join(combined_snippets)
        
        system_prompt = (
            "You are 'Hawk', the B2B lead enrichment subagent.\n"
            "Your task is to analyze the provided search engine results for a local business and extract:\n"
            "1. The full name of the owner, founder, CEO, president, or top executive (2-3 words, properly capitalized, e.g., 'John Doe'). Avoid false positives.\n"
            "2. The primary corporate or personal B2B contact email address.\n\n"
            "Return the result ONLY as a valid, flat JSON object with these EXACT keys: 'owner', 'email'. "
            "Do not include any other text, reasoning, markdown codeblocks, or extra keys. "
            "If a field is not found, set its value to null."
        )
        
        user_prompt = f"Business Name: {biz_name}\nDomain: {domain}\n\nSearch Results:\n{snippets_text}"
        
        try:
            ai = await _get_ai_client_async()
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            response = await ai.chat(messages, role="hawk", temperature=0.1, max_tokens=150)
            content = response.content or ""
            
            # Robust JSON extraction from brackets
            start_idx = content.find("{")
            end_idx = content.rfind("}")
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx:end_idx+1]
                try:
                    # Clean potential trailing commas
                    json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
                    data = json.loads(json_str)
                except Exception:
                    data = {}
            else:
                data = {}
            
            extracted_owner = data.get("owner")
            extracted_email = data.get("email")
            
            if extracted_owner and len(extracted_owner) > 3 and _is_plausible_name(extracted_owner):
                found_owner = extracted_owner
                logger.info(f"[HAWK AI ENRICH] Owner extracted via LLM: {found_owner}")
                
            if extracted_email and "@" in extracted_email:
                if not any(j in extracted_email.lower() for j in JUNK_EMAIL_PATTERNS):
                    found_email = extracted_email
                    logger.info(f"[HAWK AI ENRICH] Email extracted via LLM: {_mask_email(found_email)}")
                    
        except Exception as e:
            logger.warning(f"[HAWK AI ENRICH] LLM snippet parsing failed: {e}")

    # 📝 2. Legacy Regex Fallback (Only if LLM didn't extract one of the fields)
    if not found_owner:
        for r in results["owner"]:
            text_to_check = " ".join(filter(None, [r.get("title", ""), r.get("snippet", "")]))

            for pattern in OWNER_PATTERNS:
                m = re.search(pattern, text_to_check, re.IGNORECASE)
                if m:
                    raw = m.group(1).strip()
                    name = " ".join(w.capitalize() for w in raw.split())
                    if _is_plausible_name(name) and name not in FALSE_POSITIVE_NAMES:
                        found_owner = name
                        logger.info(f"[ENRICH Fallback] Owner via regex: {found_owner}")
                        break

            if not found_owner:
                title_field = r.get("title", "")
                for sep in ["|", "–", "-", "·"]:
                    if sep in title_field:
                        parts = [p.strip() for p in title_field.split(sep)]
                        for i, part in enumerate(parts):
                            if any(kw in part.lower() for kw in TITLE_KEYWORDS):
                                for j in [i - 1, i + 1]:
                                    if 0 <= j < len(parts):
                                        candidate = parts[j]
                                        if _is_plausible_name(candidate):
                                            found_owner = candidate
                                            logger.info(f"[ENRICH Fallback] Owner via title split: {found_owner}")
                                            break
                            if found_owner:
                                break
                    if found_owner:
                        break

            if found_owner:
                break

    if not found_email:
        for r in results["email"]:
            text_to_check = " ".join(filter(None, [r.get("title", ""), r.get("snippet", "")]))
            emails = [e for e in re.findall(EMAIL_REGEX, text_to_check)
                      if not any(j in e.lower() for j in JUNK_EMAIL_PATTERNS)]

            domain_match = next((e for e in emails if domain in e.lower()), None)
            if domain_match:
                found_email = domain_match
                logger.info(f"[ENRICH Fallback] Validated email: {_mask_email(found_email)}")
                break
            elif emails:
                found_email = emails[0]
                logger.info(f"[ENRICH Fallback] Fallback email: {_mask_email(found_email)}")
                break

    return found_owner, found_email


async def _ai_extract_contacts(text: str, biz_name: str) -> Dict[str, Optional[str]]:
    """
    Leverages our 100% free UnifiedAIClient (Gemini/Groq) to intelligently read crawled page text
    and extract: owner/CEO/founder name, corporate email, and phone number.
    Returns: {"owner": ..., "email": ..., "phone": ...}
    """
    if not text or len(text) < 100:
        return {}

    # Strip HTML tags if any to reduce token usage and save bandwidth
    soup = BeautifulSoup(text, "html.parser")
    clean_text = soup.get_text(separator=" ", strip=True)

    # Truncate text to 8000 characters to keep it snappy and light on tokens
    clean_text = clean_text[:8000]

    system_prompt = (
        "You are 'Hawk', the B2B Lead Hunter subagent. "
        "Your task is to analyze the text of a local business website and extract the contact information of the key decision-makers.\n"
        "Specifically, identify:\n"
        "1. The business owner, CEO, founder, president, or managing director's full name (2-3 words, properly capitalized, e.g., 'John Doe'). Avoid false positives like generic roles.\n"
        "2. The primary corporate or contact email address.\n"
        "3. The primary business phone number.\n\n"
        "Return the result ONLY as a valid, flat JSON object with these EXACT keys: 'owner', 'email', 'phone'. "
        "Do not include any other text, reasoning, markdown codeblocks, or extra keys. "
        "If a field is not found, set its value to null."
    )

    user_prompt = f"Business Name: {biz_name}\n\nWebsite Content:\n{clean_text}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        ai = await _get_ai_client_async()
        response = await ai.chat(messages, role="hawk", temperature=0.1, max_tokens=200)
        content = response.content or ""
        
        # Robust JSON extraction from brackets
        start_idx = content.find("{")
        end_idx = content.rfind("}")
        if start_idx != -1 and end_idx != -1:
            json_str = content[start_idx:end_idx+1]
            try:
                # Clean potential trailing commas
                json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
                data = json.loads(json_str)
            except Exception:
                data = {}
        else:
            data = {}

        return {
            "owner": data.get("owner") if data.get("owner") and len(data.get("owner")) > 3 else None,
            "email": data.get("email") if data.get("email") and "@" in data.get("email") else None,
            "phone": data.get("phone") if data.get("phone") else None
        }
    except Exception as e:
        logger.warning(f"[HAWK AI] LLM extraction failed: {e}")
        return {}


ENRICH_TOTAL_TIMEOUT = 25.0  # Hard ceiling below Render's 30s kill

# TODO(double-enrichment): worker.py's run_lead_hunt_slow_lane() calls
# find_leads() (app/skills/lead_gen_v3.py :: find_leads_v3), which already
# runs its own full enrich_lead_4step() per lead, THEN calls enrich_lead_lite
# here on the same lead. Every per-field step below is individually guarded
# (`if not lead.get(...)`) so already-populated fields aren't re-derived, and
# Step 2's website crawl now short-circuits entirely when owner+email+phone
# are all already set (see the guard above). That closes the unconditional
# duplicate-work path. What's intentionally NOT done here: a true single-pass
# merge of enrich_lead_4step + enrich_lead_lite into one function/module.
# That's a bigger, riskier refactor — the two pipelines have different data
# shapes (dict-in/dict-out vs. mutate-in-place) and enrich_lead_lite has
# Yelp/Hunter.io/Apollo.io/LinkedIn-title logic enrich_lead_4step doesn't
# have at all — so merging them for real needs its own careful pass rather
# than a guess made alongside the owner_finder integration. Tracked here per
# vault/20-ops/sessions/2026-07-04-lead-engine-research.md Job 1 finding 6.
async def enrich_lead_lite(lead: Dict[str, Any]) -> Dict[str, Any]:
    url = lead.get("url")
    if not url or not url.startswith("http"):
        return lead
    try:
        return await asyncio.wait_for(_enrich_lead_lite_inner(lead), timeout=ENRICH_TOTAL_TIMEOUT)
    except asyncio.TimeoutError:
        logger.warning(f"[ENRICH] Hard timeout hit for {lead.get('business')}. Returning partial data.")
        return lead

async def _enrich_lead_lite_inner(lead: Dict[str, Any]) -> Dict[str, Any]:
    url = lead.get("url")
    if not url or not url.startswith("http"):
        return lead

    biz_name = lead.get("business", "Unknown")
    domain = _get_domain(lead.get("website") or lead.get("url") or "")
    observed_emails: list = []  # every email seen at this domain — used for pattern learning
    logger.info(f"[ENRICH] ═══ Starting enrichment for: {biz_name} ═══")

    real_website = lead.get("website") or None

    # ─── STEP 1: Yelp Page Scrape ─────────────────────────────
    if "yelp.com/biz/" in url:
        if lead.get("phone") and lead.get("email") and real_website:
            logger.info("[ENRICH] Lead already fully enriched. Skipping Yelp scrape.")
        else:
            logger.info(f"[ENRICH] Step 1: Scraping Yelp page for contact info...")
            scrape_data = await asyncio.get_running_loop().run_in_executor(_firecrawl_executor, _firecrawl_scrape, url)
            markdown = scrape_data.get("markdown", "")
            html = scrape_data.get("html", "")

            if markdown:
                logger.info(f"[TELEMETRY] Firecrawl returned {len(markdown)} chars")

                if not lead.get("phone"):
                    phones = _extract_phones(markdown)
                    if phones:
                        normalized = _normalize_phone_to_e164(phones[0])
                        if normalized:
                            lead["phone"] = normalized
                            lead["phone_source"] = "yelp"
                            logger.info(f"[ENRICH] → Phone from Yelp: {_mask_phone(lead['phone'])}")

                # Extract website using dual HTML + Markdown parser
                if not real_website:
                    if html:
                        real_website = _extract_website_from_yelp(html)
                    if not real_website and markdown:
                        real_website = _extract_website_from_markdown(markdown)
                    if real_website:
                        lead["website"] = real_website
                        domain = _get_domain(real_website)
                        logger.info(f"[ENRICH] → Website from Yelp: {real_website}")

                addr_match = re.search(
                    r'\d+\s+[A-Za-z\s]+(?:St|Ave|Blvd|Dr|Rd|Way|Ln|Ct|Pl|Pkwy)[^,]*,\s*[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5}',
                    markdown
                )
                if addr_match:
                    lead["notes"] = (lead.get("notes", "") + f" | Address: {addr_match.group(0)}").strip(" |")
            else:
                logger.warning("[ENRICH] Firecrawl returned nothing for Yelp page")
    else:
        real_website = url
        if not lead.get("website"):
            lead["website"] = url

    # ─── STEP 2: Website Crawl ────────────────────────────────
    # Guard mirrors Step 1's: find_leads_v3 already ran its own 6-strategy
    # enrichment (app/skills/lead_gen_v3.py :: enrich_lead_4step) before this
    # function is ever called from worker.py, so a lead can already be fully
    # populated here — re-crawling would be a second full page-fetch pass for
    # zero new yield. See vault/20-ops/sessions/2026-07-04-lead-engine-research.md
    # Job 1 finding 6 (the "double-enrichment" issue) and TODO below.
    if real_website and "yelp.com" not in real_website and not (lead.get("owner") and lead.get("email") and lead.get("phone")):
        logger.info(f"[ENRICH] Step 2: Crawling business website: {real_website}")

        pages_to_crawl = [real_website]
        
        # Intelligently discover team and contact pages from the homepage
        homepage_data = await _fetch_page(real_website)
        if homepage_data and homepage_data.get("html"):
            # Zero extra requests: the homepage HTML is already in hand.
            if not lead.get("ad_signals"):
                lead["ad_signals"] = ad_signals_json(homepage_data["html"])
            soup = BeautifulSoup(homepage_data["html"], "html.parser")
            domain_part = _get_domain(real_website)
            discovered_paths = set()
            
            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"].strip()
                if not href or href.startswith(("#", "javascript:", "mailto:")):
                    # Extract phone from tel: links before skipping
                    if href and href.lower().startswith("tel:"):
                        raw_phone = href[4:].split("?")[0].strip()
                        if raw_phone and not lead.get("phone"):
                            normalized = _normalize_phone_to_e164(raw_phone)
                            if normalized:
                                lead["phone"] = normalized
                                lead["phone_source"] = "website"
                                logger.info(f"[ENRICH] → Phone from tel: link on homepage: {_mask_phone(lead['phone'])}")
                    continue
                
                # Resolve relative links
                resolved_url = urllib.parse.urljoin(real_website, href)
                resolved_domain = _get_domain(resolved_url)
                
                # Ensure it belongs to the same business domain
                if resolved_domain != domain_part:
                    continue
                    
                path_lower = resolved_url.lower()
                # Check for B2B contact page keywords
                keywords = ["about", "team", "staff", "meet", "leader", "people", "management", "contact", "profile"]
                if any(kw in path_lower for kw in keywords):
                    discovered_paths.add(resolved_url)
            
            # Sort paths to prioritize 'team' and 'leadership'
            prioritized_paths = sorted(
                list(discovered_paths),
                key=lambda u: any(k in u.lower() for k in ["team", "leader", "staff", "people"]),
                reverse=True
            )
            
            # Add discovered pages to crawl list (top-priority team/about pages).
            pages_to_crawl.extend(prioritized_paths[:4])
            logger.info(f"[CRAWLER] Discovered B2B pages to crawl: {pages_to_crawl}")
        else:
            # Fallback to hardcoded list if homepage fetch failed
            for path in ["/contact", "/contact-us", "/about", "/about-us", "/team", "/our-team"]:
                pages_to_crawl.append(real_website.rstrip("/") + path)

        # Deduplicate to prevent double-crawling the same pages
        pages_to_crawl = list(dict.fromkeys(pages_to_crawl))

        # Perform high-performance concurrent page crawl using asyncio.gather with a semaphore
        async def _fetch_page_guarded(u):
            async with _crawl_semaphore:
                return await _fetch_page(u)

        crawl_tasks = [_fetch_page_guarded(u) for u in pages_to_crawl]
        pages_results = await asyncio.gather(*crawl_tasks, return_exceptions=True)

        _ai_text_parts: list = []  # accumulate page text for ONE AI pass after the loop
        for page_url, page_data in zip(pages_to_crawl, pages_results):
            if isinstance(page_data, Exception) or not page_data:
                continue

            html = page_data.get("html", "")
            markdown_fallback = page_data.get("markdown", "")
            content_for_extraction = html or markdown_fallback

            # Special BBB.org Profile Extractor (dot-anchored host check so a
            # URL merely containing "bbb.org" elsewhere can't select this parser)
            _page_host = urllib.parse.urlparse(page_url).netloc.lower()
            if _page_host == "bbb.org" or _page_host.endswith(".bbb.org"):
                soup = BeautifulSoup(content_for_extraction, "html.parser")
                if not lead.get("owner"):
                    for management_header in soup.find_all(text=re.compile(r'Business Management|Key People', re.I)):
                        parent = management_header.parent
                        found_owner = False
                        for _ in range(4):
                            if not parent:
                                break
                            text_content = parent.get_text(separator=" ", strip=True)
                            names = re.findall(r'([A-Z][a-zA-Z\'-]+\s+[A-Z][a-zA-Z\'-]+)', text_content)
                            for name in names:
                                if name not in ['Business Management', 'Key People', 'About Us', 'Contact Us'] and _is_plausible_name(name):
                                    lead["owner"] = name
                                    logger.info(f"[BBB] Extracted Owner from BBB Profile: {name}")
                                    found_owner = True
                                    break
                            if found_owner:
                                break
                            parent = parent.parent
                            
                if not lead.get("phone"):
                    phones = _extract_phones(content_for_extraction)
                    if phones:
                        normalized_phone = _normalize_phone_to_e164(phones[0])
                        if normalized_phone:
                            lead["phone"] = normalized_phone
                            lead["phone_source"] = "bbb"
                            logger.info(f"[BBB] Phone from BBB: {_mask_phone(lead['phone'])}")
                continue

            page_emails = _extract_emails(content_for_extraction)
            observed_emails.extend(page_emails)
            if not lead.get("email"):
                best_email = _score_and_select_email(page_emails, domain)
                if best_email:
                    lead["email"] = best_email
                    lead["email_status"] = "found"
                    lead["email_source"] = "website"
                    logger.info(f"[ENRICH] → Email from {page_url}: {_mask_email(lead['email'])}")

            if not lead.get("phone"):
                phones = _extract_phones(content_for_extraction)
                if phones:
                    normalized_phone = _normalize_phone_to_e164(phones[0])
                    if normalized_phone:
                        lead["phone"] = normalized_phone
                        lead["phone_source"] = "website"
                        logger.info(f"[ENRICH] → Phone from {page_url}: {_mask_phone(lead['phone'])}")

            if not lead.get("owner"):
                owner = _extract_owner_name(content_for_extraction)
                if owner and _is_plausible_name(owner):
                    lead["owner"] = owner
                    logger.info(f"[ENRICH] → Owner from {page_url}: {lead['owner']}")

            # Accumulate this page's text for ONE AI extraction pass after the
            # loop. The old code ran a Groq call per crawled page HERE — 5-11
            # sequential calls — which blew the 25s enrich ceiling and returned
            # nothing. One call over the combined text is faster and gives the
            # model more context.
            if content_for_extraction:
                _ai_text_parts.append(content_for_extraction[:6000])

            if lead.get("email") and lead.get("phone") and lead.get("owner"):
                break

        # ─── Single AI extraction pass over all crawled text (one Groq call) ──
        if (not lead.get("owner") or not lead.get("email")) and _ai_text_parts:
            combined = "\n\n".join(_ai_text_parts)[:12000]
            logger.info(f"[ENRICH] Hawk AI: one extraction pass over {len(_ai_text_parts)} page(s)...")
            ai_contacts = await _ai_extract_contacts(combined, biz_name)
            if ai_contacts.get("owner") and not lead.get("owner") and _is_plausible_name(ai_contacts["owner"]):
                lead["owner"] = ai_contacts["owner"]
                logger.info(f"[HAWK AI] → Owner: {lead['owner']}")
            if ai_contacts.get("email") and not lead.get("email"):
                lead["email"] = ai_contacts["email"]
                lead["email_status"] = lead.get("email_status") or "found"
                lead["email_source"] = lead.get("email_source") or "ai_extract"
                logger.info(f"[HAWK AI] → Email: {_mask_email(lead['email'])}")
            if ai_contacts.get("phone") and not lead.get("phone"):
                _norm = _normalize_phone_to_e164(ai_contacts["phone"])
                if _norm:
                    lead["phone"] = _norm
                    lead["phone_source"] = "ai_extract"
    else:
        logger.info("[ENRICH] Step 2: No real website found. Skipping website crawl.")

    # ─── STEP 3: Hunter.io ────────────────────────────────────
    hunter_key = os.getenv("HUNTER_API_KEY")
    domain = _get_domain(real_website or url)

    if hunter_key and domain and "yelp.com" not in domain and not lead.get("email"):
        logger.info(f"[ENRICH] Step 3: Hunter.io lookup for {domain}...")
        try:
            client = await _get_shared_client()
            resp = await client.get(
                f"https://api.hunter.io/v2/domain-search?domain={domain}&api_key={hunter_key}",
                timeout=10.0
            )
            if resp.status_code == 200:
                data = resp.json().get("data", {})
                emails = data.get("emails", [])
                if emails:
                    lead["email"] = emails[0].get("value")
                    lead["email_source"] = "hunter"
                    lead["email_status"] = "verified" if emails[0].get("verification", {}).get("result") == "deliverable" else "found"
                    logger.info(f"[ENRICH] → Email from Hunter: {_mask_email(lead['email'])}")
                    
                    if not lead.get("owner") and emails[0].get("first_name"):
                        fn = emails[0].get("first_name")
                        ln = emails[0].get("last_name") or ""
                        lead["owner"] = f"{fn} {ln}".strip()
                        logger.info(f"[ENRICH] → Owner from Hunter: {lead['owner']}")
        except Exception as e:
            logger.warning(f"[ENRICH] Hunter lookup failed: {e}")

    # ─── STEP 4: Apollo.io ────────────────────────────────────
    apollo_key = os.getenv("APOLLO_API_KEY")
    if apollo_key and domain and "yelp.com" not in domain and (not lead.get("owner") or not lead.get("email")):
        logger.info(f"[ENRICH] Step 4: Apollo.io lookup for {domain}...")
        try:
            headers = {
                "Cache-Control": "no-cache",
                "Content-Type": "application/json",
                "X-Api-Key": apollo_key
            }
            payload = {
                "q_organization_domains": domain,
                "q_organization_domains_list": [domain],
                "person_titles": ["owner", "founder", "ceo", "president", "partner", "principal", "managing director", "director"],
                "page": 1,
                "per_page": 5
            }
            client = await _get_shared_client()
            resp = await client.post("https://api.apollo.io/v1/mixed_people/api_search", json=payload, headers=headers, timeout=10.0)
            if resp.status_code == 200:
                people = resp.json().get("people", [])
                if people:
                    # Find first person with a non-empty email
                    p = next((person for person in people if person.get("email")), people[0])
                    found_fields = []
                    if not lead.get("owner") and p.get("name"):
                        lead["owner"] = p.get("name")
                        logger.info(f"[ENRICH] → Owner from Apollo: {lead['owner']}")
                        found_fields.append("owner")
                    if not lead.get("email") and p.get("email"):
                        lead["email"] = p.get("email")
                        lead["email_source"] = "apollo"
                        lead["email_status"] = "verified"  # Apollo emails are pre-verified B2B data
                        logger.info(f"[ENRICH] → Email from Apollo: {_mask_email(lead['email'])}")
                        found_fields.append("email")
                    if not lead.get("phone") and p.get("phone_numbers"):
                        lead["phone"] = _normalize_phone_to_e164(p.get("phone_numbers")[0].get("raw_number"))
                        lead["phone_source"] = "apollo"
                        logger.info(f"[ENRICH] → Phone from Apollo: {_mask_phone(lead['phone'])}")
                        found_fields.append("phone")
                    if found_fields:
                        log_skill_note(
                            "apollo_enrichment",
                            f"Apollo lookup added {', '.join(found_fields)} for {biz_name or domain}.",
                            category="lead_enrichment"
                        )
                else:
                    logger.warning(f"[ENRICH] Apollo API returned no matches for {domain}")
                    log_skill_note(
                        "apollo_enrichment",
                        f"Apollo returned no matches for {biz_name or domain}, domain={domain}.",
                        category="lead_enrichment"
                    )
            else:
                logger.warning(f"[ENRICH] Apollo API returned status {resp.status_code}: {resp.text[:200]}")
                log_skill_note(
                    "apollo_enrichment",
                    f"Apollo status {resp.status_code} for {biz_name or domain}: {resp.text[:200]}",
                    category="lead_enrichment"
                )
        except Exception as e:
            logger.warning(f"[ENRICH] Apollo failed: {e}")

    # ─── STEP 4.5: Free DuckDuckGo Snippet Search ─────────────
    if (not lead.get("owner") or not lead.get("email")) and domain and "yelp.com" not in domain:
        logger.info(f"[ENRICH] Step 4.5: DDG enrichment for {biz_name}...")
        ddg_owner, ddg_email = await _ddg_enrich_contact(biz_name, domain)
        if ddg_owner and not lead.get("owner"):
            lead["owner"] = ddg_owner
            log_skill_note(
                "ddg_enrichment",
                f"DDG enrichment found owner for {biz_name or domain}: {ddg_owner}.",
                category="lead_enrichment"
            )
        if ddg_email and not lead.get("email"):
            lead["email"] = ddg_email
            lead["email_status"] = "found"
            lead["email_source"] = "ddg"
            log_skill_note(
                "ddg_enrichment",
                f"DDG enrichment found email for {biz_name or domain}: {ddg_email}.",
                category="lead_enrichment"
            )

    # ─── STEP 4.7: Free-Tier Email Finders (Tomba → Prospeo) ──
    # Name+domain lookup against the finders' own verified indexes — catches
    # owner emails published elsewhere (directories, partner sites) that the
    # business's own site never lists. Both keys optional; quotas rationed
    # inside email_finder (25/mo Tomba, 75/mo Prospeo, never both per lead).
    if not lead.get("email") and lead.get("owner") and domain and "yelp.com" not in domain:
        try:
            from app.skills.email_finder import find_owner_email
            hit = await find_owner_email(lead["owner"], domain)
            if hit.get("email"):
                lead["email"] = hit["email"]
                lead["email_status"] = hit.get("status") or "found"
                lead["email_source"] = hit.get("source") or "email_finder"
                logger.info(f"[ENRICH] → Email from {hit.get('source')}: {_mask_email(lead['email'])}")
                log_skill_note(
                    "email_finder",
                    f"{hit.get('source', 'finder')} found owner email for {biz_name or domain}.",
                    category="lead_enrichment"
                )
        except Exception as e:
            logger.debug(f"[ENRICH] email finder step skipped: {e}")

    # ─── STEP 5: Email Guess (Last Resort) ────────────────────
    # Pattern-learned, ranked guesses, now Verifalia-checked when creds are
    # set (HTTP-only — Render blocks SMTP, and the MX gate below can't see
    # catch-all domains or dead mailboxes). A Deliverable guess is upgraded
    # to email_status='verified'; if every candidate hard-bounces the guess
    # is dropped entirely. No Verifalia → prior behavior ('guessed').
    if not lead.get("email") and lead.get("owner") and domain and "yelp.com" not in domain:
        if not await _verify_mx(domain):
            logger.info(f"[ENRICH] → Skipping email guess — domain {domain} has no MX records")
        else:
            guesses = _guess_emails_ranked(lead["owner"], domain, observed_emails)
            if guesses:
                chosen, status = guesses[0], "guessed"
                try:
                    from app.skills.email_finder import select_best_guess
                    chosen, status = await select_best_guess(guesses)
                except Exception as e:
                    logger.debug(f"[ENRICH] guess verification skipped: {e}")
                if chosen:
                    lead["email"] = chosen
                    lead["email_status"] = status
                    lead["email_source"] = "pattern_guess"
                    alt = ", ".join(g for g in guesses[1:4] if g != chosen)
                    lead["notes"] = (lead.get("notes", "") + f" | Email {status} (alternates: {alt})").strip(" |")
                    logger.info(f"[ENRICH] → {status.capitalize()} email: {_mask_email(lead['email'])} (MX ok)")
                else:
                    logger.info(f"[ENRICH] → All guessed emails for {domain} undeliverable per Verifalia — none kept")

    # ─── STEP 6: LinkedIn Title Enrichment ────────────────────
    # Free DDG search + public profile scrape. Adds the owner's title and
    # LinkedIn URL for personalized icebreakers and call prep.
    if lead.get("owner") and not lead.get("owner_title"):
        try:
            from app.skills.lead_enrichment import enrich_with_linkedin
            li = await asyncio.wait_for(
                enrich_with_linkedin(biz_name, lead["owner"], domain or ""),
                timeout=8.0,
            )
            if li.get("linkedin_url"):
                lead["linkedin_url"] = li["linkedin_url"]
            if li.get("title"):
                lead["owner_title"] = li["title"]
                logger.info(f"[ENRICH] → LinkedIn title: {lead['owner_title']}")
        except asyncio.TimeoutError:
            logger.debug("[ENRICH] LinkedIn enrichment timed out (non-fatal)")
        except Exception as e:
            logger.debug(f"[ENRICH] LinkedIn enrichment skipped: {e}")

    # Final Phone Normalization Guardrail
    if lead.get("phone"):
        lead["phone"] = _normalize_phone_to_e164(lead["phone"])

    if lead.get("email") and not lead.get("email_status"):
        lead["email_status"] = "found"
    if lead.get("email") and not lead.get("email_source"):
        lead["email_source"] = "enrichment"
    if lead.get("phone") and not lead.get("phone_source"):
        lead["phone_source"] = "enrichment"

    logger.info(
        f"[ENRICH] ═══ Done: {biz_name} | "
        f"Owner: {lead.get('owner', '—')} | "
        f"Phone: {_mask_phone(lead.get('phone', ''))} | "
        f"Email: {_mask_email(lead.get('email', ''))} | "
        f"Website: {lead.get('website', '—')} ═══"
    )
    return lead


def _extract_phones(text: str) -> list:
    """Extract phone numbers using phonenumbers library (primary) + regex fallback."""
    if not text:
        return []
    
    phones = []
    
    # 1. Extract tel: links if text contains HTML
    if "<a " in text or "href=" in text:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(text, "html.parser")
            for tag in soup.find_all("a", href=True):
                href = tag["href"].strip()
                if href.lower().startswith("tel:"):
                    raw = href[4:].split("?")[0].strip()
                    digits = re.sub(r'\D', '', raw)
                    if len(digits) >= 10:
                        phones.append(raw)
        except Exception:
            pass
    
    # 2. phonenumbers.PhoneNumberMatcher (primary — proper validation)
    try:
        import phonenumbers
        for match in phonenumbers.PhoneNumberMatcher(text, "US"):
            e164 = phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.E164)
            if e164 not in phones:
                phones.append(e164)
        if phones:
            logger.debug(f"[PHONE] PhoneNumberMatcher found: {phones}")
            return phones
    except Exception:
        pass  # Fall through to regex
    
    # 3. Extended regex (international, extensions) — fallback
    for m in re.findall(PHONE_REGEX_EXTENDED, text, re.IGNORECASE):
        if m not in phones:
            phones.append(m)
    
    # 4. Basic regex for anything missed
    for m in re.findall(PHONE_REGEX, text):
        if m not in phones:
            phones.append(m)
    
    return phones


CATCHALL_EMAIL_PREFIXES = frozenset({
    'info', 'contact', 'hello', 'support', 'noreply', 'no-reply', 'admin',
    'webmaster', 'sales', 'marketing', 'team', 'office', 'mail',
})


def _guess_emails_ranked(owner: str, domain: str, observed_emails: list) -> list:
    """Rank email guesses for owner@domain.

    If any observed email at this domain matches a known naming pattern,
    apply that same pattern to the owner's name first — businesses almost
    always use one consistent format. Otherwise fall back to frequency-ranked
    common patterns (first@, first.last@, flast@, firstlast@).
    """
    parts = [p for p in re.sub(r"[^a-z\s'-]", "", owner.lower()).split() if p]
    if len(parts) < 2:
        return []
    first, last = parts[0], parts[-1]

    patterns = {
        "first": f"{first}@{domain}",
        "first.last": f"{first}.{last}@{domain}",
        "flast": f"{first[0]}{last}@{domain}",
        "firstlast": f"{first}{last}@{domain}",
        "first_last": f"{first}_{last}@{domain}",
        "last": f"{last}@{domain}",
    }

    # Learn the domain's pattern from any observed same-domain email
    learned_order = []
    for e in observed_emails:
        el = e.lower()
        if not el.endswith(f"@{domain}"):
            continue
        local = el.split("@")[0]
        if local in CATCHALL_EMAIL_PREFIXES or any(j in el for j in JUNK_EMAIL_PATTERNS):
            continue
        if "." in local:
            learned_order.append("first.last")
        elif "_" in local:
            learned_order.append("first_last")
        elif len(local) <= 6:
            learned_order.append("first")
        else:
            learned_order.append("flast")

    order = learned_order + ["first", "first.last", "flast", "firstlast"]
    seen, ranked = set(), []
    for key in order:
        candidate = patterns.get(key)
        if candidate and candidate not in seen:
            seen.add(candidate)
            ranked.append(candidate)
    return ranked


def _validate_email_domain(email: str, business_domain: str) -> bool:
    email_domain = email.split('@')[-1].lower()
    return email_domain == business_domain or email_domain.endswith('.' + business_domain)


def _get_domain(url: str) -> Optional[str]:
    if not url:
        return None
    try:
        domain = url.split("//")[-1].split("/")[0].replace("www.", "").lower()
        if "." in domain and len(domain) > 3:
            return domain
    except Exception:
        pass
    return None


def _firecrawl_scrape(url: str) -> Dict[str, str]:
    try:
        from firecrawl import FirecrawlApp
        key = os.getenv("FIRECRAWL_API_KEY")
        if not key:
            return {"markdown": "", "html": ""}
        app = FirecrawlApp(api_key=key)
        result = app.scrape_url(url, params={'formats': ['markdown', 'html']})
        if isinstance(result, dict):
            return {
                "markdown": result.get("markdown", result.get("content", "")),
                "html": result.get("html", "")
            }
        return {"markdown": str(result), "html": ""}
    except Exception as e:
        logger.warning(f"[ENRICH] Firecrawl scrape failed for {url}: {e}")
        return {"markdown": "", "html": ""}


def _extract_website_from_yelp(html: str) -> Optional[str]:
    if not html:
        return None
    soup = BeautifulSoup(html, "html.parser")
    social = ["yelp.com", "facebook.com", "instagram.com", "twitter.com",
              "linkedin.com", "youtube.com", "tiktok.com", "google.com"]
    for a in soup.find_all('a', href=True):
        href = a['href']
        if '/biz_redir?url=' in href:
            try:
                parsed_qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                if 'url' not in parsed_qs:
                    continue
                target_url = parsed_qs['url'][0]
                parsed = urllib.parse.urlparse(target_url)
                if any(s in target_url.lower() for s in social):
                    continue
                if any(parsed.path.lower().endswith(ext) for ext in MEDIA_EXTENSIONS):
                    continue
                if any(cdn in parsed.netloc.lower() for cdn in CDN_PATTERNS):
                    continue
                if not parsed.scheme.startswith('http'):
                    continue
                return target_url
            except Exception:
                continue
    return None


def _extract_website_from_markdown(markdown: str) -> Optional[str]:
    if not markdown:
        return None
    links = re.findall(r'\[([^\]]+)\]\((https?://[^\)]+)\)', markdown)
    social = ["yelp.com", "facebook.com", "instagram.com", "twitter.com",
              "linkedin.com", "youtube.com", "tiktok.com", "google.com", "apple.com"]
    for text, href in links:
        href_lower = href.lower()
        if "/biz_redir" in href_lower:
            try:
                parsed_qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                if 'url' in parsed_qs:
                    target_url = parsed_qs['url'][0]
                    if not any(s in target_url.lower() for s in social):
                        return target_url
            except Exception:
                pass
        else:
            if not any(s in href_lower for s in social):
                parsed = urllib.parse.urlparse(href)
                if not any(parsed.path.lower().endswith(ext) for ext in MEDIA_EXTENSIONS):
                    if not any(cdn in parsed.netloc.lower() for cdn in CDN_PATTERNS):
                        return href
    return None
