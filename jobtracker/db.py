"""Build a SQLite database from data/postings.csv so the postings can be queried with SQL.

The CSV is the record. The database is rebuilt from it each time, so it never
drifts and is not committed.

Tables
  companies       one row per company, and which job board feed it uses
  postings        one row per posting
  posting_cities  the Canadian cities named in a posting's location text. A
                  posting often lists several cities, so this is its own table
                  and not a single column
  skills          the skills we look for. Filled in W4-2
  posting_skills  which postings mention which skills. Filled in W4-2
"""

import csv
import re
import sqlite3
from pathlib import Path

from jobtracker.daily import COMPANIES, DATA_FILE

DB_FILE = DATA_FILE.parent / "jobs.db"

SCHEMA = """
DROP TABLE IF EXISTS posting_skills;
DROP TABLE IF EXISTS posting_cities;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS postings;
DROP TABLE IF EXISTS companies;

CREATE TABLE companies (
    company_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE,
    feed       TEXT NOT NULL            -- lever, greenhouse or ashby
);

CREATE TABLE postings (
    posting_id  INTEGER PRIMARY KEY,
    company_id  INTEGER NOT NULL REFERENCES companies(company_id),
    job_id      TEXT NOT NULL,          -- the id used by the company's feed
    title       TEXT NOT NULL,
    location    TEXT NOT NULL,          -- the text as the feed gave it
    work_type   TEXT,                   -- remote, hybrid, onsite or NULL when unknown
    url         TEXT NOT NULL,
    posted_date TEXT,
    first_seen  TEXT NOT NULL,
    closed_date TEXT,                   -- NULL while the posting is open
    UNIQUE (company_id, job_id)
);

CREATE TABLE posting_cities (
    posting_id INTEGER NOT NULL REFERENCES postings(posting_id),
    city       TEXT NOT NULL,
    PRIMARY KEY (posting_id, city)
);

CREATE TABLE skills (
    skill_id INTEGER PRIMARY KEY,
    name     TEXT NOT NULL UNIQUE
);

CREATE TABLE posting_skills (
    posting_id INTEGER NOT NULL REFERENCES postings(posting_id),
    skill_id   INTEGER NOT NULL REFERENCES skills(skill_id),
    PRIMARY KEY (posting_id, skill_id)
);
"""

# Canonical city name -> words that mean it in a location string.
CITIES = {
    "Toronto": r"toronto",
    "Mississauga": r"mississauga",
    "Vancouver": r"vancouver",
    "Montreal": r"montr[e\u00e9]al",
    "Ottawa": r"ottawa",
    "Calgary": r"calgary",
    "Edmonton": r"edmonton",
    "Kitchener-Waterloo": r"kitchener|waterloo",
    "Winnipeg": r"winnipeg",
    "Halifax": r"halifax",
    "Victoria": r"victoria",
}
CITY_PATTERNS = {city: re.compile(r"\b(?:%s)\b" % words, re.IGNORECASE) for city, words in CITIES.items()}


def cities_in(location):
    """The Canadian cities named in a location string, in a fixed order."""
    return [city for city, pattern in CITY_PATTERNS.items() if pattern.search(location)]


def build(csv_path=DATA_FILE, db_path=":memory:"):
    """Rebuild the database from the CSV. Returns the open connection."""
    if str(db_path) != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)

    with Path(csv_path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    with conn:
        for name in sorted({row["company"] for row in rows}):
            feed = COMPANIES[name].__name__.rsplit(".", 1)[-1] if name in COMPANIES else "unknown"
            conn.execute("INSERT INTO companies (name, feed) VALUES (?, ?)", (name, feed))
        company_ids = dict(conn.execute("SELECT name, company_id FROM companies"))

        for row in rows:
            cursor = conn.execute(
                "INSERT INTO postings (company_id, job_id, title, location, work_type, url, posted_date,"
                " first_seen, closed_date) VALUES (?,?,?,?,?,?,?,?,?)",
                (company_ids[row["company"]], row["job_id"], row["title"], row["location"],
                 row["work_type"] or None, row["url"], row["posted_date"] or None,
                 row["first_seen"], row["closed_date"] or None))
            for city in cities_in(row["location"]):
                conn.execute("INSERT INTO posting_cities (posting_id, city) VALUES (?, ?)",
                             (cursor.lastrowid, city))
    return conn
