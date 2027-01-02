"""Read a lead's form answers and rate it hot, warm or cold.

Deterministic and explainable on purpose: every rating carries the reasons a
client owner can read ("in your area · wants a kitchen remodel · starting
in 1–3 months · budget $40,000+"). No LLM decides who gets a call.

The rubric is 04-speed-to-lead-flow.md's handoff rule:
  HOT  = in the service area, a job the client does, starting within 3 months
         (the client's hot_window_days), budget at or above the client's floor
  WARM = in area and a wanted job, but start date or budget not given, or
         not the homeowner
Owner decision 2026-12-16: the hot window is 3 months, not 30 days, to match
the lead form's "1-3 months" answer.
  COLD = outside the area, not a job they do, under the floor, opted out, or
         starting later than 3 months (still wanted later, see starts_later)
The area comes from a ZIP or, on US Housing forms (where Meta bans ZIP
questions), from a named-area answer. An unclear one is WARM: a person checks.
An unclear job ("Something else") or homeowner answer is never HOT: a person asks.
"""
from __future__ import annotations

import re
from typing import Optional

LATER_PREFIX = "starting later than "
STARTS_LATER = LATER_PREFIX + "3 months"

# Job answers that don't say what the job is.
_OPEN_JOB_ANSWERS = {"other", "others", "something else", "not sure", "not listed", "not sure yet"}

# Our field -> common Instant Form keys. A client's `field_map` wins over these.
FIELD_ALIASES = {
    "full_name": ("full_name", "name"),
    "first_name": ("first_name",),
    "last_name": ("last_name",),
    "phone": ("phone_number", "phone", "mobile_number"),
    "email": ("email", "email_address"),
    "zip": ("zip_code", "zip", "post_code", "postal_code"),
    "service_area": ("service_area", "in_service_area", "where_is_the_project?"),
    "job_type": ("job_type", "project_type", "service", "what_do_you_need_help_with?",
                 "what_type_of_project_is_this?", "what_would_you_like_done?",
                 "what_are_you_planning?", "what_do_you_need?"),
    "timeline": ("timeline", "when_do_you_want_to_start?", "project_timeline",
                 "when_would_you_like_to_start?", "when_do_you_hope_to_start?",
                 "when_would_you_like_to_swim?", "when_do_you_want_it_done?"),
    "budget": ("budget", "project_budget", "what_is_your_budget?",
               "what_do_you_expect_the_project_to_cost?", "what_do_you_expect_it_to_cost?",
               "what_do_you_expect_the_whole_project_to_cost?"),
    "homeowner": ("homeowner", "are_you_the_homeowner?", "do_you_own_the_home?"),
}

HOT = "hot"
WARM = "warm"
COLD = "cold"


def _form_key(key) -> str:
    """"When would you like to start?" and "when_would_you_like_to_start" match."""
    return "_".join(str(key).lower().rstrip("?: ").split())


def pick(answers: dict, field: str, field_map: Optional[dict] = None) -> str:
    keys = []
    if field_map and field_map.get(field):
        keys.append(field_map[field])
    keys.extend(FIELD_ALIASES.get(field, ()))
    by_key = {_form_key(k): v for k, v in (answers or {}).items()}
    for k in keys:
        v = by_key.get(_form_key(k))
        if v not in (None, ""):
            return str(v).strip()
    if field == "budget":
        # "What do you expect the build to cost, not counting land?" and the like:
        # Meta makes the key from the question's words, so match how it starts.
        for k, v in by_key.items():
            if k.startswith("what_do_you_expect_") and "cost" in k and v not in (None, ""):
                return str(v).strip()
    return ""


def pick_service_area(answers: dict, field_map: Optional[dict] = None) -> str:
    """The named-area answer. Meta builds the key from the question's own words
    ("is_the_project_in_king_or_pierce_county?"), so match how it starts."""
    found = pick(answers, "service_area", field_map)
    if found:
        return found
    for k, v in (answers or {}).items():
        if re.match(r"(is_(the|your)_(project|home|job)|will_you_build)_in_", _form_key(k)) and v not in (None, ""):
            return str(v).strip()
    return ""


