# -*- coding: utf-8 -*-
"""
Proposal draft for OROVA. For Mark to check and send himself.

There is one live offer, the founding-client offer (ADR-0025), and its figures
are read from knowledge/facts/company.json so they can't drift. Rewritten
22 Dec 2026: the old version quoted three tiers nobody approved, guaranteed
appointment numbers and a money-back promise, and cited a reply rate OROVA has
never measured. No guarantee, result or client may be claimed here.
"""

import json
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

_FACTS_PATH = Path(__file__).resolve().parents[2] / "knowledge" / "facts" / "company.json"

INCLUDES = [
    "Facebook and Instagram ads for the kind of job you want more of",
    "The ad copy and creative, approved by you before anything runs",
    "A short lead form that asks about the job, the area and the start date",
    "New leads sent to you straight from Meta, and checked by OROVA each working day",
    "Follow-up messages drafted for you to check and send",
    "A weekly report: spend, leads and what changes next",
]


def _offer() -> dict:
    facts = json.loads(_FACTS_PATH.read_text(encoding="utf-8"))
    return facts["pricing"]["founding_client_offer"]


async def generate_proposal(
    company: str,
    contact_name: str,
    industry: str,
    tier: str = "founding",
    pain_points: list = None,
    audit_findings: str = None,
) -> str:
    """
    Draft a proposal on the founding-client offer, for Mark to review.

    Args:
        company: Target company name
        contact_name: Contact person
        industry: Business vertical
        tier: Kept for older callers. There is only one offer.
        pain_points: Problems the prospect told Mark about
        audit_findings: Findings to include, if any
    """
    offer = _offer()
    logger.info(f"[CLOSER] Drafting proposal for {company}")
    out = [
        "DRAFT FOR MARK. Check every line before you send it.",
        "",
        f"# Proposal for {company}",
        f"Prepared for {contact_name} on {datetime.now().strftime('%B %d, %Y')}",
        "",
        "## What you told us",
    ]
    # Never fill this in with guesses: a made-up problem is worse than a gap.
    out += [f"- {p}" for p in pain_points] if pain_points else \
        ["- [Mark: add what they said on the call, in their words]"]
    if audit_findings:
        out += ["", "## What we found", str(audit_findings)]
    out += ["", f"## What OROVA does for {company} ({industry})"]
    out += [f"- {item}" for item in INCLUDES]
    out += [
        "",
        "## What it costs",
        f"- OROVA's fee: ${offer['fee_monthly_usd']:,} a month for the first "
        f"{offer['term_days'] // 30} months, then {offer['after_term']}.",
        f"- Leaving: {offer['leaving']}.",
        f"- Ad spend: ${offer['ad_spend_usd']} a month, paid by the "
        f"{offer['ad_spend_paid_by']}. It never goes through OROVA.",
        f"- This is the founding-client price, for the first {offer['slots']} clients.",
        "",
        "## What we can't promise",
        "OROVA is new, so there are no case studies to show you yet. We don't guarantee a "
        "number of leads or jobs. You see the real numbers every week.",
        "",
        "## Next step",
        "A short call with Mark to agree the job type, the area and a start date.",
        "",
        "Mark, OROVA",
    ]
    return "\n".join(out)


async def list_pricing_tiers() -> dict:
    """The one live offer, read from the canonical facts."""
    offer = _offer()
    return {
        "success": True,
        "tiers": {"founding": {
            "name": "Founding client",
            "price": f"${offer['fee_monthly_usd']:,}/mo",
            "duration": f"{offer['term_days']} days, then {offer['after_term']}",
            "items": len(INCLUDES),
        }},
    }
