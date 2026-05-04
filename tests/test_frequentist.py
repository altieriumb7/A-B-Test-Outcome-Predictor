from src.frequentist import fixed_sample_decision, two_proportion_z_test


def test_two_proportion_z_test_detects_large_treatment_difference():
    result = fixed_sample_decision(
        control_conversions=80,
        control_visitors=1_000,
        treatment_conversions=130,
        treatment_visitors=1_000,
        alpha=0.05,
    )

    assert result.decision == "treatment"
    assert result.p_value < 0.05


def test_two_proportion_z_test_keeps_equal_rates_inconclusive():
    result = fixed_sample_decision(
        control_conversions=100,
        control_visitors=1_000,
        treatment_conversions=100,
        treatment_visitors=1_000,
        alpha=0.05,
    )

    assert result.decision == "inconclusive"
    assert result.p_value == 1.0


def test_one_sided_p_value_is_smaller_for_positive_treatment_delta():
    _, one_sided = two_proportion_z_test(80, 1_000, 130, 1_000, alternative="greater")
    _, two_sided = two_proportion_z_test(80, 1_000, 130, 1_000, alternative="two-sided")

    assert one_sided < two_sided
