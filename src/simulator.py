from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import ExperimentConfig


def _allocate_daily_users(total_users: int, traffic_split: float) -> tuple[int, int]:
    treatment_users = int(round(total_users * traffic_split))
    if total_users >= 2:
        treatment_users = min(total_users - 1, max(1, treatment_users))
    control_users = total_users - treatment_users
    return control_users, treatment_users


def simulate_ab_test(config: ExperimentConfig) -> pd.DataFrame:
    """Simulate daily A/B test traffic and conversions through max sample size."""
    rng = np.random.default_rng(config.random_seed)
    rows: list[dict[str, float | int]] = []
    cumulative_sample = 0
    day = 0

    while cumulative_sample < config.max_sample_size:
        day += 1
        users_today = min(config.daily_users, config.max_sample_size - cumulative_sample)
        control_users, treatment_users = _allocate_daily_users(
            users_today, config.traffic_split
        )
        control_conversions = int(
            rng.binomial(control_users, config.baseline_conversion_rate)
        )
        treatment_conversions = int(
            rng.binomial(treatment_users, config.treatment_rate)
        )

        rows.append(
            {
                "day": day,
                "control_users": control_users,
                "treatment_users": treatment_users,
                "control_conversions": control_conversions,
                "treatment_conversions": treatment_conversions,
                "true_control_rate": config.baseline_conversion_rate,
                "true_treatment_rate": config.treatment_rate,
                "true_lift": config.true_lift,
            }
        )
        cumulative_sample += users_today

    df = pd.DataFrame(rows)
    cumulative_columns = [
        "control_users",
        "treatment_users",
        "control_conversions",
        "treatment_conversions",
    ]
    for column in cumulative_columns:
        df[f"cumulative_{column}"] = df[column].cumsum()

    df["cumulative_total_users"] = (
        df["cumulative_control_users"] + df["cumulative_treatment_users"]
    )
    df["cumulative_control_rate"] = (
        df["cumulative_control_conversions"] / df["cumulative_control_users"]
    )
    df["cumulative_treatment_rate"] = (
        df["cumulative_treatment_conversions"] / df["cumulative_treatment_users"]
    )
    df["observed_lift"] = (
        df["cumulative_treatment_rate"] / df["cumulative_control_rate"] - 1.0
    )
    return df