def service_area_status(raw: str, areas: list) -> Optional[bool]:
    """True = in the area, False = outside it, None = the answer doesn't say."""
    t = " ".join(re.sub(r"[^a-z' ]", " ", (raw or "").lower().replace("_", " ")).split())
    if not t or re.search(r"\b(not sure|unsure|don't know)\b", t):
        return None
    if re.match(r"(no|neither|none|other|another|outside|elsewhere|somewhere else)\b", t) \
            or re.search(r"\b(outside|not in)\b", t):
        return False
    if re.match(r"yes\b", t) or any(re.search(rf"\b{re.escape(a)}\b", t) for a in areas if a):
        return True
    return None


def normalize_phone(raw: str) -> str:
    """US numbers to +1XXXXXXXXXX; anything else kept as digits with its +."""
    s = (raw or "").strip()
    digits = re.sub(r"\D", "", s)
    if len(digits) == 10:
        return "+1" + digits
    if len(digits) == 11 and digits.startswith("1"):
        return "+" + digits
    return ("+" + digits) if (s.startswith("+") and digits) else digits


def normalize_zip(raw: str) -> str:
    m = re.search(r"\b(\d{5})(?:-\d{4})?\b", raw or "")
    return m.group(1) if m else ""


def timeline_days(raw: str) -> Optional[int]:
    """Rough days until the job starts (the latest end of a range), or None
    when the answer doesn't say."""
    t = (raw or "").strip().lower()
    if not t:
        return None
    if re.search(r"\b(asap|as soon as possible|immediately|right away|urgent|emergency|this week|right now)\b", t):
        return 7
    if re.search(r"\b(just researching|not sure|just looking|someday|no rush|browsing)\b", t):
        return 365
    if re.search(r"\b(this|next) month\b", t):
        return 30
    if re.search(r"\bnext year\b", t):
        return 365
    if re.search(r"\bover a year\b", t):
        return 366
    units = {"day": 1, "week": 7, "month": 30, "year": 365}
    m = re.search(r"(\d+)\s*(?:-|to|–)\s*(\d+)\s*(day|week|month|year)", t)
    if m:
        return int(m.group(2)) * units[m.group(3)]
    m = re.search(r"(\d+)\s*(\+)?\s*(day|week|month|year)", t)
    if not m:
        return None
    days = int(m.group(1)) * units[m.group(3)]
    open_ended = bool(m.group(2)) or re.search(r"\b(more than|over|after|at least)\b", t)
    return days + 1 if open_ended else days


def budget_floor(raw: str) -> Optional[int]:
    """The lowest amount an answer commits to ("$25k-$50k" -> 25000), or None."""
    t = (raw or "").strip().lower().replace(",", "")
    if not t:
        return None
    nums = []
    for amount, k in re.findall(r"\$?\s*(\d+(?:\.\d+)?)\s*(k|m)?\b", t):
        v = float(amount)
        if k == "k":
            v *= 1_000
        elif k == "m":
            v *= 1_000_000
        nums.append(int(v))
    if not nums:
        return None
    if any(w in t for w in ("under", "less than", "below", "up to")):
        return 0
    return min(nums)


def _job_matches(job: str, wanted: list) -> bool:
    j = (job or "").lower()
    return any(w in j or j in w for w in wanted if w)


def is_both(job: str) -> bool:
    """"Both" on a two-job question: they want the jobs the form offered."""
    return re.sub(r"[^a-z ]", "", (job or "").lower()).strip() in ("both", "both of them")


def is_test_submission(answers: dict) -> bool:
    """Meta's Lead Ads Testing Tool fills fields with "<test lead: dummy data ...>"."""
    return any("test lead: dummy data" in str(v).lower() for v in (answers or {}).values())


def is_open_job(job: str) -> bool:
    """True when the answer is just "Other" / "Something else"."""
    t = re.sub(r"[^a-z ]", "", (job or "").lower().replace("_", " ")).strip()
    return t in _OPEN_JOB_ANSWERS or t.startswith("not sure ")


def homeowner_status(raw: str) -> Optional[bool]:
    """True = owns the home, False = doesn't, None = the answer doesn't say."""
    t = " ".join(re.sub(r"[^a-z' ]", " ", (raw or "").lower().replace("_", " ")).split())
    if re.match(r"(i |we )?own(er)?\b", t):
        return True
    if re.match(r"(no|false)\b", t) or re.search(r"\b(rent|renter|renting|tenant|lease|leasing)\b", t) \
            or re.search(r"\b(not|don't|dont) (the |an? )?(home ?)?own", t):
        return False
    if re.match(r"(yes|true|homeowner|home owner|the owner|(i'm|i am|we're|we are) (the |a )?(home ?)?owners?)\b", t):
        return True
    return None


