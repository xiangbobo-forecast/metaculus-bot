# Spring eval scores (bank 148 questions; reference = current)

## current: {"binary": {"n": 21, "brier": 0.2756, "log": -0.7487, "baseline": -8.0196}, "numeric": {"n": 14, "log": 0.4462, "crps": 0.0773}}
## v2: {"binary": {"n": 15, "brier": 0.2873, "log": -0.7851, "baseline": -13.2649}, "numeric": {"n": 10, "log": 0.4657, "crps": 0.0681}}
- v2 minus current (paired): {"all": {"binary": {"n": 15, "brier": {"diff": 0.0145, "ci95": [-0.0476, 0.0782]}, "log": {"diff": -0.0421, "ci95": [-0.1968, 0.1031]}}, "numeric": {"n": 10, "log": {"diff": -0.0581, "ci95": [-0.3034, 0.152]}, "crps": {"diff": 0.0067, "ci95": [-0.0071, 0.023]}}}, "post_cutoff": {"binary": {"n": 15, "brier": {"diff": 0.0145, "ci95": [-0.0476, 0.0782]}, "log": {"diff": -0.0421, "ci95": [-0.1968, 0.1031]}}, "numeric": {"n": 10, "log": {"diff": -0.0581, "ci95": [-0.3034, 0.152]}, "crps": {"diff": 0.0067, "ci95": [-0.0071, 0.023]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus current (paired): {"all": {"binary": {"n": 21, "brier": {"diff": -0.0256, "ci95": [-0.0861, 0.0312]}, "log": {"diff": 0.0556, "ci95": [-0.0628, 0.1834]}}, "numeric": {"n": 14, "log": {"diff": -0.5208, "ci95": [-0.7258, -0.2865]}, "crps": {"diff": 0.0479, "ci95": [0.0259, 0.0681]}}}, "post_cutoff": {"binary": {"n": 21, "brier": {"diff": -0.0256, "ci95": [-0.0861, 0.0312]}, "log": {"diff": 0.0556, "ci95": [-0.0628, 0.1834]}}, "numeric": {"n": 14, "log": {"diff": -0.5208, "ci95": [-0.7258, -0.2865]}, "crps": {"diff": 0.0479, "ci95": [0.0259, 0.0681]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
