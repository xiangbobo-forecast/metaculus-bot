# Spring eval scores (bank 148 questions; reference = current)

## current: {"binary": {"n": 17, "brier": 0.274, "log": -0.7452, "baseline": -7.5115}, "numeric": {"n": 11, "log": 0.4896, "crps": 0.0659}}
## v2: {"binary": {"n": 13, "brier": 0.2713, "log": -0.7526, "baseline": -8.5772}, "numeric": {"n": 7, "log": 0.5089, "crps": 0.069}}
- v2 minus current (paired): {"all": {"binary": {"n": 13, "brier": {"diff": 0.0082, "ci95": [-0.0643, 0.0839]}, "log": {"diff": -0.0294, "ci95": [-0.212, 0.1417]}}, "numeric": {"n": 7, "log": {"diff": 0.0008, "ci95": [-0.3278, 0.2628]}, "crps": {"diff": 0.0062, "ci95": [-0.0127, 0.0281]}}}, "post_cutoff": {"binary": {"n": 13, "brier": {"diff": 0.0082, "ci95": [-0.0643, 0.0839]}, "log": {"diff": -0.0294, "ci95": [-0.212, 0.1417]}}, "numeric": {"n": 7, "log": {"diff": 0.0008, "ci95": [-0.3278, 0.2628]}, "crps": {"diff": 0.0062, "ci95": [-0.0127, 0.0281]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus current (paired): {"all": {"binary": {"n": 17, "brier": {"diff": -0.024, "ci95": [-0.0913, 0.04]}, "log": {"diff": 0.0521, "ci95": [-0.0816, 0.1941]}}, "numeric": {"n": 11, "log": {"diff": -0.5657, "ci95": [-0.8196, -0.2718]}, "crps": {"diff": 0.0458, "ci95": [0.0203, 0.0695]}}}, "post_cutoff": {"binary": {"n": 17, "brier": {"diff": -0.024, "ci95": [-0.0913, 0.04]}, "log": {"diff": 0.0521, "ci95": [-0.0816, 0.1941]}}, "numeric": {"n": 11, "log": {"diff": -0.5657, "ci95": [-0.8196, -0.2718]}, "crps": {"diff": 0.0458, "ci95": [0.0203, 0.0695]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
