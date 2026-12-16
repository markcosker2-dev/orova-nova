"""Read a lead's form answers and rate it hot, warm or cold.

Deterministic and explainable on purpose: every rating carries the reasons a
client owner can read ("in your area · wants a kitchen remodel · starting
in 1–3 months · budget $40,000+"). No LLM decides who gets a call.

The rubric is 04-speed-to-lead-flow.md's handoff rule:
  HOT  = in the service area, a job the client does, starting within 3 months
         (HOT_WINDOW_DAYS), budget at or above the client's floor
  WARM = in area and a wanted job, but start date or budget not given, or
         not the homeowner
Owner decision 2026-12-16: the hot window is 3 months, not 30 days, to match
the lead form's "1-3 months" answer.
  COLD = outside the area, not a job they do, under the floor, or opted out
"""
from __future__ import annotations

import re
from typing import Optional

# A lead counts as hot when the job starts within this many days.
HOT_WINDOW_DAYS = 90

# Our field -> common Instant Form keys. A client's `field_map` wins over these.
FIELD_ALIASES = {
    "full_name": ("full_name", "name"),
    "first_name": ("first_name",),
    "last_name": ("last_name",),
    "phone": ("phone_number", "phone", "mobile_number"),
    "email": ("email", "email_address"),
    "zip": ("zip_code", "zip", "post_code", "postal_code"),
    "job_type": ("job_type", "project_type", "service", "what_do_you_need_help_with?",
                 "what_type_of_project_is_this?"),
    "timeline": ("timeline", "when_do_you_want_to_start?", "project_timeline",
                 "when_would_you_like_to_start?"),
    "budget": ("budget", "project_budget", "what_is_your_budget?"),
    "homeowner": ("homeowner", "are_you_the_homeowner?", "do_you_own_the_home?"),
}

HOT = "hot"
WARM = "warm"
COLD = "cold"


def pick(answers: dict, field: str, field_map: Optional[dict] = None) -> str:
    keys = []
    if field_map and field_map.get(field):
        keys.append(field_map[field])
    keys.extend(FIELD_ALIASES.get(field, ()))
    lowered = {str(k).strip().lower(): v for k, v in (answers or {}).items()}
    for k in keys:
        v = lowered.get(str(k).strip().lower())
        if v not in (None, ""):
            return str(v).strip()
    return ""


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


def rate(fields: dict, cfg, suppressed: bool = False) -> tuple[str, list[str]]:
    """(rating, reasons). `fields` comes from extract_fields."""
    reasons: list[str] = []
    if suppressed:
        return COLD, ["asked not to be contacted"]

    z = fields.get("zip", "")
    if cfg.service_zips:
        if not z:
            reasons.append("no ZIP given")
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
        elif _job_matches(job, cfg.job_types):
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

    days = timeline_days(fields.get("timeline", ""))
    if days is None:
        reasons.append("start date not given")
    elif days <= 30:
        reasons.append("starting within 30 days")
    elif days <= 90:
        reasons.append("starting in 1–3 months")
    else:
        reasons.append("starting later than 3 months")

    homeowner = (fields.get("homeowner", "") or "").strip().lower()
    not_owner = homeowner in ("no", "false", "renter", "i rent")
    if not_owner:
        reasons.append("not the homeowner")

    budget_good_enough = budget_ok or (budget is None and not cfg.require_budget_for_hot)
    if (in_area is True and job_ok is True and days is not None and days <= HOT_WINDOW_DAYS
            and budget_good_enough and not not_owner):
        return HOT, reasons
    if in_area is not False and job_ok is not False and (days is None or days <= 90):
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
        "job_type": pick(answers, "job_type", field_map),
        "timeline": pick(answers, "timeline", field_map),
        "budget": pick(answers, "budget", field_map),
        "homeowner": pick(answers, "homeowner", field_map),
    }


def first_name(full_name: str) -> str:
    part = (full_name or "").strip().split(" ")[0]
    return part if part and part.isprintable() and len(part) <= 40 else ""
