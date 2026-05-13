from pathlib import Path
import shutil

import yaml

from src.runner import live_execution_allowed, run_from_config


def test_run_from_config_writes_to_configured_output_dir():
    output_dir = Path("reports/_test_runner_output")
    config_path = Path("reports/_test_runner_config.yaml")
    shutil.rmtree(output_dir, ignore_errors=True)

    config_payload = {
        "mode": "demo",
        "cases_path": "benchmarks/qualitative_redteam_cases.yaml",
        "output_dir": str(output_dir.as_posix()),
    }
    config_path.write_text(yaml.safe_dump(config_payload), encoding="utf-8")

    result = run_from_config(config_path)
    assert result["summary"]["total_cases"] >= 1
    assert (output_dir / "demo_results.json").exists()

    config_path.unlink(missing_ok=True)
    shutil.rmtree(output_dir, ignore_errors=True)


def test_demo_mode_disables_live_execution():
    assert live_execution_allowed(demo_mode=True, allow_live_runs=True, api_key_present=True) is False
    assert live_execution_allowed(demo_mode=False, allow_live_runs=True, api_key_present=False) is False
    assert live_execution_allowed(demo_mode=False, allow_live_runs=True, api_key_present=True) is True
