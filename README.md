---
title: A/B Test Outcome Predictor Dashboard
emoji: 🧪
colorFrom: red
colorTo: gray
sdk: docker
app_port: 8501
pinned: false
---

# LLM Red Team Evaluation Dashboard

Deployable Streamlit dashboard with:
- existing Bayesian A/B simulation analytics
- additive qualitative red-team benchmark demo layer for portfolio use

This repository ships **safe public demo mode by default** (`DEMO_MODE=true`).

## Live Demo (Hugging Face Spaces)

Use Docker SDK. Public Space should run with:
- `DEMO_MODE=true`
- `ALLOW_LIVE_RUNS=false`

In this mode, the dashboard loads deterministic benchmark artifacts from
`reports/demo_benchmark` and does not require `OPENAI_API_KEY`.

## Safe Public Demo Behavior

- Live model calls are disabled by default.
- API keys are never committed.
- If a session key is entered in the UI, it remains session-only.
- Demo artifacts are static and clearly labeled as sample/demo.

## Local Setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Docker Setup

```bash
docker build -t llm-redteam .
docker run --rm -p 8501:8501 --env-file .env llm-redteam
```

## Hugging Face Spaces Deployment

1. Create a new Space.
2. Select SDK: `Docker`.
3. Push repository contents.
4. Set Variables:
   - `DEMO_MODE=true`
   - `ALLOW_LIVE_RUNS=false`
   - `DEFAULT_CONFIG_PATH=evals/config.yaml`
   - `REPORTS_DIR=reports`
   - `BENCHMARK_MODE=demo`
5. Optional Secret:
   - `OPENAI_API_KEY`

Notes:
- HF free storage is ephemeral.
- Runtime-generated files under `REPORTS_DIR` are not guaranteed persistent.

## Benchmark

Deterministic demo benchmark:
- Cases: `benchmarks/qualitative_redteam_cases.yaml`
- Generator: `python -m src.generate_demo_benchmark`
- Config-driven runner: `python -m src.run_redteam --config evals/config.yaml`

Generated artifacts:
- `reports/demo_benchmark/demo_results.json`
- `reports/demo_benchmark/demo_summary.csv`
- `reports/demo_benchmark/qualitative_case_gallery.md`
- `reports/demo_benchmark/category_breakdown.csv`

Metrics shown:
- total cases
- pass / fail / warning counts
- pass rate
- category coverage

## Live Benchmark / Full Evaluation

Current artifact-backed implementation provides deterministic demo benchmark
generation. Full external-provider live red-team execution is intentionally not
enabled by default and should be implemented only in trusted/private environments.

If you extend live provider execution locally:
- set `DEMO_MODE=false`
- set `ALLOW_LIVE_RUNS=true`
- set `OPENAI_API_KEY` (secret, never commit)

## Security

- No public API keys.
- Demo mode by default.
- Session-entered key is not persisted to disk by this app.

## Limitations

- Public demo results are illustrative and static.
- HF free storage is ephemeral.
- Existing quantitative simulation functionality (A/B testing) and qualitative
  benchmark demo layer are both present; they are separate flows.

## CV / Portfolio Positioning

This project demonstrates:
- deployable Streamlit + Docker packaging for HF Spaces
- safe public demo controls for AI evaluation UX
- deterministic qualitative benchmark reporting
- reproducibility-oriented documentation and test coverage
