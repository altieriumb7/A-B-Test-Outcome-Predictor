from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from src.config import ExperimentConfig
from src.decision import evaluate_bayesian_over_time
from src.plotting import (
    plot_cumulative_conversion_rates,
    plot_decision_over_time,
    plot_posterior_distributions,
)
from src.simulator import simulate_ab_test


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulate a single Bayesian A/B test.")
    parser.add_argument("--baseline-rate", type=float, default=0.10)
    parser.add_argument("--treatment-rate", type=float, default=None)
    parser.add_argument("--treatment-lift", type=float, default=0.10)
    parser.add_argument("--max-sample-size", type=int, default=20_000)
    parser.add_argument("--daily-users", type=int, default=1_000)
    parser.add_argument("--traffic-split", type=float, default=0.50)
    parser.add_argument("--threshold", type=float, default=0.95)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=Path, default=Path("reports"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    treatment_lift = None if args.treatment_rate is not None else args.treatment_lift
    config = ExperimentConfig(
        baseline_conversion_rate=args.baseline_rate,
        treatment_conversion_rate=args.treatment_rate,
        treatment_lift=treatment_lift,
        max_sample_size=args.max_sample_size,
        daily_users=args.daily_users,
        traffic_split=args.traffic_split,
        random_seed=args.seed,
    )
    output_dir = args.output_dir
    figures_dir = output_dir / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    simulated = simulate_ab_test(config)
    decisions = evaluate_bayesian_over_time(simulated, threshold=args.threshold)
    simulated.to_csv(output_dir / "single_experiment_daily_data.csv", index=False)
    decisions.to_csv(output_dir / "single_experiment_decisions.csv", index=False)

    final = simulated.iloc[-1]
    figures = {
        "posterior_distributions.png": plot_posterior_distributions(
            int(final["cumulative_control_conversions"]),
            int(final["cumulative_control_users"]),
            int(final["cumulative_treatment_conversions"]),
            int(final["cumulative_treatment_users"]),
        ),
        "cumulative_conversion_rates.png": plot_cumulative_conversion_rates(simulated),
        "decision_over_time.png": plot_decision_over_time(decisions, threshold=args.threshold),
    }
    for filename, fig in figures.items():
        fig.savefig(figures_dir / filename, dpi=150)
        plt.close(fig)

    stopped = decisions[decisions["stopped_now"]]
    if stopped.empty:
        print("No Bayesian early stop before the fixed-sample horizon.")
    else:
        row = stopped.iloc[0]
        print(
            "Bayesian decision: "
            f"{row['decision']} on day {int(row['day'])} "
            f"at posterior probability {row['posterior_probability_treatment_better']:.3f}."
        )
    print(f"Saved outputs to {output_dir.resolve()}")


if __name__ == "__main__":
    main()
