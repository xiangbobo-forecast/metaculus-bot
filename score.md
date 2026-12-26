# Raw vs summary backtest (30 questions scored)

## all (n=30, YES=10)
- Brier: summary 0.251 vs raw 0.2251 (const 35%: 0.2225); raw-summary -0.0259 95% [-0.0555, 0.0009]; raw wins 14/30
- Log: summary -0.6963 vs raw -0.6396; raw-summary 0.0567 95% [-0.0003, 0.119]
- Before shrink, Brier: summary 0.3049 vs raw 0.2597

## same actual models in both variants (n=13, YES=6)
- Brier: summary 0.2807 vs raw 0.2646 (const 35%: 0.261); raw-summary -0.0161 95% [-0.0658, 0.032]; raw wins 5/13
- Log: summary -0.7631 vs raw -0.7259; raw-summary 0.0372 95% [-0.0659, 0.1436]
- Before shrink, Brier: summary 0.3141 vs raw 0.2815

**Decision rule:** not yet: 30 questions scored (need ~45+ or the full set)
