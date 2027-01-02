# Spring eval scores (bank 148 questions; reference = current)

## current: {"binary": {"n": 54, "brier": 0.2694, "log": -0.737, "baseline": -6.3222}, "numeric": {"n": 44, "log": 0.6354, "crps": 0.11}}
## v2: {"binary": {"n": 54, "brier": 0.2932, "log": -0.8055, "baseline": -16.2047}, "numeric": {"n": 44, "log": 0.5381, "crps": 0.117}}
- v2 minus current (paired): {"all": {"binary": {"n": 54, "brier": {"diff": 0.0238, "ci95": [-0.0135, 0.063]}, "log": {"diff": -0.0685, "ci95": [-0.1651, 0.0221]}}, "numeric": {"n": 44, "log": {"diff": -0.0973, "ci95": [-0.3088, 0.0804]}, "crps": {"diff": 0.0071, "ci95": [-0.0038, 0.0198]}}}, "post_cutoff": {"binary": {"n": 54, "brier": {"diff": 0.0238, "ci95": [-0.0135, 0.063]}, "log": {"diff": -0.0685, "ci95": [-0.1651, 0.0221]}}, "numeric": {"n": 44, "log": {"diff": -0.0973, "ci95": [-0.3088, 0.0804]}, "crps": {"diff": 0.0071, "ci95": [-0.0038, 0.0198]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus current (paired): {"all": {"binary": {"n": 54, "brier": {"diff": -0.0194, "ci95": [-0.0621, 0.0218]}, "log": {"diff": 0.0438, "ci95": [-0.0445, 0.1369]}}, "numeric": {"n": 44, "log": {"diff": -0.5425, "ci95": [-0.7236, -0.3523]}, "crps": {"diff": 0.044, "ci95": [0.0234, 0.0642]}}}, "post_cutoff": {"binary": {"n": 54, "brier": {"diff": -0.0194, "ci95": [-0.0621, 0.0218]}, "log": {"diff": 0.0438, "ci95": [-0.0445, 0.1369]}}, "numeric": {"n": 44, "log": {"diff": -0.5425, "ci95": [-0.7236, -0.3523]}, "crps": {"diff": 0.044, "ci95": [0.0234, 0.0642]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
