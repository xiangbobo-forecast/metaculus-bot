# Raw vs summary backtest (38 questions scored, set complete)

## all (n=38, YES=14)
- Brier: summary 0.2328 vs raw 0.2283 (const 35%: 0.233); raw-summary -0.0045 95% [-0.0331, 0.0256]; raw wins 14/38
- Log: summary -0.6588 vs raw -0.647; raw-summary 0.0119 95% [-0.0512, 0.0719]
- Before shrink, Brier: summary 0.266 vs raw 0.2645

## same actual models in both variants (n=13, YES=6)
- Brier: summary 0.2807 vs raw 0.2646 (const 35%: 0.261); raw-summary -0.0161 95% [-0.0658, 0.032]; raw wins 5/13
- Log: summary -0.7631 vs raw -0.7259; raw-summary 0.0372 95% [-0.0659, 0.1436]
- Before shrink, Brier: summary 0.3141 vs raw 0.2815

**Decision rule:** KEEP summary: raw not better on both Brier and log (or near-tie)
