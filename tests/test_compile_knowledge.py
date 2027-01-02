"""Tests for the knowledge compiler (ADR-0005, M1).

The critical one — test_no_drift_between_canonical_and_runtime — is the CI gate:
it fails the build if business_context.json pricing ever diverges from the
canonical facts, which is the whole point of a single source of truth.
"""
import copy
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import compile_knowledge as ck  # noqa: E402


def _business_context() -> dict:
    return json.loads(ck.BUSINESS_CONTEXT_PATH.read_text(encoding="utf-8"))


def test_references_resolve_to_one_value():
    """A {{ref:...}} node resolves to the value it points at."""
    raw = {"a": {"fee": 1500}, "b": "{{ref:a.fee}}"}
    assert ck.resolve_refs(raw, raw)["b"] == 1500


def test_canonical_facts_validate():
    assert ck.validate(ck.load_facts()) == []


def test_no_drift_between_canonical_and_runtime():
    """CI GATE: business_context.json must agree with canonical facts."""
    assert ck.lint(ck.load_facts(), _business_context()) == []


def test_lint_catches_price_drift():
    bc = _business_context()
    bc["services"][0]["price_monthly_usd"] = 4000          # plant a drift
    assert any("pricing drift" in e for e in ck.lint(ck.load_facts(), bc))


def test_lint_catches_second_offer_refund_and_target_drift():
    bc = _business_context()
    bc["services"].append(dict(bc["services"][0]))
    bc["commercial_terms"]["refund_policy"] = "Partial refunds only."
    bc["icp"]["primary_verticals"] = ["Luxury real estate agents"]
    errors = ck.lint(ck.load_facts(), bc)
    for wanted in ("offer drift", "refund policy drift", "target drift"):
        assert any(wanted in e for e in errors), wanted


def test_lint_catches_operator_timezone_drift_without_changing_the_market_zone():
    facts = ck.load_facts()
    facts["company"]["operator_timezone"] = "Europe/London"
    bc = _business_context()
    bc["company"]["operator_timezone"] = "Asia/Manila"
    errors = ck.lint(facts, bc)
    assert any("operator_timezone" in e and "drift" in e for e in errors)
    assert bc["company"]["timezone"] == "America/Los_Angeles"


def test_lint_catches_spam_word_in_outbound_copy():
    facts = ck.load_facts()
    bc = _business_context()
    bc.setdefault("outreach", {}).setdefault("initial_email_framework", {})[
        "example"
    ] = "Hi — act now for a risk-free deal!"          # plant banned terms
    errors = ck.lint(facts, bc)
    assert any("act now" in e for e in errors)


def test_rule_documentation_is_not_flagged():
    """The linter checks OUTBOUND COPY, not the rules that document banned words.
    business_context.email_rules.rules legitimately names spam words to forbid."""
    facts = ck.load_facts()
    bc = _business_context()
    # sanity: the rules array does mention a banned term somewhere, yet lint is clean
    assert ck.lint(facts, bc) == []


def test_facts_md_is_deterministic_and_current():
    facts = ck.load_facts()
    assert ck.emit_facts_md(facts) == ck.emit_facts_md(facts)   # deterministic
    on_disk = ck.FACTS_MD_PATH.read_text(encoding="utf-8")
    assert on_disk == ck.emit_facts_md(facts), "facts.md is stale — run compile_knowledge.py --write"


# ── meeting duration (2026-08-21) ───────────────────────────────────────────
# Four different answers to "how long is this call" were live at once: copy
# said 10, 15 and "10-15" across 24 places, and the cal.com event said 30.
# None of them was checked, so all four could be true forever.

def test_meeting_duration_is_canonical():
    facts = ck.load_facts()
    assert isinstance(facts["meeting"]["duration_minutes"], int)


def test_no_meeting_duration_drift_in_the_tree():
    """The CI gate: prospect-facing copy must not contradict canonical."""
    assert ck.lint_meeting_duration(ck.load_facts()) == []


