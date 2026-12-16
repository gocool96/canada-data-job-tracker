# Canada data job tracker

**Question:** which skills and cities do Canadian data analyst postings ask for?

## Status

Early. It can read one company's public Lever feed. Daily tracking, more
sources and skill analysis are not built yet.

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
