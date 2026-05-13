import pandas as pd

from src.plotting import plot_cumulative_conversion_rates, plot_posterior_distributions


def test_plot_functions_render_in_headless_backend():
    fig1 = plot_posterior_distributions(
        control_conversions=10,
        control_visitors=100,
        treatment_conversions=15,
        treatment_visitors=100,
    )
    fig1.canvas.draw()
    assert len(fig1.axes) == 1

    data = pd.DataFrame(
        [
            {
                "day": 1,
                "cumulative_control_rate": 0.10,
                "cumulative_treatment_rate": 0.12,
                "true_control_rate": 0.10,
                "true_treatment_rate": 0.11,
            },
            {
                "day": 2,
                "cumulative_control_rate": 0.09,
                "cumulative_treatment_rate": 0.11,
                "true_control_rate": 0.10,
                "true_treatment_rate": 0.11,
            },
        ]
    )
    fig2 = plot_cumulative_conversion_rates(data)
    fig2.canvas.draw()
    assert len(fig2.axes) == 1
