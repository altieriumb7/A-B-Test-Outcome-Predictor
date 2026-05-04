from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class BetaPosterior:
    alpha: float
    beta: float

    @property
    def mean(self) -> float:
        return self.alpha / (self.alpha + self.beta)

    @property
    def variance(self) -> float:
        total = self.alpha + self.beta
        return (self.alpha * self.beta) / (total * total * (total + 1.0))


def beta_posterior(
    conversions: int,
    visitors: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
) -> BetaPosterior:
    """Return the Beta posterior for a binomial conversion process."""
    if conversions < 0 or visitors < 0:
        raise ValueError("conversions and visitors must be non-negative.")
    if conversions > visitors:
        raise ValueError("conversions cannot exceed visitors.")
    if alpha_prior <= 0 or beta_prior <= 0:
        raise ValueError("Beta prior parameters must be positive.")
    return BetaPosterior(
        alpha=alpha_prior + conversions,
        beta=beta_prior + visitors - conversions,
    )


def log_beta(a: float, b: float) -> float:
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _is_positive_integer(value: float) -> bool:
    return value > 0 and abs(value - round(value)) < 1e-10


def _logsumexp(values: list[float]) -> float:
    max_value = max(values)
    return max_value + math.log(sum(math.exp(value - max_value) for value in values))


def beta_greater_probability(
    treatment: BetaPosterior,
    control: BetaPosterior,
    method: str = "auto",
    exact_alpha_limit: int = 3_000,
) -> float:
    """Compute P(treatment conversion rate > control conversion rate).

    With the default Beta(1, 1) prior and integer observations, posterior alpha
    parameters are integers and an exact finite-sum solution is available.
    For very large alpha values, a normal approximation keeps dashboards fast.
    """
    if method not in {"auto", "exact", "normal"}:
        raise ValueError("method must be 'auto', 'exact', or 'normal'.")

    can_use_exact = _is_positive_integer(treatment.alpha)
    use_exact = method == "exact" or (
        method == "auto" and can_use_exact and treatment.alpha <= exact_alpha_limit
    )

    if use_exact and not can_use_exact:
        raise ValueError("Exact probability requires an integer treatment alpha.")

    if use_exact:
        alpha_t = int(round(treatment.alpha))
        beta_t = treatment.beta
        alpha_c = control.alpha
        beta_c = control.beta
        log_terms = [
            log_beta(alpha_c + i, beta_t + beta_c)
            - math.log(beta_t + i)
            - log_beta(1 + i, beta_t)
            - log_beta(alpha_c, beta_c)
            for i in range(alpha_t)
        ]
        probability = math.exp(_logsumexp(log_terms))
    else:
        mean_diff = treatment.mean - control.mean
        variance = treatment.variance + control.variance
        probability = normal_cdf(mean_diff / math.sqrt(variance)) if variance > 0 else 0.5

    return float(min(1.0, max(0.0, probability)))


def beta_pdf_grid(posterior: BetaPosterior, grid: np.ndarray) -> np.ndarray:
    """Evaluate a Beta density on a grid without requiring SciPy."""
    clipped = np.clip(grid, 1e-9, 1.0 - 1e-9)
    log_density = (
        (posterior.alpha - 1.0) * np.log(clipped)
        + (posterior.beta - 1.0) * np.log1p(-clipped)
        - log_beta(posterior.alpha, posterior.beta)
    )
    return np.exp(log_density)


def posterior_probability_treatment_better(
    control_conversions: int,
    control_visitors: int,
    treatment_conversions: int,
    treatment_visitors: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
    method: str = "auto",
) -> float:
    control = beta_posterior(
        conversions=control_conversions,
        visitors=control_visitors,
        alpha_prior=alpha_prior,
        beta_prior=beta_prior,
    )
    treatment = beta_posterior(
        conversions=treatment_conversions,
        visitors=treatment_visitors,
        alpha_prior=alpha_prior,
        beta_prior=beta_prior,
    )
    return beta_greater_probability(treatment=treatment, control=control, method=method)
