from __future__ import annotations

import matplotlib
import numpy as np
import pandas as pd

from src.bayesian import beta_pdf_grid, beta_posterior


# Use a non-interactive backend so CLI scripts work in headless environments.
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_posterior_distributions(
    control_conversions: int,
    control_visitors: int,
    treatment_conversions: int,
    treatment_visitors: int,
):
    control = beta_posterior(control_conversions, control_visitors)
    treatment = beta_posterior(treatment_conversions, treatment_visitors)
    upper = max(control.mean, treatment.mean) * 2.2
    grid = np.linspace(0.0001, min(1.0, max(0.02, upper)), 500)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(grid, beta_pdf_grid(control, grid), label="Control posterior", color="#2563eb")
    ax.plot(
        grid,
        beta_pdf_grid(treatment, grid),
        label="Treatment posterior",
        color="#dc2626",
    )
    ax.axvline(control.mean, color="#2563eb", linestyle="--", linewidth=1)
    ax.axvline(treatment.mean, color="#dc2626", linestyle="--", linewidth=1)
    ax.set_title("Posterior conversion-rate distributions")
    ax.set_xlabel("Conversion rate")
    ax.set_ylabel("Density")
    ax.legend()
    ax.grid(alpha=0.2)
    fig.tight_layout()
    return fig


def plot_cumulative_conversion_rates(simulated_data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(
        simulated_data["day"],
        simulated_data["cumulative_control_rate"],
        label="Control cumulative CVR",
        color="#2563eb",
    )
    ax.plot(
        simulated_data["day"],
        simulated_data["cumulative_treatment_rate"],
        label="Treatment cumulative CVR",
        color="#dc2626",
    )
    ax.axhline(
        simulated_data["true_control_rate"].iloc[0],
        color="#2563eb",
        linestyle=":",
        linewidth=1,
    )
    ax.axhline(
        simulated_data["true_treatment_rate"].iloc[0],
        color="#dc2626",
        linestyle=":",
        linewidth=1,
    )
    ax.set_title("Cumulative conversion rates")
    ax.set_xlabel("Day")
    ax.set_ylabel("Conversion rate")
    ax.legend()
    ax.grid(alpha=0.2)
    fig.tight_layout()
    return fig


def plot_decision_over_time(decision_history: pd.DataFrame, threshold: float = 0.95):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(
        decision_history["day"],
        decision_history["posterior_probability_treatment_better"],
        color="#0f766e",
        label="P(treatment > control)",
    )
    ax.axhline(threshold, color="#16a34a", linestyle="--", linewidth=1, label="Treat wins")
    ax.axhline(
        1.0 - threshold,
        color="#9333ea",
        linestyle="--",
        linewidth=1,
        label="Control wins",
    )
    stopped = decision_history[decision_history["stopped_now"]]
    if not stopped.empty:
        stop_row = stopped.iloc[0]
        ax.scatter(
            [stop_row["day"]],
            [stop_row["posterior_probability_treatment_better"]],
            s=80,
            color="#f97316",
            zorder=5,
            label="Early stop",
        )
    ax.set_ylim(-0.02, 1.02)
    ax.set_title("Bayesian decision over time")
    ax.set_xlabel("Day")
    ax.set_ylabel("Posterior probability")
    ax.legend(loc="best")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    return fig


def plot_stopping_time_distribution(results: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(
        results["decision_day"],
        bins=min(20, max(5, int(results["decision_day"].nunique()))),
        color="#0891b2",
        edgecolor="white",
    )
    ax.axvline(
        results["max_day"].iloc[0],
        color="#111827",
        linestyle="--",
        linewidth=1,
        label="Fixed-sample horizon",
    )
    ax.set_title("Stopping time distribution")
    ax.set_xlabel("Decision day")
    ax.set_ylabel("Number of simulations")
    ax.legend()
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    return fig
