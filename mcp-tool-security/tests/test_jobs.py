from jobs import run_jobs


def test_results_are_saved_and_not_repeated(tmp_path):
    out, calls = tmp_path / "rows.jsonl", []

    def work(job):
        calls.append(job)
        return {"value": job[1] * 2}

    run_jobs([("a", 1), ("a", 2)], work, out)
    rows = run_jobs([("a", 1), ("a", 2), ("a", 3)], work, out)
    assert [r["value"] for r in rows] == [2, 4, 6]
    assert sorted(calls) == [("a", 1), ("a", 2), ("a", 3)] and len(out.read_text().splitlines()) == 3
