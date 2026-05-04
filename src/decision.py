from __future__ import annotations

import pandas as pd

from src.bayesian import posterior_probability_treatment_better


def early_stopping_decision(
    probability_treatment_better: float,
    threshold: float = 0.95,
) -> str:
    """Map posterior confidence to a symmetric early-stopping decision."""
    if not 0.5 < threshold < 1.0:
        raise ValueError("threshold must be between 0.5 and 1.0.")
    if probability_treatment_better >= threshold:
        return "treatment"
    if probability_treatment_better <= 1.0 - threshold:
        return "control"
    return "continue"


def evaluate_bayesian_over_time(
    simulated_data: pd.DataFrame,
    threshold: float = 0.95,
    min_visitors_per_arm: int = 30,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
) -> pd.DataFrame:
    """Add posterior probabilities and early-stopping decisions to a simulation."""
    rows: list[dict[str, float | int | str | bool]] = []
    has_stopped = False

    for _, row in simulated_data.iterrows():
        control_visitors = int(row["cumulative_control_users"])
        treatment_visitors = int(row["cumulative_treatment_users"])
        control_conversions = int(row["cumulative_control_conversions"])
        treatment_conversions = int(row["cumulative_treatment_conversions"])
        enough_data = (
            control_visitors >= min_visitors_per_arm
            and treatment_visitors >= min_visitors_per_arm
        )

        probability = posterior_probability_treatment_better(
            control_conversions=control_conversions,
            control_visitors=control_visitors,
            treatment_conversions=treatment_conversions,
            treatment_visitors=treatment_visitors,
            alpha_prior=alpha_prior,
            beta_prior=beta_prior,
        )
        decision = (
            early_stopping_decision(probability, threshold=threshold)
            if enough_data
            else "continue"
        )

        stopped_now = (not has_stopped) and decision != "continue"
        if stopped_now:
            has_stopped = True

        rows.append(
            {
                "day": int(row["day"]),
                "cumulative_total_users": int(row["cumulative_total_users"]),
                "posterior_probability_treatment_better": probability,
                "decision": decision,
                "stopped_now": stopped_now,
                "has_stopped": has_stopped,
            }
        )

    return pd.DataFrame(rows)


def first_bayesian_decision(decision_history: pd.DataFrame) -> dict[str, float | int | str | bool]:
    """Return the first early decision, or an inconclusive fixed-horizon result."""
    stopped = decision_history[decision_history["stopped_now"]]
    if not stopped.empty:
        row = stopped.iloc[0]
        return {
            "bayesian_decision": str(row["decision"]),
            "decision_day": int(row["day"]),
            "decision_sample_size": int(row["cumulative_total_users"]),
            "posterior_probability": float(
                row["posterior_probability_treatment_better"]
            ),
            "stopped_early": True,
        }

    final = decision_history.iloc[-1]
    return {
        "bayesian_decision": "inconclusive",
        "decision_day": int(final["day"]),
        "decision_sample_size": int(final["cumulative_total_users"]),
        "posterior_probability": float(final["posterior_probability_treatment_better"]),
        "stopped_early": False,
    }
