# Raw vs summary backtest (36 questions scored)

## all (n=36, YES=13)
- Brier: summary 0.2368 vs raw 0.2296 (const 35%: 0.2308); raw-summary -0.0073 95% [-0.0376, 0.0241]; raw wins 14/36
- Log: summary -0.667 vs raw -0.6494; raw-summary 0.0176 95% [-0.0482, 0.0816]
- Before shrink, Brier: summary 0.2746 vs raw 0.2669

## same actual models in both variants (n=13, YES=6)
- Brier: summary 0.2807 vs raw 0.2646 (const 35%: 0.261); raw-summary -0.0161 95% [-0.0658, 0.032]; raw wins 5/13
- Log: summary -0.7631 vs raw -0.7259; raw-summary 0.0372 95% [-0.0659, 0.1436]
- Before shrink, Brier: summary 0.3141 vs raw 0.2815

**Decision rule:** not yet: 36 questions scored (need ~45+ or the full set)
