# Spring eval scores (bank 148 questions; reference = current)

## current: {"binary": {"n": 29, "brier": 0.279, "log": -0.7559, "baseline": -9.0539}, "numeric": {"n": 30, "log": 0.5974, "crps": 0.0938}}
## v2: {"binary": {"n": 29, "brier": 0.294, "log": -0.8049, "baseline": -16.1294}, "numeric": {"n": 29, "log": 0.5256, "crps": 0.0893}}
- v2 minus current (paired): {"all": {"binary": {"n": 29, "brier": {"diff": 0.015, "ci95": [-0.0318, 0.063]}, "log": {"diff": -0.049, "ci95": [-0.1681, 0.0614]}}, "numeric": {"n": 29, "log": {"diff": 0.0094, "ci95": [-0.1749, 0.1812]}, "crps": {"diff": 0.0029, "ci95": [-0.0092, 0.0179]}}}, "post_cutoff": {"binary": {"n": 29, "brier": {"diff": 0.015, "ci95": [-0.0318, 0.063]}, "log": {"diff": -0.049, "ci95": [-0.1681, 0.0614]}}, "numeric": {"n": 29, "log": {"diff": 0.0094, "ci95": [-0.1749, 0.1812]}, "crps": {"diff": 0.0029, "ci95": [-0.0092, 0.0179]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus current (paired): {"all": {"binary": {"n": 29, "brier": {"diff": -0.029, "ci95": [-0.0813, 0.021]}, "log": {"diff": 0.0628, "ci95": [-0.0419, 0.1728]}}, "numeric": {"n": 30, "log": {"diff": -0.5779, "ci95": [-0.7591, -0.3963]}, "crps": {"diff": 0.0576, "ci95": [0.0385, 0.0787]}}}, "post_cutoff": {"binary": {"n": 29, "brier": {"diff": -0.029, "ci95": [-0.0813, 0.021]}, "log": {"diff": 0.0628, "ci95": [-0.0419, 0.1728]}}, "numeric": {"n": 30, "log": {"diff": -0.5779, "ci95": [-0.7591, -0.3963]}, "crps": {"diff": 0.0576, "ci95": [0.0385, 0.0787]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
