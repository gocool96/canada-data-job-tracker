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
