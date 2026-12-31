# Spring eval scores (bank 148 questions; reference = current)

## current: {"binary": {"n": 27, "brier": 0.2703, "log": -0.7373, "baseline": -6.3674}, "numeric": {"n": 18, "log": 0.4757, "crps": 0.0805}}
## v2: {"binary": {"n": 27, "brier": 0.2936, "log": -0.8055, "baseline": -16.2071}, "numeric": {"n": 18, "log": 0.5303, "crps": 0.0802}}
- v2 minus current (paired): {"all": {"binary": {"n": 27, "brier": {"diff": 0.0233, "ci95": [-0.0249, 0.0734]}, "log": {"diff": -0.0682, "ci95": [-0.193, 0.0463]}}, "numeric": {"n": 18, "log": {"diff": 0.0545, "ci95": [-0.1329, 0.255]}, "crps": {"diff": -0.0003, "ci95": [-0.0096, 0.0103]}}}, "post_cutoff": {"binary": {"n": 27, "brier": {"diff": 0.0233, "ci95": [-0.0249, 0.0734]}, "log": {"diff": -0.0682, "ci95": [-0.193, 0.0463]}}, "numeric": {"n": 18, "log": {"diff": 0.0545, "ci95": [-0.1329, 0.255]}, "crps": {"diff": -0.0003, "ci95": [-0.0096, 0.0103]}}}}
## const50/uniform: {"binary": {"n": 71, "brier": 0.25, "log": -0.6931, "baseline": 0.0}, "numeric": {"n": 77, "log": 0.0141, "crps": 0.1476}}
- const50/uniform minus current (paired): {"all": {"binary": {"n": 27, "brier": {"diff": -0.0203, "ci95": [-0.0731, 0.0303]}, "log": {"diff": 0.0441, "ci95": [-0.0614, 0.1545]}}, "numeric": {"n": 18, "log": {"diff": -0.5512, "ci95": [-0.7535, -0.3485]}, "crps": {"diff": 0.0516, "ci95": [0.0295, 0.0759]}}}, "post_cutoff": {"binary": {"n": 27, "brier": {"diff": -0.0203, "ci95": [-0.0731, 0.0303]}, "log": {"diff": 0.0441, "ci95": [-0.0614, 0.1545]}}, "numeric": {"n": 18, "log": {"diff": -0.5512, "ci95": [-0.7535, -0.3485]}, "crps": {"diff": 0.0516, "ci95": [0.0295, 0.0759]}}}}

Binary: Brier lower = better, log/baseline higher = better. Numeric: log (vs uniform) higher = better, CRPS lower = better.