def rate(fields: dict, cfg, suppressed: bool = False) -> tuple[str, list[str]]:
    """(rating, reasons). `fields` comes from extract_fields."""
    reasons: list[str] = []
    if suppressed:
        return COLD, ["asked not to be contacted"]

    z = fields.get("zip", "")
    area = fields.get("service_area", "")
    said_in_area = service_area_status(area, cfg.service_areas)
    if said_in_area is False:
        return COLD, [f"outside your service area ({area})"]
    if said_in_area and not (z and cfg.service_zips):
        reasons.append("in your area" if area.lower() == "yes" else f"in your area ({area})")
        in_area = True
    elif cfg.service_zips or cfg.service_areas:
        if not (z and cfg.service_zips):
            reasons.append(f"check the area ({area})" if area else "service area not given")
            in_area = None
        elif z in cfg.service_zips:
            reasons.append(f"in your area ({z})")
            in_area = True
        else:
            return COLD, [f"outside your service area ({z})"]
    else:
        in_area = True

    job = fields.get("job_type", "")
    if cfg.job_types:
        if not job:
            reasons.append("job type not given")
            job_ok = None
        elif is_open_job(job) and job.strip().lower() not in cfg.job_types:
            reasons.append(f"job unclear ({job}): ask what they need")
            job_ok = None
        elif is_both(job) or _job_matches(job, cfg.job_types):
            reasons.append(f"wants: {job}")
            job_ok = True
        else:
            return COLD, [f"not a job you take on ({job})"]
    else:
        job_ok = True
        if job:
            reasons.append(f"wants: {job}")

    budget = budget_floor(fields.get("budget", ""))
    if cfg.min_budget and budget is not None and budget < cfg.min_budget:
        return COLD, reasons + [f"budget under your ${cfg.min_budget:,} floor"]
    budget_ok = budget is not None and (not cfg.min_budget or budget >= cfg.min_budget)
    if budget is not None and budget_ok:
        reasons.append(f"budget ${budget:,}+")
    elif budget is None:
        reasons.append("budget not given")

    window = cfg.hot_window_days
    days = timeline_days(fields.get("timeline", ""))
    if days is None:
        reasons.append("start date not given")
    elif days <= 30:
        reasons.append("starting within 30 days")
    elif days <= 90:
        reasons.append("starting in 1–3 months")
    elif days <= window:
        reasons.append(f"starting within your {window}-day window")
    else:
        reasons.append(STARTS_LATER if window == 90
                       else f"{LATER_PREFIX}your {window}-day window")

    homeowner = (fields.get("homeowner", "") or "").strip()
    owns = homeowner_status(homeowner)
    owner_in_doubt = bool(homeowner) and owns is not True
    if owns is False:
        reasons.append("not the homeowner")
    elif owner_in_doubt:
        reasons.append(f"check they own the home ({homeowner})")

    budget_good_enough = budget_ok or (budget is None and not cfg.require_budget_for_hot)
    if (in_area is True and job_ok is True and days is not None and days <= window
            and budget_good_enough and not owner_in_doubt):
        return HOT, reasons
    if in_area is not False and job_ok is not False and (days is None or days <= window):
        return WARM, reasons
    return COLD, reasons


def extract_fields(answers: dict, field_map: Optional[dict] = None) -> dict:
    full = pick(answers, "full_name", field_map)
    if not full:
        full = " ".join(p for p in (pick(answers, "first_name", field_map),
                                    pick(answers, "last_name", field_map)) if p)
    return {
        "full_name": full,
        "phone": normalize_phone(pick(answers, "phone", field_map)),
        "email": pick(answers, "email", field_map).lower(),
        "zip": normalize_zip(pick(answers, "zip", field_map)),
        "service_area": pick_service_area(answers, field_map),
        "job_type": pick(answers, "job_type", field_map),
        "timeline": pick(answers, "timeline", field_map),
        "budget": pick(answers, "budget", field_map),
        "homeowner": pick(answers, "homeowner", field_map),
    }


def first_name(full_name: str) -> str:
    part = (full_name or "").strip().split(" ")[0]
    return part if part and part.isprintable() and len(part) <= 40 else ""
