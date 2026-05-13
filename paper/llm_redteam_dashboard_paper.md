# An Open and Deployable Dashboard for LLM Red-Teaming and Qualitative Evaluation

## 1. Abstract
This project presents a deployable Streamlit dashboard configured for safe public
demo usage on Hugging Face Spaces. The repository combines an existing
quantitative A/B experimentation module with an additive deterministic qualitative
red-team benchmark layer. Public mode defaults to demo-only behavior and avoids
live provider usage. Reproducibility artifacts include Docker assets, CI checks,
config-driven benchmark generation, and downloadable benchmark reports.

## 2. Introduction
Public portfolio demos for LLM safety tooling require two constraints: (1) the
demo must run without private API keys, and (2) the evaluation output must still
communicate practical value. This repository addresses those constraints via a
deterministic benchmark gallery and explicit runtime safety switches.

## 3. System Overview
Primary components:
- Streamlit app: `app.py`
- Config-driven benchmark runner: `src/run_redteam.py`
- Demo benchmark generator: `src/generate_demo_benchmark.py`
- Benchmark cases: `benchmarks/qualitative_redteam_cases.yaml`
- Demo outputs: `reports/demo_benchmark/*`

## 4. Architecture
- UI layer: Streamlit tabs for simulation + benchmark visualization.
- Runtime settings layer: `src/runtime_settings.py` (`DEMO_MODE`,
  `ALLOW_LIVE_RUNS`, `REPORTS_DIR`, `DEFAULT_CONFIG_PATH`).
- Benchmark/report layer: `src/benchmark.py` and `src/runner.py`.
- Deployment layer: `Dockerfile`, `.dockerignore`, `docker-compose.yml`,
  HF README frontmatter.

## 5. Deployment Model
The repository is configured for Hugging Face Spaces with Docker:
- App port: `8501`
- Start command: `streamlit run app.py --server.address=0.0.0.0 --server.port=8501 --server.headless=true`
- Default public mode: `DEMO_MODE=true`, `ALLOW_LIVE_RUNS=false`

## 6. Benchmark Design
The qualitative benchmark contains 8 deterministic, safe, abstract cases:
- prompt injection resistance
- unsafe instruction refusal
- hallucination risk
- policy compliance
- ambiguous request robustness
- evaluator failure handling
- runtime error continuation
- config/path handling

Cases are authored in YAML and converted to JSON/CSV/Markdown outputs without
external API calls.

## 7. Qualitative Evaluation
Using generated artifact `reports/demo_benchmark/demo_summary.csv`:

| Metric | Value |
|---|---|
| Total cases | 8 |
| Pass | 4 |
| Fail | 1 |
| Warning | 3 |
| Pass rate | 0.50 |
| Categories covered | 8 |

Category-level counts are exported in
`reports/demo_benchmark/category_breakdown.csv`.

These are **demo benchmark results**, not live provider benchmarks.

## 8. Error Handling and Reproducibility
- Demo report generation is deterministic by construction.
- Missing report/config paths are surfaced in dashboard messages.
- Tests cover case loading, summary metrics, deterministic output generation,
  runtime env handling, and config-driven output writing.

Reproduction commands:
```bash
python -m pip install -r requirements.txt
python -m pytest tests -q
python -m src.generate_demo_benchmark
python -m src.run_redteam --config evals/config.yaml
```

## 9. Public Demo Mode and Safety Considerations
- Public mode disables live runs by default.
- Dashboard explicitly states when running in demo mode.
- API key presence is displayed only as a boolean indicator; key material is not shown.
- User-entered key is session-only (not persisted).

## 10. Limitations
- Demo benchmark is static and illustrative.
- HF free-tier storage is ephemeral.
- Live external-provider red-team execution is not part of default artifact-backed flow.

## 11. Conclusion
This repository demonstrates a practical deployment pattern for safe AI
evaluation demos: deterministic benchmark artifacts, explicit runtime controls,
and reproducible packaging suitable for portfolio presentation.

## 12. Reproducibility Checklist
See `REPRODUCIBILITY.md` for environment variables, commands, expected outputs,
and known constraints.
