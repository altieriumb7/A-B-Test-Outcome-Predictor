# Evaluation Report

This report is generated from Monte Carlo simulations. Results depend on the configured effect sizes, traffic, stopping threshold, and random seed.

```text
                 scenario                   method  n_experiments  average_time_to_decision_days  average_sample_size_used  average_sample_size_saved  average_days_saved  sample_size_saved_pct  false_positive_rate  false_negative_rate  probability_correct_decision  treatment_winner_rate  control_winner_rate  inconclusive_rate
   Moderate positive lift  Bayesian early stopping          100.0                           8.44                    8440.0                    11560.0               11.56                 0.5780                 0.00                 0.13                          0.87                   0.87                 0.00               0.13
   Moderate positive lift Fixed-sample frequentist          100.0                          20.00                   20000.0                        0.0                0.00                 0.0000                 0.00                 0.30                          0.70                   0.70                 0.00               0.30
             No true lift  Bayesian early stopping          100.0                          13.86                   13860.0                     6140.0                6.14                 0.3070                 0.19                 0.00                          0.61                   0.19                 0.20               0.61
             No true lift Fixed-sample frequentist          100.0                          20.00                   20000.0                        0.0                0.00                 0.0000                 0.03                 0.00                          0.94                   0.03                 0.03               0.94
Negative treatment effect  Bayesian early stopping          100.0                           9.71                    9710.0                    10290.0               10.29                 0.5145                 0.03                 0.00                          0.71                   0.03                 0.71               0.26
Negative treatment effect Fixed-sample frequentist          100.0                          20.00                   20000.0                        0.0                0.00                 0.0000                 0.00                 0.00                          0.50                   0.00                 0.50               0.50
```
