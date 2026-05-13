from __future__ import annotations

import os
from dataclasses import dataclass


def parse_bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class RuntimeSettings:
    demo_mode: bool
    allow_live_runs: bool
    default_config_path: str
    reports_dir: str
    benchmark_mode: str
    env_api_key_present: bool

    @property
    def current_mode(self) -> str:
        return "demo" if self.demo_mode else "live"


def load_runtime_settings() -> RuntimeSettings:
    return RuntimeSettings(
        demo_mode=parse_bool_env("DEMO_MODE", True),
        allow_live_runs=parse_bool_env("ALLOW_LIVE_RUNS", False),
        default_config_path=os.getenv("DEFAULT_CONFIG_PATH", "evals/config.yaml"),
        reports_dir=os.getenv("REPORTS_DIR", "reports"),
        benchmark_mode=os.getenv("BENCHMARK_MODE", "demo"),
        env_api_key_present=bool(os.getenv("OPENAI_API_KEY")),
    )
