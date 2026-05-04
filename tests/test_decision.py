import pandas as pd

from src.decision import (
    early_stopping_decision,
    evaluate_bayesian_over_time,
    first_bayesian_decision,
)


def test_early_stopping_rule_is_symmetric():
    assert early_stopping_decision(0.96, threshold=0.95) == "treatment"
    assert early_stopping_decision(0.04, threshold=0.95) == "control"
    assert early_stopping_decision(0.50, threshold=0.95) == "continue"


def test_first_bayesian_decision_returns_first_stop():
    simulated = pd.DataFrame(
        [
            {
                "day": 1,
                "cumulative_total_users": 2_000,
                "cumulative_control_users": 1_000,
                "cumulative_treatment_users": 1_000,
                "cumulative_control_conversions": 80,
                "cumulative_treatment_conversions": 130,
            },
            {
                "day": 2,
                "cumulative_total_users": 4_000,
                "cumulative_control_users": 2_000,
                "cumulative_treatment_users": 2_000,
                "cumulative_control_conversions": 160,
                "cumulative_treatment_conversions": 260,
            },
        ]
    )

    history = evaluate_bayesian_over_time(simulated, threshold=0.95)
    decision = first_bayesian_decision(history)

    assert decision["bayesian_decision"] == "treatment"
    assert decision["decision_day"] == 1
    assert decision["stopped_early"] is True
