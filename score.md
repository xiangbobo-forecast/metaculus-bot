# Spring eval scores (bank 148 questions; reference = live_current)

## live_current: {"binary": {"n": 71, "brier": 0.2783, "log": -0.757, "baseline": -9.2186}, "numeric": {"n": 77, "log": 0.5196, "crps": 0.0991}}
## predictions: {"binary": {"n": 7, "brier": 0.2516, "log": -0.6956, "baseline": -0.359}, "numeric": {"n": 1, "log": 0.6043, "crps": 0.0632}}
- predictions minus live_current (paired): {"all": {"binary": {"n": 7, "brier": {"diff": 0.0758, "ci95": [0.0122, 0.146]}, "log": {"diff": -0.1809, "ci95": [-0.3472, -0.0273]}}, "numeric": {"n": 1, "log": {"diff": 0.4782, "ci95": [NaN, NaN]}, "crps": {"diff": -0.0149, "ci95": [NaN, NaN]}}}, "post_cutoff": {"binary": {"n": 7, "brier": {"diff": 0.0758, "ci95": [0.0122, 0.146]}, "log": {"diff": -0.1809, "ci95": [-0.3472, -0.0273]}}, "numeric": {"n": 1, "log": {"diff": 0.4782, "ci95": [NaN, NaN]}, "crps": {"diff": -0.0149, "ci95": [NaN, NaN]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus live_current (paired): {"all": {"binary": {"n": 71, "brier": {"diff": -0.0283, "ci95": [-0.0785, 0.0213]}, "log": {"diff": 0.0639, "ci95": [-0.048, 0.1767]}}, "numeric": {"n": 77, "log": {"diff": -0.5054, "ci95": [-0.6613, -0.3477]}, "crps": {"diff": 0.0485, "ci95": [0.0292, 0.0672]}}}, "post_cutoff": {"binary": {"n": 71, "brier": {"diff": -0.0283, "ci95": [-0.0785, 0.0213]}, "log": {"diff": 0.0639, "ci95": [-0.048, 0.1767]}}, "numeric": {"n": 77, "log": {"diff": -0.5054, "ci95": [-0.6613, -0.3477]}, "crps": {"diff": 0.0485, "ci95": [0.0292, 0.0672]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
