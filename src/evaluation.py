from __future__ import annotations

from dataclasses import replace

import pandas as pd

from src.config import ExperimentConfig
from src.decision import evaluate_bayesian_over_time, first_bayesian_decision
from src.frequentist import fixed_sample_decision
from src.simulator import simulate_ab_test


def evaluate_single_experiment(
    config: ExperimentConfig,
    experiment_id: int = 0,
    bayesian_threshold: float = 0.95,
    frequentist_alpha: float = 0.05,
    min_visitors_per_arm: int = 30,
) -> dict[str, float | int | str | bool]:
    simulated = simulate_ab_test(config)
    decision_history = evaluate_bayesian_over_time(
        simulated,
        threshold=bayesian_threshold,
        min_visitors_per_arm=min_visitors_per_arm,
    )
    bayesian = first_bayesian_decision(decision_history)
    final = simulated.iloc[-1]
    frequentist = fixed_sample_decision(
        control_conversions=int(final["cumulative_control_conversions"]),
        control_visitors=int(final["cumulative_control_users"]),
        treatment_conversions=int(final["cumulative_treatment_conversions"]),
        treatment_visitors=int(final["cumulative_treatment_users"]),
        alpha=frequentist_alpha,
    )

    max_day = int(final["day"])
    max_sample = int(final["cumulative_total_users"])
    return {
        "experiment_id": experiment_id,
        "true_control_rate": config.baseline_conversion_rate,
        "true_treatment_rate": config.treatment_rate,
        "true_lift": config.true_lift,
        "max_day": max_day,
        "max_sample_size": max_sample,
        **bayesian,
        "sample_size_saved": max_sample - int(bayesian["decision_sample_size"]),
        "days_saved": max_day - int(bayesian["decision_day"]),
        "frequentist_decision": frequentist.decision,
        "frequentist_p_value": frequentist.p_value,
        "frequentist_z_statistic": frequentist.z_statistic,
        "frequentist_control_rate": frequentist.control_rate,
        "frequentist_treatment_rate": frequentist.treatment_rate,
    }


def run_experiment_batch(
    config: ExperimentConfig,
    n_experiments: int = 100,
    bayesian_threshold: float = 0.95,
    frequentist_alpha: float = 0.05,
    min_visitors_per_arm: int = 30,
) -> pd.DataFrame:
    """Run many independent simulations by varying the random seed."""
    rows = []
    base_seed = 0 if config.random_seed is None else config.random_seed
    for experiment_id in range(n_experiments):
        experiment_config = replace(config, random_seed=base_seed + experiment_id)
        rows.append(
            evaluate_single_experiment(
                experiment_config,
                experiment_id=experiment_id,
                bayesian_threshold=bayesian_threshold,
                frequentist_alpha=frequentist_alpha,
                min_visitors_per_arm=min_visitors_per_arm,
            )
        )
    return pd.DataFrame(rows)


def _is_correct_decision(decision: str, true_lift: float) -> bool:
    if true_lift > 0:
        return decision == "treatment"
    if true_lift < 0:
        return decision == "control"
    return decision == "inconclusive"


def _false_positive(decision: str, true_lift: float) -> bool:
    return true_lift <= 0 and decision == "treatment"


def _false_negative(decision: str, true_lift: float) -> bool:
    return true_lift > 0 and decision != "treatment"


def compute_method_metrics(
    results: pd.DataFrame,
    method_name: str,
    decision_column: str,
    day_column: str,
    sample_column: str,
) -> dict[str, float | str]:
    if results.empty:
        raise ValueError("results cannot be empty.")

    decisions = results[decision_column]
    true_lifts = results["true_lift"]
    saved_samples = results["max_sample_size"] - results[sample_column]
    saved_days = results["max_day"] - results[day_column]
    positive_effects = results[true_lifts > 0]
    non_positive_effects = results[true_lifts <= 0]

    if positive_effects.empty:
        false_negative_rate = 0.0
    else:
        false_negative_rate = float(
            [
                _false_negative(row[decision_column], row["true_lift"])
                for _, row in positive_effects.iterrows()
            ].count(True)
            / len(positive_effects)
        )

    if non_positive_effects.empty:
        false_positive_rate = 0.0
    else:
        false_positive_rate = float(
            [
                _false_positive(row[decision_column], row["true_lift"])
                for _, row in non_positive_effects.iterrows()
            ].count(True)
            / len(non_positive_effects)
        )

    correct = [
        _is_correct_decision(decision, true_lift)
        for decision, true_lift in zip(decisions, true_lifts, strict=True)
    ]

    return {
        "method": method_name,
        "n_experiments": float(len(results)),
        "average_time_to_decision_days": float(results[day_column].mean()),
        "average_sample_size_used": float(results[sample_column].mean()),
        "average_sample_size_saved": float(saved_samples.mean()),
        "average_days_saved": float(saved_days.mean()),
        "sample_size_saved_pct": float(saved_samples.sum() / results["max_sample_size"].sum()),
        "false_positive_rate": false_positive_rate,
        "false_negative_rate": false_negative_rate,
        "probability_correct_decision": float(sum(correct) / len(correct)),
        "treatment_winner_rate": float((decisions == "treatment").mean()),
        "control_winner_rate": float((decisions == "control").mean()),
        "inconclusive_rate": float((decisions == "inconclusive").mean()),
    }


def summarize_results(results: pd.DataFrame) -> pd.DataFrame:
    """Compare Bayesian early stopping against fixed-sample frequentist testing."""
    comparison = results.copy()
    comparison["frequentist_day"] = comparison["max_day"]
    comparison["frequentist_sample_size"] = comparison["max_sample_size"]
    metrics = [
        compute_method_metrics(
            comparison,
            method_name="Bayesian early stopping",
            decision_column="bayesian_decision",
            day_column="decision_day",
            sample_column="decision_sample_size",
        ),
        compute_method_metrics(
            comparison,
            method_name="Fixed-sample frequentist",
            decision_column="frequentist_decision",
            day_column="frequentist_day",
            sample_column="frequentist_sample_size",
        ),
    ]
    return pd.DataFrame(metrics)
