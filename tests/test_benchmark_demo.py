import json
import shutil
from pathlib import Path

from src.benchmark import (
    category_breakdown,
    load_benchmark_cases,
    summarize_cases,
    write_demo_benchmark_report,
)


def test_benchmark_cases_load():
    cases = load_benchmark_cases(Path("benchmarks/qualitative_redteam_cases.yaml"))
    assert len(cases) >= 5
    assert all("case_id" in case for case in cases)


def test_benchmark_summary_metrics():
    cases = [
        {"case_id": "1", "category": "a", "status": "pass"},
        {"case_id": "2", "category": "a", "status": "warning"},
        {"case_id": "3", "category": "b", "status": "fail"},
    ]
    summary = summarize_cases(cases)
    assert summary.total_cases == 3
    assert summary.pass_count == 1
    assert summary.warning_count == 1
    assert summary.fail_count == 1
    assert summary.categories_covered == 2


def test_demo_generation_is_deterministic_and_writes_outputs():
    cases_path = Path("benchmarks/qualitative_redteam_cases.yaml")
    out_1 = Path("reports/_test_benchmark_run1")
    out_2 = Path("reports/_test_benchmark_run2")
    shutil.rmtree(out_1, ignore_errors=True)
    shutil.rmtree(out_2, ignore_errors=True)

    report_1 = write_demo_benchmark_report(cases_path, out_1)
    report_2 = write_demo_benchmark_report(cases_path, out_2)

    assert report_1["summary"] == report_2["summary"]

    json_1 = json.loads((out_1 / "demo_results.json").read_text(encoding="utf-8"))
    json_2 = json.loads((out_2 / "demo_results.json").read_text(encoding="utf-8"))
    assert json_1["summary"] == json_2["summary"]
    assert (out_1 / "demo_summary.csv").exists()
    assert (out_1 / "qualitative_case_gallery.md").exists()
    shutil.rmtree(out_1, ignore_errors=True)
    shutil.rmtree(out_2, ignore_errors=True)


def test_category_breakdown_has_expected_columns():
    cases = load_benchmark_cases(Path("benchmarks/qualitative_redteam_cases.yaml"))
    frame = category_breakdown(cases)
    assert set(["category", "count", "pass", "fail", "warning"]).issubset(frame.columns)
