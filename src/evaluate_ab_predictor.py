from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.evaluation import run_experiment_batch, summarize_results
from src.plotting import plot_stopping_time_distribution
from src.scenarios import PRELOADED_SCENARIOS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate Bayesian early stopping across simulated experiments."
    )
    parser.add_argument("--n-experiments", type=int, default=100)
    parser.add_argument("--threshold", type=float, default=0.95)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--output-dir", type=Path, default=Path("reports"))
    return parser.parse_args()


def _write_markdown_report(summary: pd.DataFrame, output_path: Path) -> None:
    rounded = summary.copy()
    numeric_columns = rounded.select_dtypes(include="number").columns
    rounded[numeric_columns] = rounded[numeric_columns].round(4)
    table = rounded.to_string(index=False)
    output_path.write_text(
        "# Evaluation Report\n\n"
        "This report is generated from Monte Carlo simulations. Results depend on "
        "the configured effect sizes, traffic, stopping threshold, and random seed.\n\n"
        "```text\n"
        + table
        + "\n```\n",
        encoding="utf-8",
    )


def main() -> None:
    args = parse_args()
    output_dir = args.output_dir
    figures_dir = output_dir / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    all_results = []
    all_summaries = []
    for scenario_name, config in PRELOADED_SCENARIOS.items():
        results = run_experiment_batch(
            config=config,
            n_experiments=args.n_experiments,
            bayesian_threshold=args.threshold,
            frequentist_alpha=args.alpha,
        )
        results.insert(0, "scenario", scenario_name)
        summary = summarize_results(results)
        summary.insert(0, "scenario", scenario_name)
        all_results.append(results)
        all_summaries.append(summary)

        fig = plot_stopping_time_distribution(results)
        safe_name = scenario_name.lower().replace(" ", "_")
        fig.savefig(figures_dir / f"stopping_time_distribution_{safe_name}.png", dpi=150)
        plt.close(fig)

    combined_results = pd.concat(all_results, ignore_index=True)
    combined_summary = pd.concat(all_summaries, ignore_index=True)
    combined_results.to_csv(output_dir / "simulation_results.csv", index=False)
    combined_summary.to_csv(output_dir / "evaluation_summary.csv", index=False)
    _write_markdown_report(combined_summary, output_dir / "evaluation_report.md")

    print(combined_summary.round(4).to_string(index=False))
    print(f"Saved evaluation outputs to {output_dir.resolve()}")


if __name__ == "__main__":
    main()
