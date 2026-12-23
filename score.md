# Raw vs summary backtest (6 questions scored)

## all (n=6, YES=4)
- Brier: summary 0.2847 vs raw 0.1779 (const 35%: 0.3225); raw-summary -0.1068 95% [-0.18, -0.0377]; raw wins 5/6
- Log: summary -0.7649 vs raw -0.5338; raw-summary 0.2311 95% [0.0835, 0.3746]
- Before shrink, Brier: summary 0.2761 vs raw 0.0958

## same actual models in both variants (n=2, YES=2)
- Brier: summary 0.4925 vs raw 0.3125 (const 35%: 0.4225); raw-summary -0.18 95% [-0.22, -0.14]; raw wins 2/2
- Log: summary -1.2181 vs raw -0.8238; raw-summary 0.3942 95% [0.3365, 0.452]
- Before shrink, Brier: summary 0.5725 vs raw 0.2425

**Decision rule:** not yet: 6 questions scored (need ~45+ or the full set)
