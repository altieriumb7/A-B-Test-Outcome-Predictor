from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from src.benchmark import write_demo_benchmark_report


def live_execution_allowed(
    demo_mode: bool,
    allow_live_runs: bool,
    api_key_present: bool,
) -> bool:
    return (not demo_mode) and allow_live_runs and api_key_present


def run_from_config(config_path: Path) -> dict[str, Any]:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    mode = str(config.get("mode", "demo")).lower()
    cases_path = Path(str(config.get("cases_path", "benchmarks/qualitative_redteam_cases.yaml")))
    output_dir = Path(str(config.get("output_dir", "reports/demo_benchmark")))

    if mode != "demo":
        raise ValueError(
            "Only deterministic demo mode is supported by repository artifacts."
        )

    return write_demo_benchmark_report(cases_path=cases_path, output_dir=output_dir)
