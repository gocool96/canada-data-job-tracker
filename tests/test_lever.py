import json
from pathlib import Path

from jobtracker.lever import read_company

SAMPLE = Path(__file__).parent / "fixtures" / "lever_sample.json"


def fake_fetch(company):
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def test_maps_a_full_posting():
    record = read_company("example", fetch=fake_fetch)[0]

    assert record == {
        "source": "lever",
        "company": "example",
        "job_id": "sample-1",
        "title": "Data Analyst",
        "location": "Toronto, ON",
        "country": "CA",
        "work_type": "hybrid",
        "url": "https://jobs.lever.co/example/sample-1",
        "posted_date": "2026-12-03",
    }


def test_missing_fields_become_empty_strings():
    record = read_company("example", fetch=fake_fetch)[1]

    assert record["location"] == ""
    assert record["country"] == ""
    assert record["posted_date"] == ""
