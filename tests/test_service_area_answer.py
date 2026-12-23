"""Rating a named-area answer.

Meta bans ZIP, city and address questions on US Housing lead forms, so those
forms ask "Is the project in X or Y?" and the answer has to be read instead.
"""
import pytest

from app.client_engine import qualify
from app.client_engine.config import ClientConfig

FORM = {"full_name": "Jordan Sample", "phone_number": "408-555-0101",
        "project_type": "Kitchen remodel", "timeline": "ASAP", "budget": "$25,000+",
        "are_you_the_homeowner?": "Yes"}
KEY = "is_the_project_in_king_or_pierce_county?"


def cfg(**kw):
    return ClientConfig.from_row(7, "Test Builders (fictional)", {
        "service_areas": ["King County", "Pierce County"],
        "job_types": ["kitchen remodel"], "min_budget": 15000, **kw})


def rate(answer=None, key=KEY, **kw):
    answers = dict(FORM, **({key: answer} if answer is not None else {}))
    return qualify.rate(qualify.extract_fields(answers), cfg(**kw))


@pytest.mark.parametrize("answer", ["Yes", "King County", "pierce_county", "Yes, King County"])
def test_in_area_can_be_hot(answer):
    assert rate(answer)[0] == qualify.HOT


@pytest.mark.parametrize("answer", ["No", "no_-_somewhere_else", "Outside these counties", "Neither"])
def test_outside_is_cold(answer):
    rating, reasons = rate(answer)
    assert rating == qualify.COLD and "outside your service area" in reasons[0]


@pytest.mark.parametrize("answer", [None, "Not sure", "Snohomish"])
def test_unclear_is_warm_so_a_person_checks(answer):
    assert rate(answer)[0] == qualify.WARM


def test_a_no_counts_even_when_the_client_lists_no_areas():
    assert rate("No", service_areas=[])[0] == qualify.COLD


def test_zip_screening_still_works_without_the_question():
    answers = dict(FORM, zip_code="98101")
    ok = qualify.rate(qualify.extract_fields(answers), cfg(service_areas=[], service_zips=["98101"]))
    out = qualify.rate(qualify.extract_fields(answers), cfg(service_areas=[], service_zips=["98402"]))
    assert ok[0] == qualify.HOT and out[0] == qualify.COLD
