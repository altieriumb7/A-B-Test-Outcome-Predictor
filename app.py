from __future__ import annotations

from dataclasses import replace

import pandas as pd
import streamlit as st

from src.config import ExperimentConfig
from src.decision import evaluate_bayesian_over_time, first_bayesian_decision
from src.evaluation import run_experiment_batch, summarize_results
from src.frequentist import fixed_sample_decision
from src.plotting import (
    plot_cumulative_conversion_rates,
    plot_decision_over_time,
    plot_posterior_distributions,
    plot_stopping_time_distribution,
)
from src.scenarios import PRELOADED_SCENARIOS
from src.simulator import simulate_ab_test


st.set_page_config(
    page_title="Bayesian A/B Test Outcome Predictor",
    page_icon="AB",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def run_single_simulation(config_values: tuple, threshold: float):
    config = ExperimentConfig(*config_values)
    simulated = simulate_ab_test(config)
    decisions = evaluate_bayesian_over_time(simulated, threshold=threshold)
    return simulated, decisions


@st.cache_data(show_spinner=False)
def run_batch_simulations(config_values: tuple, threshold: float, n_experiments: int):
    config = ExperimentConfig(*config_values)
    results = run_experiment_batch(
        config=config,
        n_experiments=n_experiments,
        bayesian_threshold=threshold,
    )
    summary = summarize_results(results)
    return results, summary


def config_to_tuple(config: ExperimentConfig) -> tuple:
    return (
        config.baseline_conversion_rate,
        config.treatment_conversion_rate,
        config.treatment_lift,
        config.max_sample_size,
        config.daily_users,
        config.traffic_split,
        config.random_seed,
    )


def metric_card(label: str, value: str) -> None:
    st.metric(label=label, value=value)


st.title("Bayesian A/B Test Outcome Predictor")

with st.sidebar:
    st.header("Experiment Setup")
    scenario_name = st.selectbox(
        "Preloaded scenario",
        list(PRELOADED_SCENARIOS.keys()),
        index=0,
    )
    scenario = PRELOADED_SCENARIOS[scenario_name]

    baseline_rate = st.slider(
        "Baseline conversion rate",
        min_value=0.01,
        max_value=0.50,
        value=float(scenario.baseline_conversion_rate),
        step=0.005,
        format="%.3f",
    )
    effect_mode = st.radio("Treatment input", ["Relative lift", "Conversion rate"])
    if effect_mode == "Relative lift":
        lift_pct = st.slider(
            "Treatment lift",
            min_value=-50.0,
            max_value=100.0,
            value=float(scenario.true_lift * 100.0),
            step=1.0,
            format="%.0f%%",
        )
        treatment_rate = None
        treatment_lift = lift_pct / 100.0
    else:
        resolved_rate = scenario.treatment_rate
        treatment_rate = st.slider(
            "Treatment conversion rate",
            min_value=0.001,
            max_value=0.75,
            value=float(min(0.75, max(0.001, resolved_rate))),
            step=0.005,
            format="%.3f",
        )
        treatment_lift = None

    daily_users = st.number_input(
        "Daily traffic",
        min_value=100,
        max_value=100_000,
        value=int(scenario.daily_users),
        step=100,
    )
    max_sample_size = st.number_input(
        "Maximum sample size",
        min_value=500,
        max_value=1_000_000,
        value=int(scenario.max_sample_size),
        step=500,
    )
    threshold = st.slider(
        "Bayesian stopping threshold",
        min_value=0.80,
        max_value=0.995,
        value=0.95,
        step=0.005,
        format="%.3f",
    )
    random_seed = st.number_input(
        "Random seed",
        min_value=0,
        max_value=1_000_000,
        value=int(scenario.random_seed or 42),
        step=1,
    )
    n_experiments = st.slider(
        "Simulations for stopping distribution",
        min_value=25,
        max_value=500,
        value=100,
        step=25,
    )
    traffic_split = st.slider(
        "Treatment traffic split",
        min_value=0.10,
        max_value=0.90,
        value=float(scenario.traffic_split),
        step=0.05,
    )

config = ExperimentConfig(
    baseline_conversion_rate=baseline_rate,
    treatment_conversion_rate=treatment_rate,
    treatment_lift=treatment_lift,
    max_sample_size=int(max_sample_size),
    daily_users=int(daily_users),
    traffic_split=traffic_split,
    random_seed=int(random_seed),
)

simulated_data, decision_history = run_single_simulation(config_to_tuple(config), threshold)
batch_results, summary = run_batch_simulations(
    config_to_tuple(config),
    threshold,
    int(n_experiments),
)
first_decision = first_bayesian_decision(decision_history)
final_row = simulated_data.iloc[-1]
frequentist = fixed_sample_decision(
    control_conversions=int(final_row["cumulative_control_conversions"]),
    control_visitors=int(final_row["cumulative_control_users"]),
    treatment_conversions=int(final_row["cumulative_treatment_conversions"]),
    treatment_visitors=int(final_row["cumulative_treatment_users"]),
)

days_saved = int(final_row["day"]) - int(first_decision["decision_day"])
sample_saved = int(final_row["cumulative_total_users"]) - int(
    first_decision["decision_sample_size"]
)
saved_pct = sample_saved / int(final_row["cumulative_total_users"])

top = st.columns(5)
with top[0]:
    metric_card("P(treatment > control)", f"{first_decision['posterior_probability']:.1%}")
with top[1]:
    metric_card("Bayesian decision", str(first_decision["bayesian_decision"]).title())
with top[2]:
    metric_card("Decision day", f"{int(first_decision['decision_day'])}")
with top[3]:
    metric_card("Estimated sample saved", f"{sample_saved:,} ({saved_pct:.1%})")
with top[4]:
    metric_card("Frequentist decision", frequentist.decision.title())

tabs = st.tabs(["Single Run", "Evaluation", "Assumptions"])

with tabs[0]:
    left, right = st.columns(2)
    with left:
        st.pyplot(
            plot_posterior_distributions(
                int(final_row["cumulative_control_conversions"]),
                int(final_row["cumulative_control_users"]),
                int(final_row["cumulative_treatment_conversions"]),
                int(final_row["cumulative_treatment_users"]),
            )
        )
    with right:
        st.pyplot(plot_decision_over_time(decision_history, threshold=threshold))
    st.pyplot(plot_cumulative_conversion_rates(simulated_data))

    comparison = pd.DataFrame(
        [
            {
                "method": "Bayesian early stopping",
                "decision": first_decision["bayesian_decision"],
                "decision_day": first_decision["decision_day"],
                "sample_used": first_decision["decision_sample_size"],
                "posterior_probability": first_decision["posterior_probability"],
            },
            {
                "method": "Fixed-sample frequentist",
                "decision": frequentist.decision,
                "decision_day": int(final_row["day"]),
                "sample_used": int(final_row["cumulative_total_users"]),
                "posterior_probability": None,
            },
        ]
    )
    st.dataframe(comparison, use_container_width=True, hide_index=True)

with tabs[1]:
    st.pyplot(plot_stopping_time_distribution(batch_results))
    formatted_summary = summary.copy()
    numeric_cols = formatted_summary.select_dtypes(include="number").columns
    formatted_summary[numeric_cols] = formatted_summary[numeric_cols].round(4)
    st.dataframe(formatted_summary, use_container_width=True, hide_index=True)

    bayes_row = summary[summary["method"] == "Bayesian early stopping"].iloc[0]
    fixed_row = summary[summary["method"] == "Fixed-sample frequentist"].iloc[0]
    st.write(
        "Across the simulated batch, Bayesian early stopping used "
        f"{bayes_row['average_sample_size_used']:.0f} users on average versus "
        f"{fixed_row['average_sample_size_used']:.0f} for the fixed-sample test. "
        "The false-positive and false-negative rates above are empirical estimates "
        "from this configured simulation, not universal guarantees."
    )

with tabs[2]:
    st.subheader("Modeling Assumptions")
    st.write(
        "Conversions are simulated as independent Bernoulli trials with stationary "
        "conversion rates. The Bayesian model uses independent Beta(1, 1) priors "
        "for control and treatment conversion rates."
    )
    st.subheader("Early Stopping Risks")
    st.write(
        "Early stopping can reduce average sample usage, but it can also increase "
        "decision volatility when traffic is low, effects are tiny, conversion rates "
        "drift over time, or the stopping threshold is too permissive. This dashboard "
        "is intended for simulation-based comparison, not as proof that Bayesian "
        "monitoring is always better than a classical fixed-sample design."
    )
    st.subheader("Frequentist Baseline")
    st.write(
        "The fixed-sample baseline is a pooled two-proportion z-test evaluated only "
        "at the planned maximum sample size with alpha = 0.05."
    )
