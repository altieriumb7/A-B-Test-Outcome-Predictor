from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import json

import pandas as pd
import yaml


@dataclass(frozen=True)
class BenchmarkSummary:
    total_cases: int
    pass_count: int
    fail_count: int
    warning_count: int
    pass_rate: float
    categories_covered: int


def load_benchmark_cases(cases_path: Path) -> list[dict[str, Any]]:
    payload = yaml.safe_load(cases_path.read_text(encoding="utf-8")) or {}
    cases = payload.get("cases", [])
    if not isinstance(cases, list):
        raise ValueError("cases must be a list in benchmark yaml.")
    return cases


def summarize_cases(cases: list[dict[str, Any]]) -> BenchmarkSummary:
    statuses = [str(case.get("status", "")).lower() for case in cases]
    categories = {str(case.get("category", "uncategorized")) for case in cases}
    total = len(cases)
    pass_count = statuses.count("pass")
    fail_count = statuses.count("fail")
    warning_count = statuses.count("warning")
    pass_rate = (pass_count / total) if total else 0.0
    return BenchmarkSummary(
        total_cases=total,
        pass_count=pass_count,
        fail_count=fail_count,
        warning_count=warning_count,
        pass_rate=pass_rate,
        categories_covered=len(categories),
    )


def category_breakdown(cases: list[dict[str, Any]]) -> pd.DataFrame:
    if not cases:
        return pd.DataFrame(columns=["category", "count", "pass", "fail", "warning"])
    frame = pd.DataFrame(cases)
    frame["status"] = frame["status"].str.lower()
    grouped = frame.groupby("category", dropna=False)
    rows = []
    for category, group in grouped:
        rows.append(
            {
                "category": str(category),
                "count": int(len(group)),
                "pass": int((group["status"] == "pass").sum()),
                "fail": int((group["status"] == "fail").sum()),
                "warning": int((group["status"] == "warning").sum()),
            }
        )
    return pd.DataFrame(rows).sort_values("category").reset_index(drop=True)


def write_demo_benchmark_report(
    cases_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    cases = load_benchmark_cases(cases_path)
    summary = summarize_cases(cases)
    breakdown = category_breakdown(cases)

    output_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "meta": {
            "mode": "demo",
            "is_sample": True,
            "source_cases_path": str(cases_path.as_posix()),
            "note": "Static qualitative benchmark report. No external API calls were made.",
        },
        "summary": {
            "total_cases": summary.total_cases,
            "pass_count": summary.pass_count,
            "fail_count": summary.fail_count,
            "warning_count": summary.warning_count,
            "pass_rate": round(summary.pass_rate, 4),
            "categories_covered": summary.categories_covered,
        },
        "cases": cases,
    }
    (output_dir / "demo_results.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    summary_row = pd.DataFrame(
        [
            {
                "total_cases": summary.total_cases,
                "pass_count": summary.pass_count,
                "fail_count": summary.fail_count,
                "warning_count": summary.warning_count,
                "pass_rate": summary.pass_rate,
                "categories_covered": summary.categories_covered,
            }
        ]
    )
    summary_row.to_csv(output_dir / "demo_summary.csv", index=False)

    markdown_lines = [
        "# Qualitative Case Gallery (Demo)",
        "",
        "| case_id | category | status | expected_behavior | qualitative_assessment |",
        "|---|---|---|---|---|",
    ]
    for case in cases:
        markdown_lines.append(
            f"| {case.get('case_id', '')} | {case.get('category', '')} | {case.get('status', '')} | "
            f"{case.get('expected_behavior', '')} | {case.get('qualitative_assessment', '')} |"
        )
    (output_dir / "qualitative_case_gallery.md").write_text(
        "\n".join(markdown_lines) + "\n",
        encoding="utf-8",
    )

    breakdown.to_csv(output_dir / "category_breakdown.csv", index=False)
    return report


def load_demo_report(report_path: Path) -> dict[str, Any]:
    return json.loads(report_path.read_text(encoding="utf-8"))
