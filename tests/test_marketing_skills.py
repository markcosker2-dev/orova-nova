"""The five OROVA marketing skills stay complete, and break-even maths stays right."""
import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ad_economics  # noqa: E402

SKILLS = ["orova-meta-strategist", "orova-ad-copy", "orova-creative-brief",
          "orova-client-research", "orova-campaign-analyst"]


@pytest.mark.parametrize("name", SKILLS)
def test_skill_is_complete(name):
    text = (ROOT / ".claude/skills" / name / "SKILL.md").read_text()
    assert f"name: {name}\n" in text and "description: " in text
    for heading in ("## Read first", "## Steps", "## Output", "## Example", "## Limits"):
        assert heading in text
    for path in re.findall(r"`((?:vault|scripts)/[^` ]+\.(?:md|py))", text):
        assert (ROOT / path).exists(), path
    cases = json.loads((ROOT / ".claude/skills" / name / "evals/cases.json").read_text())["cases"]
    assert len(cases) >= 2
    assert all(c["prompt"] and c["must"] and c["must_not"] for c in cases)


def test_breakeven():
    assert ad_economics.breakeven_cpl(500, 0.2) == 100
    assert ad_economics.breakeven_cost_per_booked(4000, 0.25) == 1000


@pytest.mark.parametrize("profit,rate", [(0, 0.2), (500, 0), (500, 20)])
def test_breakeven_rejects_bad_input(profit, rate):
    with pytest.raises(ValueError):
        ad_economics.breakeven_cpl(profit, rate)
