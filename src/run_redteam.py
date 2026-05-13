from __future__ import annotations

import argparse
from pathlib import Path

from src.runner import run_from_config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run qualitative red-team demo benchmark from config."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("evals/config.yaml"),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_from_config(args.config)
    print(
        "Completed run in mode="
        f"{result['meta']['mode']} with {result['summary']['total_cases']} cases."
    )


if __name__ == "__main__":
    main()
