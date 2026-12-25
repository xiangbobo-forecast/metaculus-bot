# Raw vs summary backtest (24 questions scored)

## all (n=24, YES=9)
- Brier: summary 0.2575 vs raw 0.2309 (const 35%: 0.235); raw-summary -0.0267 95% [-0.0625, 0.0064]; raw wins 11/24
- Log: summary -0.709 vs raw -0.6506; raw-summary 0.0584 95% [-0.0117, 0.1341]
- Before shrink, Brier: summary 0.3092 vs raw 0.2653

## same actual models in both variants (n=11, YES=6)
- Brier: summary 0.3037 vs raw 0.2847 (const 35%: 0.2861); raw-summary -0.019 95% [-0.0768, 0.0358]; raw wins 5/11
- Log: summary -0.8112 vs raw -0.7673; raw-summary 0.044 95% [-0.0734, 0.1677]
- Before shrink, Brier: summary 0.3368 vs raw 0.2982

**Decision rule:** not yet: 24 questions scored (need ~45+ or the full set)
