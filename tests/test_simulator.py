from src.config import ExperimentConfig
from src.simulator import simulate_ab_test


def test_simulator_reaches_configured_sample_size():
    config = ExperimentConfig(
        baseline_conversion_rate=0.10,
        treatment_lift=0.20,
        max_sample_size=1_050,
        daily_users=200,
        random_seed=7,
    )

    data = simulate_ab_test(config)

    assert int(data["cumulative_total_users"].iloc[-1]) == 1_050
    assert int(data["control_users"].sum() + data["treatment_users"].sum()) == 1_050
    assert data["day"].is_monotonic_increasing


def test_simulator_is_reproducible_for_same_seed():
    config = ExperimentConfig(
        baseline_conversion_rate=0.10,
        treatment_lift=0.10,
        max_sample_size=1_000,
        daily_users=250,
        random_seed=42,
    )

    first = simulate_ab_test(config)
    second = simulate_ab_test(config)

    assert first.equals(second)
