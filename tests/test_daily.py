from jobtracker.daily import load_rows, run


def posting(job_id, title="Data Analyst", country="CA"):
    return {
        "company": "example", "job_id": job_id, "title": title, "country": country,
        "location": "Toronto, ON", "work_type": "hybrid",
        "url": "https://example.test/" + job_id, "posted_date": "2026-12-01",
    }


def update(path, records, today):
    return run(["example"], path, read=lambda company: records, today=today)


def test_keeps_only_canadian_data_titles(tmp_path):
    path = tmp_path / "postings.csv"
    update(path, [posting("1"), posting("2", title="Account Manager"),
                  posting("3", country="US")], "2026-12-20")

    assert list(load_rows(path)) == [("example", "1")]


def test_missing_posting_is_marked_closed_and_first_seen_is_kept(tmp_path):
    path = tmp_path / "postings.csv"
    update(path, [posting("1"), posting("2")], "2026-12-20")
    update(path, [posting("2")], "2026-12-21")
    rows = load_rows(path)

    assert rows[("example", "1")]["closed_date"] == "2026-12-21"
    assert rows[("example", "2")]["first_seen"] == "2026-12-20"
    assert rows[("example", "2")]["closed_date"] == ""


def test_unchanged_feed_gives_an_identical_file(tmp_path):
    path = tmp_path / "postings.csv"
    update(path, [posting("1")], "2026-12-20")
    before = path.read_bytes()
    update(path, [posting("1")], "2026-12-21")

    assert path.read_bytes() == before


def test_failed_or_empty_feed_closes_nothing(tmp_path):
    path = tmp_path / "postings.csv"
    update(path, [posting("1")], "2026-12-20")

    def broken(company):
        raise OSError("network down")

    assert run(["example"], path, read=broken, today="2026-12-21") == ["example"]
    assert update(path, [], "2026-12-22") == ["example"]
    assert load_rows(path)[("example", "1")]["closed_date"] == ""
