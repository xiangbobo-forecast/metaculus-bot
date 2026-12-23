# Raw vs summary backtest (12 questions scored)

## all (n=12, YES=7)
- Brier: summary 0.273 vs raw 0.2281 (const 35%: 0.2975); raw-summary -0.0449 95% [-0.1035, 0.0145]; raw wins 7/12
- Log: summary -0.7435 vs raw -0.6437; raw-summary 0.0997 95% [-0.0254, 0.2227]
- Before shrink, Brier: summary 0.2691 vs raw 0.1908

## same actual models in both variants (n=6, YES=5)
- Brier: summary 0.3901 vs raw 0.3471 (const 35%: 0.3725); raw-summary -0.043 95% [-0.1392, 0.0578]; raw wins 4/6
- Log: summary -0.9968 vs raw -0.897; raw-summary 0.0998 95% [-0.1146, 0.303]
- Before shrink, Brier: summary 0.4221 vs raw 0.3358

**Decision rule:** not yet: 12 questions scored (need ~45+ or the full set)
