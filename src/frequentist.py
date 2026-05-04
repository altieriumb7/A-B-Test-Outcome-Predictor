from __future__ import annotations

import math
from dataclasses import dataclass

from src.bayesian import normal_cdf


@dataclass(frozen=True)
class ProportionTestResult:
    z_statistic: float
    p_value: float
    decision: str
    control_rate: float
    treatment_rate: float


def two_proportion_z_test(
    control_conversions: int,
    control_visitors: int,
    treatment_conversions: int,
    treatment_visitors: int,
    alternative: str = "two-sided",
) -> tuple[float, float]:
    """Pooled two-proportion z-test for conversion rates."""
    if alternative not in {"two-sided", "greater", "less"}:
        raise ValueError("alternative must be 'two-sided', 'greater', or 'less'.")
    if control_visitors <= 0 or treatment_visitors <= 0:
        raise ValueError("Both arms must have positive visitor counts.")
    if not 0 <= control_conversions <= control_visitors:
        raise ValueError("Invalid control conversions.")
    if not 0 <= treatment_conversions <= treatment_visitors:
        raise ValueError("Invalid treatment conversions.")

    control_rate = control_conversions / control_visitors
    treatment_rate = treatment_conversions / treatment_visitors
    pooled = (control_conversions + treatment_conversions) / (
        control_visitors + treatment_visitors
    )
    standard_error = math.sqrt(
        pooled * (1.0 - pooled) * (1.0 / control_visitors + 1.0 / treatment_visitors)
    )

    if standard_error == 0:
        z_statistic = 0.0 if treatment_rate == control_rate else math.inf
    else:
        z_statistic = (treatment_rate - control_rate) / standard_error

    if alternative == "greater":
        p_value = 1.0 - normal_cdf(z_statistic)
    elif alternative == "less":
        p_value = normal_cdf(z_statistic)
    else:
        tail = min(normal_cdf(z_statistic), 1.0 - normal_cdf(z_statistic))
        p_value = min(1.0, 2.0 * tail)

    return z_statistic, float(max(0.0, min(1.0, p_value)))


def fixed_sample_decision(
    control_conversions: int,
    control_visitors: int,
    treatment_conversions: int,
    treatment_visitors: int,
    alpha: float = 0.05,
) -> ProportionTestResult:
    """Return the fixed-sample frequentist decision at the planned sample size."""
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1.")

    z_statistic, p_value = two_proportion_z_test(
        control_conversions=control_conversions,
        control_visitors=control_visitors,
        treatment_conversions=treatment_conversions,
        treatment_visitors=treatment_visitors,
        alternative="two-sided",
    )
    control_rate = control_conversions / control_visitors
    treatment_rate = treatment_conversions / treatment_visitors

    if p_value < alpha and treatment_rate > control_rate:
        decision = "treatment"
    elif p_value < alpha and treatment_rate < control_rate:
        decision = "control"
    else:
        decision = "inconclusive"

    return ProportionTestResult(
        z_statistic=z_statistic,
        p_value=p_value,
        decision=decision,
        control_rate=control_rate,
        treatment_rate=treatment_rate,
    )
