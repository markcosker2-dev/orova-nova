"""OROVA has no clients yet, so nothing Nova can draft may claim otherwise.

Found 22 Dec 2026: the proposal, follow-up and cold-email tools the planner can
call still held "one of our clients", "15+ leaders", a 12% reply rate, money
back guarantees and three price tiers nobody approved.
"""
import asyncio
import json
import re
from pathlib import Path

import pytest

from app.skills import copywriting_skill, email_templates, follow_up_sequences, proposal_gen
from app.skills.orova_sales_core import OBJECTION_RESPONSES, OROVA_SYSTEM_PROMPT, STAGE_DESCRIPTIONS

ROOT = Path(__file__).resolve().parents[1]
CLAIM_RE = re.compile(
    r"one of our|our clients|recently helped|we'?ve (fixed|helped|been helping)|have helped|"
    r"we helped|we work with \[|working with \d|money[- ]back|risk[- ]free|zero risk|"
    r"work free|month is free|\bfree\b|last chance|performance basis|pays for itself|"
    r"reply rate|\d+x\b|\d+\s?%(?! AI\b)|efficiency gain|qualified appointments|four k", re.I)


def _drafts():
    for name, body in follow_up_sequences.BODY_TEMPLATES.items():
        yield f"follow_up:{name}", body
    for name, seq in follow_up_sequences.SEQUENCES.items():
        for step in seq["steps"]:
            yield f"sequence:{name}", step["subject"]
    for name, body in email_templates.COLD_EMAIL_TEMPLATES.items():
        yield f"email:{name}", body
    for mail in email_templates.generate_follow_up_sequence("Alex", "Example Homes", "slow months"):
        yield f"email_sequence:{mail['sequence_number']}", mail["subject"] + mail["body"]
    for name, fw in copywriting_skill.FRAMEWORKS.items():
        yield f"framework:{name}", fw["prompt_template"]
    yield "copy_fallback", copywriting_skill._template_fallback(
        copywriting_skill.FRAMEWORKS["pas"], "Example Homes", "remodeling", "ads")
    yield "sales_prompt", OROVA_SYSTEM_PROMPT
    for name, text in OBJECTION_RESPONSES.items():
        yield f"objection:{name}", text
    for stage, info in STAGE_DESCRIPTIONS.items():
        yield f"stage:{stage.name}", info["script"]
    yield "proposal", asyncio.run(proposal_gen.generate_proposal("Example Homes", "Alex", "remodeling"))


@pytest.mark.parametrize("where,text", list(_drafts()))
def test_no_draft_claims_clients_results_or_guarantees(where, text):
    hit = CLAIM_RE.search(text)
    assert hit is None, f"{where}: {hit.group(0)!r}"


def test_no_leftover_placeholders_in_the_follow_up_emails():
    for mail in email_templates.generate_follow_up_sequence("Alex", "Example Homes", "slow months"):
        assert "{" not in mail["subject"] + mail["body"]


def test_every_sequence_step_has_a_body():
    for seq in follow_up_sequences.SEQUENCES.values():
        for step in seq["steps"]:
            assert follow_up_sequences.BODY_TEMPLATES.get(step["template"])


def test_proposal_quotes_only_the_canonical_offer():
    offer = json.loads((ROOT / "knowledge/facts/company.json").read_text())["pricing"]["founding_client_offer"]
    text = asyncio.run(proposal_gen.generate_proposal("Example Homes", "Alex", "remodeling", tier="empire"))
    assert text.startswith("DRAFT FOR MARK")
    assert f"${offer['fee_monthly_usd']:,}" in text and offer["after_term"] in text
    assert offer["leaving"] in text and "14 days" in offer["leaving"]
    assert set(re.findall(r"\$[\d,]+", text)) == {"$1,500", "$2,000", "$2000"}
    assert "don't guarantee" in text


def test_the_model_is_told_not_to_invent_proof(monkeypatch):
    seen = []

    class _AI:
        async def write(self, prompt):
            seen.append(prompt)
            return "ok"

    monkeypatch.setattr(copywriting_skill, "_get_ai", lambda: _AI())
    asyncio.run(copywriting_skill.write_cold_email("Example Homes"))
    asyncio.run(copywriting_skill.write_ad_copy("quote requests"))
    asyncio.run(copywriting_skill.handle_sales_objection("too expensive"))
    assert len(seen) == 3 and all("Never invent" in p for p in seen)
