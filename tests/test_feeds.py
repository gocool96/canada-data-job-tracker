import pytest

from jobtracker import ashby, greenhouse
from jobtracker.common import is_canada


@pytest.mark.parametrize("location, expected", [
    ("Toronto, ON", True),
    ("Canada - Remote (ON, AB, BC, or NS Only)", True),
    ("Vancouver, WA", False),
    ("Ontario, CA", False),
    ("San Francisco, CA", False),
])
def test_is_canada(location, expected):
    assert is_canada(location) is expected


def test_greenhouse_posting():
    sample = [{
        "id": 101, "title": "Data Analyst ", "location": {"name": "Toronto, ON"},
        "absolute_url": "https://example.test/101",
        "first_published": "2026-12-11T10:17:27-05:00",
    }]
    record = greenhouse.read_company("example", fetch=lambda company: sample)[0]

    assert record["job_id"] == "101"
    assert record["title"] == "Data Analyst"
    assert record["country"] == "CA"
    assert record["posted_date"] == "2026-12-11"


def test_ashby_secondary_location_and_unlisted_postings():
    sample = [
        {"id": "a", "title": "Data Analyst", "location": "New York",
         "secondaryLocations": [{"location": "Remote",
                                 "address": {"postalAddress": {"addressCountry": "Canada"}}}],
         "workplaceType": "Remote", "publishedAt": "2026-12-01T00:00:00+00:00"},
        {"id": "b", "title": "Hidden", "isListed": False},
    ]
    records = ashby.read_company("example", fetch=lambda company: sample)

    assert [r["job_id"] for r in records] == ["a"]
    assert records[0]["country"] == "CA"
    assert records[0]["work_type"] == "remote"
    assert records[0]["location"] == "New York; Remote"
