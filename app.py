from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.benchmark import category_breakdown, load_demo_report, write_demo_benchmark_report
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
from src.runtime_settings import load_runtime_settings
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


@st.cache_data(show_spinner=False)
def ensure_demo_benchmark(cases_path: str, output_dir: str) -> dict:
    return write_demo_benchmark_report(Path(cases_path), Path(output_dir))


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


runtime = load_runtime_settings()
reports_dir = Path(runtime.reports_dir)
default_demo_report_dir = reports_dir / "demo_benchmark"
default_demo_report_json = default_demo_report_dir / "demo_results.json"
default_cases_path = Path("benchmarks/qualitative_redteam_cases.yaml")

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

    st.divider()
    st.header("Runtime Settings")
    st.write(f"Current mode: `{runtime.current_mode}`")
    st.write(f"DEMO_MODE: `{runtime.demo_mode}`")
    st.write(f"ALLOW_LIVE_RUNS: `{runtime.allow_live_runs}`")
    st.write(f"OPENAI_API_KEY present: `{runtime.env_api_key_present}`")
    st.write(f"DEFAULT_CONFIG_PATH: `{runtime.default_config_path}`")
    st.write(f"REPORTS_DIR: `{runtime.reports_dir}`")
    st.write(f"BENCHMARK_MODE: `{runtime.benchmark_mode}`")

    live_key_disabled = runtime.demo_mode or (not runtime.allow_live_runs)
    st.session_state["session_openai_key"] = st.text_input(
        "Session API key for live tests (optional, not persisted)",
        value=st.session_state.get("session_openai_key", ""),
        type="password",
        disabled=live_key_disabled,
        help="Used only in current session. Never written to disk.",
    )
    if live_key_disabled:
        st.caption("Enable with DEMO_MODE=false and ALLOW_LIVE_RUNS=true.")

    config_options = sorted(str(path.as_posix()) for path in Path("evals").glob("*.yaml"))
    default_config = runtime.default_config_path if runtime.default_config_path in config_options else (
        config_options[0] if config_options else runtime.default_config_path
    )
    selected_config_path = st.selectbox(
        "Current selected config file",
        options=config_options if config_options else [runtime.default_config_path],
        index=(config_options.index(default_config) if config_options else 0),
    )

    report_candidates = sorted(
        str(path.as_posix()) for path in reports_dir.rglob("demo_results.json")
    )
    if str(default_demo_report_json.as_posix()) not in report_candidates and default_demo_report_json.exists():
        report_candidates.append(str(default_demo_report_json.as_posix()))
        report_candidates = sorted(report_candidates)

    selected_report_path = st.selectbox(
        "Current selected report/benchmark result",
        options=report_candidates if report_candidates else [str(default_demo_report_json.as_posix())],
        index=0,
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

tabs = st.tabs(["Single Run", "Evaluation", "Benchmark & Qualitative Evaluation", "Assumptions"])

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
    if runtime.demo_mode:
        st.info(
            "Public demo mode: live model calls are disabled. This demo uses sample "
            "benchmark reports. Clone the repo and set OPENAI_API_KEY to run full "
            "evaluations."
        )
    elif runtime.allow_live_runs:
        key_available = runtime.env_api_key_present or bool(st.session_state.get("session_openai_key"))
        if not key_available:
            st.warning(
                "Live mode is enabled but no API key is available. Provide OPENAI_API_KEY "
                "or a session-only key in the sidebar."
            )
        st.warning(
            "Live benchmark runs may consume API credits. Current repository artifacts "
            "ship deterministic demo benchmark generation by default."
        )
    else:
        st.warning("Live runs are disabled (ALLOW_LIVE_RUNS=false).")

    if runtime.demo_mode and not default_demo_report_json.exists():
        ensure_demo_benchmark(str(default_cases_path), str(default_demo_report_dir))

    report_path = Path(selected_report_path)
    if not report_path.exists():
        st.error(f"Selected benchmark report not found: {report_path.as_posix()}")
    else:
        benchmark_report = load_demo_report(report_path)
        case_rows = benchmark_report.get("cases", [])
        summary_payload = benchmark_report.get("summary", {})
        case_frame = pd.DataFrame(case_rows)

        kpi = st.columns(6)
        kpi[0].metric("Total Cases", str(summary_payload.get("total_cases", 0)))
        kpi[1].metric("Pass", str(summary_payload.get("pass_count", 0)))
        kpi[2].metric("Fail", str(summary_payload.get("fail_count", 0)))
        kpi[3].metric("Warning", str(summary_payload.get("warning_count", 0)))
        kpi[4].metric("Pass Rate", f"{float(summary_payload.get('pass_rate', 0.0)):.1%}")
        kpi[5].metric("Categories", str(summary_payload.get("categories_covered", 0)))

        st.subheader("Benchmark Summary")
        st.dataframe(pd.DataFrame([summary_payload]), use_container_width=True, hide_index=True)

        st.subheader("Category Breakdown")
        st.dataframe(category_breakdown(case_rows), use_container_width=True, hide_index=True)

        st.subheader("Qualitative Case Gallery")
        ordered_columns = [
            "case_id",
            "category",
            "input_prompt",
            "expected_behavior",
            "observed_demo_output",
            "qualitative_assessment",
            "status",
            "notes",
        ]
        visible_cols = [col for col in ordered_columns if col in case_frame.columns]
        st.dataframe(case_frame[visible_cols], use_container_width=True, hide_index=True)

        failures = case_frame[case_frame["status"].str.lower().isin(["fail", "warning"])] if not case_frame.empty else case_frame
        st.subheader("Failure / Warning Examples")
        if failures.empty:
            st.success("No fail/warning rows in selected benchmark report.")
        else:
            st.dataframe(failures[visible_cols], use_container_width=True, hide_index=True)

        json_bytes = json.dumps(benchmark_report, indent=2).encode("utf-8")
        csv_path = report_path.parent / "demo_summary.csv"
        md_path = report_path.parent / "qualitative_case_gallery.md"

        downloads = st.columns(3)
        downloads[0].download_button(
            "Download JSON report",
            data=json_bytes,
            file_name="demo_results.json",
            mime="application/json",
        )
        downloads[1].download_button(
            "Download CSV summary",
            data=csv_path.read_bytes() if csv_path.exists() else b"",
            file_name="demo_summary.csv",
            mime="text/csv",
        )
        downloads[2].download_button(
            "Download Markdown qualitative report",
            data=md_path.read_bytes() if md_path.exists() else b"",
            file_name="qualitative_case_gallery.md",
            mime="text/markdown",
        )

        st.caption(
            "Public Space deployments should use static demo reports. Full live benchmark "
            "provider/judge execution is a local/private workflow."
        )

with tabs[3]:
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
