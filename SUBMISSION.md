# Problem 3 – Adversarial Market-Making Agent
**Candidate Name:** [TARUN KUMAR SINGH]  
**Institution & Roll Identifier:** [VIT BHOPAL | 23BCE11421]  
**GitHub Repository Link:** [https://github.com/TarunKumarSingh02/marketshield-ai]  
**Target Commit Hash:** [ec23172c93cc67fbe979dfc473e091684c7b4bda]

## 1. Problem Definition
Market makers post bid and ask quotes to earn spreads, but informed traders can execute immediately before adverse price moves. Accumulated inventory increases directional exposure. MarketShield explores adaptive quoting and bounded inventory under simulated normal, volatile and toxic order flow.

## 2. Solution Approach with usecase
1. Generate or replay sequential market events.
2. Estimate directional pressure, volatility and adverse fill markouts from observed history.
3. Quote both sides with dynamic spreads, inventory skew and position-aware quantities. Under elevated risk quote only the inventory-reducing side; when flat, abstain.
4. Validate and settle eligible fills with integer accounting, then observe the new market state.
5. Compare results against a fixed-spread agent on identical events.

We favor transparent, cheap online estimators over an opaque learned model; they need no training data and can react quickly, but may lag regime changes.

## 3. User Interface Design
A dependency-free CLI supports demo, seeded benchmarks, scenario selection, JSONL replay and JSON reports. No live trading or graphical interface is included.

## 4. System Architecture & Technical Approach
The event generator models latent regimes and informed orders correlated with subsequent price movements. Agents receive only public mid and inventory before quoting. Exponential moving averages maintain constant strategy state: flow alpha=0.08, absolute move alpha=0.05 and adverse markout alpha=0.10 on fills. Spread offsets grow with estimated volatility, directional imbalance and adverse markouts; inventory skew encourages reducing positions. Volatility above 1.45 ticks or absolute flow above 0.45 triggers reduce-only mode. The exchange validates prices, sizes and sequence before matching an aggressor's limit and volume. For side s (+1 buy, -1 sell), quantity q, price p, fee f, cash changes by -s*q*p-f*q; inventory changes by s*q. Equity equals cash plus inventory times mid. Integer ticks avoid floating-point settlement errors. Agent decisions and settlement are O(1) per event; metrics collection retains timing samples for percentile estimation.

## 5. Invariants, Concurrency & Edge Conditions
A single writer preserves event ordering. Quotes cannot cross the mid, fills cannot exceed quote size or available volume, and absolute inventory cannot exceed 20 units. Duplicate, skipped or discontinuous events and invalid quotes are rejected before settlement. At most one fill is allowed per event. Tests cover fee and PnL accounting, replay duplicates, partial fills, low prices, one-sided aggressive flow, malformed events, reduce-only behavior and causal decisions. Twenty-three automated tests passed, including randomized multi-regime inventory/accounting checks. Crash recovery is outside the simulator scope.

## 6. Empirical Benchmarks & Performance Metrics
Python 3.13.5, Linux x86_64, five reported logical CPUs, one worker; synthetic immediate matching, fee one tick/unit, base half-spread three ticks, order size two. Mixed seed 42 (100,000 events): adaptive PnL +18,972 versus baseline -2,121,408 tick-value units, maximum inventory six versus twenty; 1.143s elapsed, 87,466 paired events/s, adaptive p99 18.657 microseconds. Second seed 91 returned +23,532 versus -2,049,427. Calm +133,242, volatile +54, toxic -48 (100,000 each, seed 42). One million mixed events (seed 2026) returned +218,835 in 11.145s; peak inventory six. Values include fees and mark-to-market positions, not actual liquidation. Full reports are in results/. Seed 42 informed development; other seeds test the unchanged strategy. These are synthetic, not market profitability estimates.

## 7. Trade-Off Analysis & Scalability Limits
Reduce-only mode trades participation for risk reduction; it may miss profitable opportunities. Baseline lacks adaptive inventory controls, so comparison measures combined strategy effects. At 10x events, per-event processing remains constant but latency arrays and sorting dominate memory/time; use streaming quantile histograms and partition by instrument with a serialized ledger per instrument. Live trading requires durable order reconciliation, queue/latency modeling, capital and loss limits, and official venue integration. The tournament API is unspecified. No monetary loss bound is claimed.

## 8. AI Assistance Audit Log
ChatGPT (GPT-6.2) assisted coding, testing and documentation. The initial adaptive strategy widened quotes but continued accumulating exposure during persistent toxic trends: mixed seed 42 lost 448,192 tick-value units. Inspection showed spread capture did not compensate inventory losses. Added a soft inventory limit, stronger volatility widening and reduce-only logic, then reran benchmarks and invariant tests. Final mixed seed 42 was profitable but toxic-only still lost 48; no universal profit guarantee is made. Candidate should review and defend implementation before submission.
