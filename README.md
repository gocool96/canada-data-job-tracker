# Canada data job tracker

**Question:** which skills and cities do Canadian data analyst postings ask for?

## Status

Early. A daily job reads 11 companies' public Lever, Greenhouse and Ashby feeds and records new
and closed Canadian postings with data-related titles in `data/postings.csv`.
Skill analysis is not built yet. Greenhouse gives no country field, so
Canadian postings there are recognised from the location text.

The title filter is a simple word match (analyst, analytics, data, business
intelligence), so some analyst roles that are not data roles are included.

## Run

```
python -m jobtracker.lever pointclickcare
```

## Test

```
pip install -r requirements-dev.txt
python -m pytest
```

## What is stored

Title, company, location, country, work type, link and posting date.
Full job descriptions are not stored.

## Database (W4-1)

```
python scripts/build_db.py          # builds data/jobs.db from data/postings.csv
```

The CSV is the record. `data/jobs.db` is rebuilt from it each time and is not committed.

| Table | One row per | Notes |
|---|---|---|
| `companies` | company | which feed it uses (lever, greenhouse, ashby) |
| `postings` | posting | unique on company and job id; `closed_date` is NULL while open |
| `posting_cities` | posting and city | a posting often lists several cities, so cities are their own table |
| `skills` | skill | empty for now, filled in W4-2 |
| `posting_skills` | posting and skill | empty for now, filled in W4-2 |

Cities are found by matching a list of 11 Canadian cities in the location text
(`jobtracker/db.py`). On 30 Dec, 35 of 50 postings named a city. The other 15 say
only "Remote (Canada)" or "Canada", so they count as remote or country-wide and
not as any city.
