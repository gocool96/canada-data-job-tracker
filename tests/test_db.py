"""Tests for the database build. A small CSV is written by hand, so every answer is known."""

import csv
import sqlite3

import pytest

from jobtracker.daily import COLUMNS
from jobtracker.db import build, cities_in


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in COLUMNS})


def row(company, job_id, location="Toronto", closed="", work_type="hybrid"):
    return {"company": company, "job_id": job_id, "title": "Data Analyst", "location": location,
            "work_type": work_type, "url": "https://example.test/" + job_id,
            "posted_date": "2026-12-01", "first_seen": "2026-12-16", "closed_date": closed}


@pytest.fixture
def conn(tmp_path):
    path = tmp_path / "postings.csv"
    write_csv(path, [
        row("cohere", "a", "Toronto; Montreal; Canada"),
        row("cohere", "b", "Remote (Canada)", work_type="remote"),
        row("instacart", "c", "Kitchener-Waterloo, ON; Toronto, ON", closed="2026-12-18", work_type=""),
    ])
    return build(path)


def test_one_company_row_each_with_its_feed(conn):
    assert dict(conn.execute("SELECT name, feed FROM companies")) == {"cohere": "ashby", "instacart": "greenhouse"}


def test_every_posting_is_stored(conn):
    assert conn.execute("SELECT COUNT(*) FROM postings").fetchone()[0] == 3


def test_blank_work_type_and_closed_date_become_null(conn):
    work, closed = conn.execute("SELECT work_type, closed_date FROM postings WHERE job_id = 'c'").fetchone()
    assert work is None and closed == "2026-12-18"
    assert conn.execute("SELECT closed_date FROM postings WHERE job_id = 'a'").fetchone()[0] is None


def test_open_postings_per_company(conn):
    sql = ("SELECT c.name, COUNT(*) FROM postings p JOIN companies c USING (company_id) "
           "WHERE p.closed_date IS NULL GROUP BY c.name")
    assert dict(conn.execute(sql)) == {"cohere": 2}


def test_a_posting_can_name_several_cities(conn):
    sql = "SELECT city FROM posting_cities pc JOIN postings p USING (posting_id) WHERE p.job_id = ? ORDER BY city"
    assert [r[0] for r in conn.execute(sql, ("a",))] == ["Montreal", "Toronto"]
    assert [r[0] for r in conn.execute(sql, ("c",))] == ["Kitchener-Waterloo", "Toronto"]
    assert conn.execute(sql, ("b",)).fetchall() == []  # "Remote (Canada)" names no city


def test_skill_tables_exist_and_are_empty(conn):
    assert conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM posting_skills").fetchone()[0] == 0


def test_the_same_posting_cannot_be_stored_twice(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO postings (company_id, job_id, title, location, url, first_seen)"
                     " SELECT company_id, 'a', 'x', 'x', 'x', 'x' FROM companies WHERE name = 'cohere'")


def test_a_city_link_to_a_missing_posting_is_refused(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO posting_cities (posting_id, city) VALUES (999, 'Toronto')")


def test_building_twice_gives_the_same_counts(tmp_path):
    path = tmp_path / "postings.csv"
    write_csv(path, [row("cohere", "a")])
    db = tmp_path / "jobs.db"
    first = build(path, db).execute("SELECT COUNT(*) FROM postings").fetchone()[0]
    second = build(path, db).execute("SELECT COUNT(*) FROM postings").fetchone()[0]
    assert first == second == 1


@pytest.mark.parametrize("text, expected", [
    ("Toronto, Ontario", ["Toronto"]),
    ("Remote or Mississauga", ["Mississauga"]),
    ("Remote (United States | Canada)", []),
    ("Edmonton; Vancouver; Kitchener-Waterloo; Toronto", ["Toronto", "Vancouver", "Edmonton", "Kitchener-Waterloo"]),
    ("Kitchener Ontario,  Toronto, Ontario, Ontario (Remote)", ["Toronto", "Kitchener-Waterloo"]),
    ("Montr\u00e9al, QC", ["Montreal"]),
    ("Victoria, BC", ["Victoria"]),
])
def test_cities_in_location_text(text, expected):
    assert sorted(cities_in(text)) == sorted(expected)
