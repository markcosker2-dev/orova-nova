"""
Email Template Generator for Personalized Cold Outreach
Uses Jinja2 to fill in short cold emails. Drafts only.
"""
import logging
from jinja2 import Template
from datetime import datetime

logger = logging.getLogger(__name__)

# ─── EMAIL TEMPLATES ────────────────────────────────────────────────────

# OROVA has no clients or case studies yet, so no template may claim past
# results or name a client (rewritten 22 Dec 2026). The keys are unchanged
# because learned_strategies stores them.
_ASK = """Are you open to a 15-minute call to see if it fits {{ company_short }}?

{{ sender_name }}
OROVA"""

COLD_EMAIL_TEMPLATES = {
    "premium_b2b_pain_focused": """Subject: {{ company_short }}: quick question about {{ pain_point }}

Hi {{ contact_first_name }},

How is {{ company_short }} handling {{ pain_point }} at the moment?

OROVA runs Facebook and Instagram ads for contractors, so homeowners who want the work ask you for a quote.

""" + _ASK,

    "referral_angle": """Subject: {{ contact_first_name }}, {{ mutual_connection }} suggested I reach out

Hi {{ contact_first_name }},

{{ mutual_connection }} suggested I get in touch about {{ pain_point }} at {{ company_short }}.

OROVA runs Facebook and Instagram ads for contractors.

""" + _ASK,

    "problem_agitate_solve": """Subject: {{ company_short }} and {{ pain_point }}

Hi {{ contact_first_name }},

A lot of contractors pay for leads and still end up with {{ pain_point }}. Often the ad asks for a name and a number, and nothing about the job.

We build the ad and the form around the job you want, so you can tell who is serious before you call.

""" + _ASK,

    "social_proof_heavy": """Subject: Would ads pay off for {{ company_short }}?

Hi {{ contact_first_name }},

OROVA is new, so I won't send you case studies. Here is the check I'd do first: does the profit on one extra job cover a month of ad spend plus the fee? If it doesn't, ads aren't worth it yet.

""" + _ASK,
}

def generate_email(template_type: str = "premium_b2b_pain_focused", **context) -> dict:
    """
    Generate personalized cold email using Jinja2 templating.
    
    Consults learned_strategies from the database to auto-select the best-
    performing framework when no template_type is explicitly specified.
    If a strategy has win_rate > 0.15 with confidence='high', it auto-selects it.
    
    Args:
        template_type: Which template to use (see COLD_EMAIL_TEMPLATES)
        **context: Variables to fill in (contact_first_name, company_short, pain_point, etc.)
    
    Returns:
        dict with subject and body
    """
    # ── Self-improvement: Consult learned strategies ──
    # If the caller didn't specify a template, try to pick the best one
    if template_type == "auto" or template_type is None:
        try:
            from app.core.database import DatabaseManager
            import asyncio
            loop = asyncio.get_event_loop()
            if loop and loop.is_running():
                # We're in an async context
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                    best = pool.submit(
                        lambda: asyncio.run(_pick_best_framework())
                    ).result()
            else:
                best = asyncio.run(_pick_best_framework())
            if best:
                template_type = best
                logger.info(f"[EMAIL_TEMPLATES] Auto-selected framework '{best}' from learned strategies")
        except Exception as e:
            logger.warning(f"[EMAIL_TEMPLATES] Could not consult learned_strategies: {e}")
            template_type = "premium_b2b_pain_focused"
    
    template_str = COLD_EMAIL_TEMPLATES.get(template_type)
    if not template_str:
        logger.error(f"[EmailGen] Unknown template: {template_type}")
        return {"error": f"Unknown template: {template_type}"}
    
    try:
        template = Template(template_str)
        rendered = template.render(**context)
        
        # Split subject and body
        lines = rendered.strip().split("\n\n", 1)
        subject = lines[0].replace("Subject: ", "").strip() if len(lines) > 0 else "No Subject"
        body = lines[1] if len(lines) > 1 else rendered
        
        return {
            "subject": subject,
            "body": body.strip(),
            "template_used": template_type,
            "generated_at": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"[EmailGen] Template render failed: {e}")
        return {"error": str(e)}


async def _pick_best_framework() -> str:
    """Query learned_strategies for the best email framework with high confidence."""
    try:
        from app.core.database import DatabaseManager
        row = await DatabaseManager.fetchone(
            """SELECT strategy_value FROM learned_strategies
               WHERE strategy_type = 'email_framework'
                 AND win_rate > 0.15
                 AND confidence = 'high'
                 AND active = 1
               ORDER BY win_rate DESC
               LIMIT 1"""
        )
        if row:
            return row["strategy_value"]
    except Exception as e:
        logger.warning(f"[EMAIL_TEMPLATES] _pick_best_framework failed: {e}")
    return None


def generate_follow_up_sequence(contact_name: str, company: str, pain_point: str, 
                                 num_emails: int = 3, days_between: int = 3) -> list:
    """
    Generate a follow-up email sequence for cold outreach.
    
    Sequence strategy:
    - Email 1: Initial pain-focused hook
    - Email 2: Would one extra job cover the cost? (if no response)
    - Email 3: Final soft close / offer alternative contact
    
    Args:
        contact_name: Prospect first name
        company: Company name
        pain_point: Main pain to address
        num_emails: How many follow-ups (1-5)
        days_between: Days between each email
    
    Returns:
        List of email dicts with timing
    """
    sequence = []
    
    email1 = generate_email(
        template_type="premium_b2b_pain_focused",
        contact_first_name=contact_name,
        company_short=company,
        pain_point=pain_point,
        sender_name="Mark",
    )
    sequence.append({
        "sequence_number": 1,
        "days_after_initial": 0,
        "type": "pain_focused",
        **email1
    })

    if num_emails >= 2:
        email2 = generate_email(
            template_type="social_proof_heavy",
            contact_first_name=contact_name,
            company_short=company,
            sender_name="Mark",
        )
        sequence.append({
            "sequence_number": 2,
            "days_after_initial": days_between,
            "type": "job_math",
            **email2
        })

    if num_emails >= 3:
        sequence.append({
            "sequence_number": 3,
            "days_after_initial": days_between * 2,
            "type": "soft_close",
            "subject": f"{contact_name}, last note from me",
            "body": (f"Hi {contact_name},\n\n"
                     f"I don't want to fill your inbox, so this is my last note. If {pain_point} "
                     f"becomes worth fixing at {company}, just reply here.\n\n"
                     "Mark\nOROVA"),
            "template_used": "custom_soft_close"
        })

    return sequence