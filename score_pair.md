# Spring eval scores (bank 148 questions; reference = current)

## current: {"binary": {"n": 40, "brier": 0.2733, "log": -0.7448, "baseline": -7.4468}, "numeric": {"n": 38, "log": 0.6375, "crps": 0.1008}}
## v2: {"binary": {"n": 40, "brier": 0.289, "log": -0.7916, "baseline": -14.2067}, "numeric": {"n": 38, "log": 0.5424, "crps": 0.1078}}
- v2 minus current (paired): {"all": {"binary": {"n": 40, "brier": {"diff": 0.0156, "ci95": [-0.0267, 0.0619]}, "log": {"diff": -0.0469, "ci95": [-0.1589, 0.0545]}}, "numeric": {"n": 38, "log": {"diff": -0.0951, "ci95": [-0.3318, 0.1035]}, "crps": {"diff": 0.007, "ci95": [-0.0054, 0.0217]}}}, "post_cutoff": {"binary": {"n": 40, "brier": {"diff": 0.0156, "ci95": [-0.0267, 0.0619]}, "log": {"diff": -0.0469, "ci95": [-0.1589, 0.0545]}}, "numeric": {"n": 38, "log": {"diff": -0.0951, "ci95": [-0.3318, 0.1035]}, "crps": {"diff": 0.007, "ci95": [-0.0054, 0.0217]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus current (paired): {"all": {"binary": {"n": 40, "brier": {"diff": -0.0233, "ci95": [-0.0719, 0.0236]}, "log": {"diff": 0.0516, "ci95": [-0.0492, 0.1558]}}, "numeric": {"n": 38, "log": {"diff": -0.5782, "ci95": [-0.7645, -0.383]}, "crps": {"diff": 0.0539, "ci95": [0.035, 0.0731]}}}, "post_cutoff": {"binary": {"n": 40, "brier": {"diff": -0.0233, "ci95": [-0.0719, 0.0236]}, "log": {"diff": 0.0516, "ci95": [-0.0492, 0.1558]}}, "numeric": {"n": 38, "log": {"diff": -0.5782, "ci95": [-0.7645, -0.383]}, "crps": {"diff": 0.0539, "ci95": [0.035, 0.0731]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
