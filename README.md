# Bayesian A/B Test Outcome Predictor

Portfolio-quality simulation project for comparing a Bayesian early-stopping
A/B testing workflow against a fixed-sample frequentist baseline.

The project simulates conversion experiments, updates a Beta-Binomial posterior
over time, estimates `P(treatment > control)`, applies a configurable early
stopping rule, and compares the resulting decisions with a classical
fixed-sample two-proportion z-test.

## Project Structure

```text
data/                         # Reserved for local data artifacts
reports/                      # Generated evaluation reports and figures
src/
  bayesian.py                 # Beta-Binomial posterior and probability logic
  config.py                   # Experiment configuration validation
  decision.py                 # Bayesian stopping rule and decision history
  evaluation.py               # Batch simulation and metrics
  evaluate_ab_predictor.py    # Reproducible evaluation script
  frequentist.py              # Fixed-sample two-proportion z-test
  plotting.py                 # Matplotlib visualizations
  scenarios.py                # Preloaded dashboard/evaluation scenarios
  simulate_experiments.py     # Reproducible single-experiment script
  simulator.py                # Configurable A/B test simulator
tests/                        # Unit tests
app.py                        # Streamlit dashboard
requirements.txt
```

## Methodology

Each experiment is simulated as daily Bernoulli conversion traffic for control
and treatment. The simulator supports:

- baseline conversion rate
- treatment conversion rate or relative treatment lift
- maximum sample size
- daily users
- traffic split
- random seed

The Bayesian model uses independent `Beta(1, 1)` priors for control and
treatment conversion rates. After each simulated day, the posterior is updated
with cumulative conversions and visitors. The decision rule is symmetric:

- stop for treatment when `P(treatment > control) >= threshold`
- stop for control when `P(treatment > control) <= 1 - threshold`
- otherwise continue until the fixed-sample horizon

The frequentist comparison is a pooled two-proportion z-test evaluated only at
the planned maximum sample size with `alpha = 0.05`.

## Evaluation Metrics

The evaluation script reports:

- average time-to-decision
- average sample size used
- average sample size saved
- percent sample size saved
- false positive rate
- false negative rate
- probability of correct decision
- treatment/control/inconclusive decision rates

False positives are defined as selecting treatment when the true treatment lift
is zero or negative. False negatives are defined as failing to select treatment
when the true treatment lift is positive.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux, activate with:

```bash
source .venv/bin/activate
```

## Usage

Run a single simulated experiment and save daily data plus plots:

```bash
python -m src.simulate_experiments
```

Run the batch evaluation across the preloaded scenarios:

```bash
python -m src.evaluate_ab_predictor
```

Launch the interactive dashboard:

```bash
streamlit run app.py
```

Run tests:

```bash
pytest
```

## Dashboard

The Streamlit dashboard includes at least three preloaded scenarios:

- moderate positive lift
- no true lift
- negative treatment effect

It allows configuration of baseline conversion rate, treatment rate or lift,
daily traffic, maximum sample size, Bayesian stopping threshold, random seed,
traffic split, and number of Monte Carlo simulations for the stopping-time
distribution.

The dashboard shows posterior distributions, cumulative conversion rates,
Bayesian decision over time, probability that treatment is better, estimated
time/sample saved, fixed-sample frequentist comparison, stopping-time
distribution, and a summary metrics table.

## Results

Results are intentionally generated from the configured simulation rather than
claimed as a universal benchmark. Run:

```bash
python -m src.evaluate_ab_predictor
```

The command writes:

- `reports/evaluation_report.md`
- `reports/evaluation_summary.csv`
- `reports/simulation_results.csv`
- stopping-time distribution plots under `reports/figures/`

Interpret the generated results as scenario-specific. A threshold, effect size,
traffic volume, and random seed can materially change whether early stopping
saves sample size, increases inconclusive decisions, or changes error rates.

## Assumptions And Limitations

- Conversions are independent Bernoulli trials.
- Conversion rates are stationary during each simulated experiment.
- No seasonality, novelty effects, delayed conversions, bot traffic, or segment
  heterogeneity are modeled.
- The default Bayesian prior is weak and simple, not elicited from domain data.
- The fixed-sample frequentist baseline is intentionally simple and does not
  include sequential corrections or alpha-spending.
- Bayesian early stopping is not always better than classical A/B testing. It
  can reduce sample usage in some scenarios, but it can also stop on noisy early
  evidence, especially with low traffic, small effects, or an aggressive
  stopping threshold.

Use the simulation framework to study these tradeoffs before applying an early
stopping rule to production experiments.
