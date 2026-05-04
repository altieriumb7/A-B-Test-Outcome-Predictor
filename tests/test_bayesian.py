from src.bayesian import beta_posterior, posterior_probability_treatment_better


def test_beta_posterior_updates_successes_and_failures():
    posterior = beta_posterior(conversions=12, visitors=100)

    assert posterior.alpha == 13
    assert posterior.beta == 89


def test_no_data_gives_symmetric_probability():
    probability = posterior_probability_treatment_better(
        control_conversions=0,
        control_visitors=0,
        treatment_conversions=0,
        treatment_visitors=0,
        method="exact",
    )

    assert abs(probability - 0.5) < 1e-12


def test_posterior_prefers_clearly_better_treatment():
    probability = posterior_probability_treatment_better(
        control_conversions=80,
        control_visitors=1_000,
        treatment_conversions=130,
        treatment_visitors=1_000,
        method="exact",
    )

    assert probability > 0.99
