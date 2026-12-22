# Public trading parameters

These are the public, paper-trading default parameters for this open-source project. They are research defaults, not financial advice and not a live-trading recommendation. No broker credentials, account data, or private strategy parameters belong in this repository.

| Parameter | Default | Meaning |
|---|---:|---|
| News recency decay | 180 minutes | Older news receives exponentially less weight |
| Base AI signal weight | 0.65 | Existing strategy signal remains primary |
| News score weight | 0.35 | News can confirm, weaken, or veto the base signal |
| Conflict weight in uncertainty | 0.45 | Disagreement between credible stories increases uncertainty |
| Event-risk weight in uncertainty | 0.35 | Earnings, regulation, hacks, and macro events increase uncertainty |
| Volatility weight in uncertainty | 0.20 | Market volatility increases uncertainty |
| Pause threshold | uncertainty ≥ 0.62 | Pause new paper trades and tighten the stop |
| Exit long threshold | combined signal ≤ -0.35 | Exit a paper long |
| Exit short threshold | combined signal ≥ 0.35 | Exit a paper short |
| Reduce threshold | absolute combined signal < 0.18 | Reduce an open paper position by 50% |
| Paper buy threshold | combined signal ≥ 0.45 and uncertainty < 0.45 | Open a paper long |
| Paper sell/short threshold | combined signal ≤ -0.45 and uncertainty < 0.45 | Open a paper short |
| Maximum paper position | 5% | Cap for a newly opened paper position |
| News event sentiment | -1 to +1 | Bearish to bullish |
| Credibility, relevance, novelty, event risk | 0 to 1 | Source and event quality inputs |

The machine-readable copy is in `parameters.json`. Changes to these defaults should include tests and a written safety justification.
