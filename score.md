# Raw vs summary backtest (18 questions scored)

## all (n=18, YES=9)
- Brier: summary 0.2698 vs raw 0.2307 (const 35%: 0.2725); raw-summary -0.0391 95% [-0.0836, 0.003]; raw wins 9/18
- Log: summary -0.7353 vs raw -0.6508; raw-summary 0.0844 95% [-0.005, 0.1777]
- Before shrink, Brier: summary 0.2893 vs raw 0.2203

## same actual models in both variants (n=9, YES=6)
- Brier: summary 0.3325 vs raw 0.3085 (const 35%: 0.3225); raw-summary -0.024 95% [-0.094, 0.043]; raw wins 4/9
- Log: summary -0.872 vs raw -0.8171; raw-summary 0.055 95% [-0.0885, 0.2033]
- Before shrink, Brier: summary 0.3581 vs raw 0.3075

**Decision rule:** not yet: 18 questions scored (need ~45+ or the full set)
