# -*- coding: utf-8 -*-
"""
Follow-Up Sequence Skill for OROVA (Quill Agent)
Manages multi-step email cadences for nurturing prospects.

OROVA has no clients yet, so no template may mention past clients, results or
a "last chance" (rewritten 22 Dec 2026; tests/test_no_fabricated_claims.py).
"""

import logging
import json
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# ── Sequence Templates ──────────────────────────────────────────
SEQUENCES = {
    "cold_intro": {
        "name": "Cold Intro Sequence",
        "steps": [
            {"day": 0, "subject": "Quick question about {company}", "template": "intro"},
            {"day": 2, "subject": "Re: Quick question about {company}", "template": "value_add"},
            {"day": 5, "subject": "Would ads pay off for {company}?", "template": "ad_math"},
            {"day": 10, "subject": "Last note from me, {first_name}", "template": "breakup"},
        ]
    },
    "warm_followup": {
        "name": "Warm Follow-Up (Post-Reply)",
        "steps": [
            {"day": 0, "subject": "Great chatting, {first_name}", "template": "recap"},
            {"day": 3, "subject": "The proposal you asked about", "template": "proposal"},
            {"day": 7, "subject": "Checking in — any questions?", "template": "nudge"},
        ]
    },
    "re_engage": {
        "name": "Re-Engagement (Cold Leads)",
        "steps": [
            {"day": 0, "subject": "{first_name}, noticed something about {company}", "template": "new_hook"},
            {"day": 4, "subject": "Would ads pay off for {company}?", "template": "ad_math"},
            {"day": 14, "subject": "Last one from me, {first_name}", "template": "breakup"},
        ]
    },
}

# ── Email Body Templates ────────────────────────────────────────
BODY_TEMPLATES = {
    "intro": """Hey {first_name},

I came across {company} while looking at {industry} companies in {location}.

OROVA runs Facebook and Instagram ads for contractors, so homeowners who want the work ask you for a quote.

Are you looking for more jobs right now, or are you booked up?

Mark, OROVA""",

    "value_add": """Hey {first_name},

Following up on my last note. One question worth asking about any ad you run: what did each booked job cost you, not each lead?

If you'd like, I can work that number out with you for {company}.

Mark, OROVA""",

    "ad_math": """Hey {first_name},

A quick way to check whether ads make sense for {company}: take the profit on one typical job, and compare it with a month of ad spend plus the agency fee. If one extra job doesn't cover it, ads aren't worth it yet.

Want to run your numbers together on a short call?

Mark, OROVA""",

    "breakup": """Hey {first_name},

I've reached out a couple times now, so I don't want to be a pest.

If you're not interested, no hard feelings at all. But if you ever want to explore how OROVA could help {company} grow, my door is always open.

Best of luck with everything.

— Mark""",

    "recap": """Hey {first_name},

Great connecting earlier! As discussed, here's a quick recap:

• What we do: {service_summary}
• What I'll send: {deliverable}
• Next step: {next_step}

Looking forward to helping {company} grow.

— Mark""",

    "proposal": """Hey {first_name},

As promised, here's the proposal for {company}:

{proposal_content}

Let me know if you have any questions. Happy to jump on a call to walk through it.

— Mark""",

    "nudge": """Hey {first_name},

Just checking in on the proposal I sent over. Any questions or thoughts?

No rush — just want to make sure it didn't get buried.

— Mark""",

    "new_hook": """Hey {first_name},

It's been a while since we connected. I was doing some research and noticed {new_insight} about {company}.

Is getting more jobs still something you're working on?

— Mark""",

}


async def generate_sequence(prospect: dict, sequence_type: str = "cold_intro") -> dict:
    """
    Generate a complete follow-up email sequence for a prospect.

    Args:
        prospect: dict with keys: first_name, company, industry, location, email
        sequence_type: 'cold_intro', 'warm_followup', or 're_engage'

    Returns:
        dict with scheduled emails and their content
    """
    logger.info(f"[QUILL] Generating '{sequence_type}' sequence for {prospect.get('company', 'Unknown')}")

    seq = SEQUENCES.get(sequence_type)
    if not seq:
        return {"success": False, "error": f"Unknown sequence type: {sequence_type}. Use: {list(SEQUENCES.keys())}"}

    today = datetime.now()
    emails = []

    for step in seq["steps"]:
        send_date = today + timedelta(days=step["day"])
        body_template = BODY_TEMPLATES.get(step["template"], "")

        # Fill placeholders with prospect data
        filled_subject = step["subject"].format(**{k: prospect.get(k, f"[{k}]") for k in ["first_name", "company", "service"]})
        filled_body = body_template
        for key, val in prospect.items():
            filled_body = filled_body.replace("{" + key + "}", str(val))

        emails.append({
            "step": step["day"],
            "send_date": send_date.strftime("%Y-%m-%d"),
            "subject": filled_subject,
            "body": filled_body,
            "template": step["template"],
            "status": "scheduled",
        })

    result = {
        "success": True,
        "sequence": seq["name"],
        "prospect": prospect.get("company", "Unknown"),
        "email_count": len(emails),
        "emails": emails,
    }

    logger.info(f"[QUILL] Generated {len(emails)} emails for {prospect.get('company')}")
    return result


async def get_sequence_templates() -> dict:
    """List available follow-up sequence templates."""
    return {
        "success": True,
        "sequences": {k: {"name": v["name"], "steps": len(v["steps"]), "days_span": v["steps"][-1]["day"]} for k, v in SEQUENCES.items()}
    }
