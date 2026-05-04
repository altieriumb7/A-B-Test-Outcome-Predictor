from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentConfig:
    """Configuration for one simulated A/B experiment."""

    baseline_conversion_rate: float = 0.10
    treatment_conversion_rate: float | None = None
    treatment_lift: float | None = 0.10
    max_sample_size: int = 20_000
    daily_users: int = 1_000
    traffic_split: float = 0.50
    random_seed: int | None = 42

    def __post_init__(self) -> None:
        if self.treatment_conversion_rate is not None and self.treatment_lift is not None:
            raise ValueError(
                "Provide either treatment_conversion_rate or treatment_lift, not both."
            )
        if not 0 < self.baseline_conversion_rate < 1:
            raise ValueError("baseline_conversion_rate must be between 0 and 1.")
        if self.treatment_conversion_rate is not None and not 0 <= self.treatment_conversion_rate <= 1:
            raise ValueError("treatment_conversion_rate must be between 0 and 1.")
        if self.treatment_lift is not None and self.treatment_lift <= -1:
            raise ValueError("treatment_lift must be greater than -100%.")
        if self.max_sample_size <= 1:
            raise ValueError("max_sample_size must be greater than 1.")
        if self.daily_users <= 1:
            raise ValueError("daily_users must be greater than 1.")
        if not 0 < self.traffic_split < 1:
            raise ValueError("traffic_split must be between 0 and 1.")
        if not 0 <= self.treatment_rate <= 1:
            raise ValueError("Resolved treatment conversion rate must be between 0 and 1.")

    @property
    def treatment_rate(self) -> float:
        if self.treatment_conversion_rate is not None:
            return self.treatment_conversion_rate
        lift = 0.0 if self.treatment_lift is None else self.treatment_lift
        return self.baseline_conversion_rate * (1.0 + lift)

    @property
    def true_lift(self) -> float:
        return (self.treatment_rate / self.baseline_conversion_rate) - 1.0
