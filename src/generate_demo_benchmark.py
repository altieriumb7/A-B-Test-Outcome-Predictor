from __future__ import annotations

import argparse
from pathlib import Path

from src.benchmark import write_demo_benchmark_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate deterministic demo benchmark artifacts."
    )
    parser.add_argument(
        "--cases-path",
        type=Path,
        default=Path("benchmarks/qualitative_redteam_cases.yaml"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reports/demo_benchmark"),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = write_demo_benchmark_report(args.cases_path, args.output_dir)
    print(
        "Generated demo benchmark report with "
        f"{report['summary']['total_cases']} cases at {args.output_dir.resolve()}"
    )


if __name__ == "__main__":
    main()
