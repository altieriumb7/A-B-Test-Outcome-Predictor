from __future__ import annotations

from src.config import ExperimentConfig


PRELOADED_SCENARIOS = {
    "Moderate positive lift": ExperimentConfig(
        baseline_conversion_rate=0.10,
        treatment_lift=0.10,
        max_sample_size=20_000,
        daily_users=1_000,
        traffic_split=0.50,
        random_seed=42,
    ),
    "No true lift": ExperimentConfig(
        baseline_conversion_rate=0.10,
        treatment_lift=0.0,
        max_sample_size=20_000,
        daily_users=1_000,
        traffic_split=0.50,
        random_seed=99,
    ),
    "Negative treatment effect": ExperimentConfig(
        baseline_conversion_rate=0.10,
        treatment_lift=-0.08,
        max_sample_size=20_000,
        daily_users=1_000,
        traffic_split=0.50,
        random_seed=123,
    ),
}
