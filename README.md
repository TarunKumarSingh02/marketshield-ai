# MarketShield AI
## Problem 3 — Adversarial Market-Making Agent
Independent simulation for the Yubi Engineering Campus Challenge bonus track. No dependencies, credentials or live trading. Official tournament API, matching rules and market data were not supplied; this is not a verified tournament integration.

## Quick start (Python 3.13.5 reference runtime)
From the project root:

```sh
python -m src.cli demo
```

This single command runs both adaptive and fixed-spread agents end-to-end on 1,000 generated market events and prints JSON metrics. Python 3.13+ is recommended. No installation step is required beyond Python. On Windows `py` can replace `python`.

```sh
python -m unittest discover -s tests -v
python -m src.cli benchmark --count 100000 --seed 91 --output results/local_benchmark.json
python -m src.cli benchmark --count 1000000 --seed 2026
python -m src.cli benchmark --count 100000 --scenario toxic
python -m src.cli replay --input data/sample_events.jsonl
```

Container (optional): `docker build -t marketshield .` then `docker run --rm marketshield`. Docker recipe pins Python patch version; the base image tag is not content-digest pinned. Docker was unavailable in the development runtime and has not been verified. The project has no third-party dependencies. `make run` is an alternative if Make is installed.

## Architecture
`market.generate / read_events -> Exchange.step -> MarketMaker.quote -> risk validation -> match and settle -> reveal next mid -> MarketMaker.observe -> metrics`

- `src/model.py`: immutable integer tick messages, quote/config validation.
- `src/agent.py`: causal adaptive quoting using exponentially weighted flow, absolute mid movement, and adverse fill markouts. Both sides are limited by remaining inventory capacity. A softer limit curbs accumulation; high observed volatility (>1.45 ticks EWMA) or flow imbalance (>0.45 EWMA magnitude) enables reduce-only quoting.
- `src/exchange.py`: single writer, strict sequential event IDs and continuous mid-price checks. Each event can generate at most one fill, capped by available volume and quote size. The exchange updates inventory, cash and fees using integer arithmetic, checks quotes before execution and computes drawdown and markout.
- `src/market.py`: seeded synthetic markets with latent calm/toxic/volatile regimes, random liquidity, informed aggressive orders preceding price movement, and JSONL replay.
- `src/cli.py`: identical event stream fed to both strategies. Reports PnL, inventory, spread capture, fees, adverse markouts, latency and throughput.

### Accounting
For fill signed side `s` (+1 buy, -1 sell), quantity `q`, price `p`, and fee `f` per unit: `inventory += s*q`, `cash -= s*q*p + f*q`. Equity is `cash + inventory*mid`; drawdown is maximum peak-to-current equity decline. One price tick times one traded unit is a tick-value unit; no currency conversion is assumed. Final PnL includes mark-to-market inventory; a separate liquidation proxy deducts `(base_half_spread + fee)*abs(inventory)` but does not guarantee executable exit prices. The default hard limit is 20 units, order size 2, base half-spread 3 ticks, fee 1 tick/unit.

### Timing and causality
The agent receives only current mid and inventory when choosing a quote. It sees current event direction and price movement only after execution. Simulator event data contains the next mid but it is not passed to `quote`. The baseline uses identical fees, order sizes and hard position cap, but no adaptive spread, skew, soft cap or defensive mode. This is an aggregate strategy comparison, not an isolated attribution experiment.

### Replay input
One JSON object per line, exactly the fields in `Event`:

```json
{"seq":0,"mid":100000,"side":1,"reach":5,"volume":2,"next_mid":100003}
```

`seq` starts at zero and increases by one; each `mid` equals the prior `next_mid`. `side` is +1 for aggressive buyer, -1 for seller, 0 for no trade. `reach` is the aggressor's distance from mid, `volume` available units. Both prices must be >=2. Duplicate JSON keys, invalid messages, non-contiguous sequences and unsafe quotes are rejected. `next_mid` is revealed after matching, never used by the quoting function.

## Measured results
See `results/` for full JSON and the test log. Seed 42 mixed was used during development; seed 91 and stress seed 2026 were evaluated after final strategy changes. Toxic-only and volatile-only results show limits of the policy. In these seeded tests the baseline can hold substantial inventory in trending markets, exaggerating losses relative to adaptive risk controls. These are controlled simulations, not proof of market profitability.

## Limits / next steps
Instant fills based on aggressor limit, no order book queue, latency, partial cancellation, competition, capital/margin constraints, exchange persistence, or market impact. A hard inventory bound is not a bound on monetary loss. Single-writer processing ensures ordering only within a running instance, not exactly-once recovery after crash. For a production venue add an official protocol adapter, idempotent order/fill IDs, asynchronous cancel acknowledgements, position reconciliation, durable journal, notional and loss limits, realistic execution/fee model, and backtests on independently sourced market data. Parallelize by instrument, not by event within one inventory ledger. Timing samples consume O(N) memory; use bounded histograms for long-running telemetry. No real orders are placed.

## Submission
See `SUBMISSION.md` (under 800 words) and `SUBMIT_INSTRUCTIONS.md`. Do not change the existing VoiceGuard repository. The challenge selects one core problem: confirm eligibility before submitting a second entry. Fill in candidate details and URL, commit the tested code, write its SHA in the report and commit that report; submit the final frozen HEAD SHA to the coordinator (a commit cannot contain its own hash).
