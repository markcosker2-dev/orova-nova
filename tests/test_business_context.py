"""Regression tests for the owner-approved business-context edits
(profitability-plan §6, approved 2026-07-10) and their §5.2 operational
counterpart in the hunt rotation.

business_context.json is the machine-readable twin of the vault's
business-model note — these tests pin the approved ICP narrowing, funnel
benchmarks, margin correction, P1-first outreach framing, and the net-new
calling-policy compliance section, plus JSON validity itself (the file is
loaded by the email pipeline, proofreader, and drip templates).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_context() -> dict:
    return json.loads((ROOT / "app" / "core" / "business_context.json").read_text(encoding="utf-8"))


def test_business_context_is_valid_json_with_core_sections():
    ctx = _load_context()
    for section in ("company", "services", "commercial_terms", "sales_funnel",
                    "icp", "email_rules", "outreach", "compliance"):
        assert section in ctx, f"missing section: {section}"


def test_icp_narrowed_to_owner_reachable_verticals():
    icp = _load_context()["icp"]
    primary = " | ".join(icp["primary_verticals"])
    secondary = " | ".join(icp["secondary_verticals"])
    # ADR-0032 (2027-01-02): remodelers + custom builders first, pool + HVAC second.
    for wanted in ("remodeling contractors", "custom home builders"):
        assert wanted in primary
    for wanted in ("Pool builders", "HVAC"):
        assert wanted in secondary
    for dropped in ("plumbing", "electrical", "roofing", "real estate", "automotive"):
        assert dropped not in (primary + secondary).lower()
    assert "aviation" not in primary.lower()      # moved out of primary
    assert "yacht" not in primary.lower()


def test_funnel_benchmarks_present_with_derivation_pointer():
    benchmarks = _load_context()["sales_funnel"]["funnel_benchmarks_2026"]
    assert "5-8%" in benchmarks["cold_email_reply_rate_target"]
    assert "20-30%" in benchmarks["meeting_to_close_rate_target"]
    assert "profitability-plan" in benchmarks["note"]


def test_margin_target_corrected_with_conservative_floor_retained():
    margin = _load_context()["commercial_terms"]["margin_target"]
    assert "90%+" in margin
    assert "75-80%" in margin  # worst-case floor kept for external conversations


def test_outreach_diagnoses_before_prescribing():
    value = _load_context()["outreach"]["initial_email_framework"]["value"]
    assert "DIAGNOSE BEFORE PRESCRIBING" in value
    assert "Package" not in value


def test_calling_policy_pins_business_line_only():
    policy = _load_context()["compliance"]["calling_policy"]
    assert "published line" in policy["rule"]
    assert "personal cell" in policy["rule"].lower() or "personal-cell" in policy["rule"].lower()
    assert "dnc.py" in policy["known_gap"]


def test_one_offer_one_price_no_refunds():
    ctx = _load_context()
    assert len(ctx["services"]) == 1
    assert ctx["services"][0]["price_monthly_usd"] == 1500
    assert ctx["services"][0]["price_after_term_monthly_usd"] == 2000
    assert "never refunded" in ctx["commercial_terms"]["refund_policy"]
    text = json.dumps(ctx)
    for stale in ("$4,000 and $5,000 packages", "Partial refunds", "Package 3"):
        assert stale not in text


def test_hunt_rotation_excludes_aviation_and_yachting():
    from app.worker import DEFAULT_HUNT_NICHES
    joined = " | ".join(DEFAULT_HUNT_NICHES)
    assert "jet" not in joined
    assert "yacht" not in joined


def test_hunt_rotation_leads_with_homes_and_drops_auto():
    """ADR-0012: the rotation is weighted by ENTRY COUNT — worker.py picks with
    random.choice(), uniformly — so composition IS the strategy. Custom homes /
    remodeling leads (one $100K+ job pays 4-7 months of retainer).

    CHANGED 2026-08-02 (owner instruction, supersedes the earlier assertion that
    exotic auto merely be *demoted*): "why is nova in telegram always sending me
    automotive leads?" -> automotive is out of the rotation entirely, not just
    outnumbered. At 2 of 14 entries it was still ~14% of every hunt, and the
    downstream ICP gate did not catch the results (the exotic query string
    tripped the opportunistic exemption for every row it returned). ADR-0012
    keeps exotic auto *reachable* — via an explicit TARGET_NICHE override — but
    Nova no longer spends discovery budget seeking it.

    CHANGED AGAIN 2026-08-09 (ADR-0015, owner statement "our ICP was never med
    spas"): med spas leave the rotation for the identical reason automotive did.
    At 3 of 12 entries they were ~25% of every hunt — a quarter of discovery
    spent on a vertical we do not sell to, while the real pipeline held 5
    contractors.
    """
    from app.worker import DEFAULT_HUNT_NICHES
    joined = " | ".join(DEFAULT_HUNT_NICHES).lower()
    for expected in ("custom home builder", "remodel", "pool builder", "hvac"):
        assert expected in joined, f"missing rotation niche: {expected}"
    # ADR-0032: remodelers and custom builders are hunted equally.
    assert sum("remodel" in n for n in DEFAULT_HUNT_NICHES) == sum(
        "builder" in n and "pool" not in n for n in DEFAULT_HUNT_NICHES)
    for dropped in ("real estate", "interior design"):
        assert dropped not in joined

    def _count(keys):
        return len([n for n in DEFAULT_HUNT_NICHES if any(k in n.lower() for k in keys)])

    homes = _count(("home", "remodel", "kitchen", "bathroom"))
    auto = _count(("car ", "car'", "auto", "detailing", "car dealer", "vehicle"))
    medspa = _count(("med spa", "medical spa", "medspa", "cosmetic surgery", "aesthetic"))
    assert homes >= len(DEFAULT_HUNT_NICHES) / 2, (
        f"homes/remodel must LEAD the rotation, got {homes}/{len(DEFAULT_HUNT_NICHES)}")
    assert auto == 0, f"automotive is out of the rotation entirely, got auto={auto}"
    assert medspa == 0, f"ADR-0015: med spas are out of the rotation, got {medspa}"