def test_lint_catches_meeting_duration_drift(tmp_path, monkeypatch):
    """Injecting a wrong duration into real copy must fail the build."""
    target = ck.ROOT / "app" / "skills" / "email_templates.py"
    original = target.read_text(encoding="utf-8")
    facts = ck.load_facts()
    canon = facts["meeting"]["duration_minutes"]
    wrong = 10 if canon != 10 else 20
    try:
        target.write_text(
            original.replace(f"{canon}-minute", f"{wrong}-minute", 1), encoding="utf-8")
        errors = ck.lint_meeting_duration(facts)
        assert errors, "drift in prospect-facing copy was not caught"
        assert "meeting drift" in errors[0]
        assert "email_templates.py" in errors[0]
    finally:
        target.write_text(original, encoding="utf-8")
    assert ck.lint_meeting_duration(facts) == []


def test_speed_to_lead_is_not_a_meeting_duration(tmp_path, monkeypatch):
    """A latency is not a call length; synthetic copy is not a service promise."""
    facts = ck.load_facts()
    target = tmp_path / "app" / "core" / "business_context.json"
    target.parent.mkdir(parents=True)
    monkeypatch.setattr(ck, "ROOT", tmp_path)
    target.write_text(json.dumps({"example": "Call the homeowner in 5 minutes."}), encoding="utf-8")
    assert ck.lint_meeting_duration(facts) == []
    # Positive control: the same number as an appointment length is drift.
    target.write_text(json.dumps({"example": "Book a 5-minute call."}), encoding="utf-8")
    assert any("meeting drift" in error for error in ck.lint_meeting_duration(facts))


def test_timers_are_not_flagged_as_meeting_durations():
    """ceo_brain's 30-minute auto-execute and worker's cron are not asks."""
    facts = ck.load_facts()
    errors = ck.lint_meeting_duration(facts)
    assert not any("ceo_brain" in e or "worker.py" in e for e in errors)



def test_lint_catches_spelled_out_duration_drift(tmp_path, monkeypatch):
    """A CALL SCRIPT writes "ten minutes", never "10 minutes".

    The digit-only pattern this linter shipped with could not see the one form
    the drift actually takes, so "ten minutes" sat in retell_pitch and
    retell_inbound for four months while canonical was 15 — the exact failure
    the linter exists to prevent, invisible to the linter.
    """
    facts = ck.load_facts()
    canon = facts["meeting"]["duration_minutes"]
    words = {5: "five", 10: "ten", 15: "fifteen", 20: "twenty", 30: "thirty"}
    wrong_word = words[10] if canon != 10 else words[20]

    target = ck.ROOT / "app" / "core" / "business_context.json"
    original = target.read_text(encoding="utf-8")
    try:
        # The spoken ask names the PERSON, not the artefact — no "call" in sight.
        target.write_text(
            original.replace(
                f"Would you be open to {words[canon]} minutes with Mark?",
                f"Would you be open to {wrong_word} minutes with Mark?", 1),
            encoding="utf-8")
        errors = ck.lint_meeting_duration(facts)
        assert errors, "spelled-out duration drift was not caught"
        assert any("business_context.json" in e for e in errors)
    finally:
        target.write_text(original, encoding="utf-8")
    assert ck.lint_meeting_duration(facts) == []


def test_spelled_out_canonical_duration_is_not_flagged():
    """"fifteen minutes with Mark" is correct copy and must stay silent."""
    facts = ck.load_facts()
    canon = facts["meeting"]["duration_minutes"]
    bc = ck.BUSINESS_CONTEXT_PATH.read_text(encoding="utf-8")
    assert canon == 15 and "fifteen minutes with Mark" in bc, (
        "the canonical spoken ask should be in the copy")
    assert ck.lint_meeting_duration(facts) == []


def test_speed_to_lead_survives_the_spelled_out_pattern():
    """"within five minutes" is the differentiator and must never be flagged.

    Adding word-numbers to the pattern put the single most repeated phrase in
    the entire pitch in scope for the first time. If this ever fails, the
    linter starts crying wolf on the one line that appears in every script.
    """
    facts = ck.load_facts()
    bc = ck.BUSINESS_CONTEXT_PATH.read_text(encoding="utf-8")
    assert not ck._DURATION_RE.search("fifteen homeowners")
    assert ck._LATENCY_RE.search("call the homeowner within ")
    assert not any("five minute" in e for e in ck.lint_meeting_duration(facts))
