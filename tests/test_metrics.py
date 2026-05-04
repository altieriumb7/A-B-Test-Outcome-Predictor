import pandas as pd

from src.evaluation import summarize_results


def test_metric_computation_for_positive_effects():
    results = pd.DataFrame(
        [
            {
                "true_lift": 0.10,
                "max_day": 10,
                "max_sample_size": 10_000,
                "bayesian_decision": "treatment",
                "decision_day": 5,
                "decision_sample_size": 5_000,
                "frequentist_decision": "treatment",
            },
            {
                "true_lift": 0.10,
                "max_day": 10,
                "max_sample_size": 10_000,
                "bayesian_decision": "inconclusive",
                "decision_day": 10,
                "decision_sample_size": 10_000,
                "frequentist_decision": "inconclusive",
            },
        ]
    )

    summary = summarize_results(results)
    bayesian = summary[summary["method"] == "Bayesian early stopping"].iloc[0]

    assert bayesian["average_time_to_decision_days"] == 7.5
    assert bayesian["average_sample_size_saved"] == 2_500
    assert bayesian["false_negative_rate"] == 0.5
    assert bayesian["probability_correct_decision"] == 0.5


def test_metric_computation_for_null_effect_false_positive():
    results = pd.DataFrame(
        [
            {
                "true_lift": 0.0,
                "max_day": 10,
                "max_sample_size": 10_000,
                "bayesian_decision": "treatment",
                "decision_day": 4,
                "decision_sample_size": 4_000,
                "frequentist_decision": "inconclusive",
            }
        ]
    )

    summary = summarize_results(results)
    bayesian = summary[summary["method"] == "Bayesian early stopping"].iloc[0]

    assert bayesian["false_positive_rate"] == 1.0
    assert bayesian["probability_correct_decision"] == 0.0
