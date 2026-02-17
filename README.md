# infinitrade

An MVP-ready scaffold for an AI trading system targeting Polymarket BTC 5–10 minute Up/Down markets.

## What is included

- A documented architecture for both live trading and offline research.
- A minimal in-process event-driven runtime with the core components wired together.
- Interfaces you can extend for real connectors (Polymarket CLOB, exchange feed, reference feed, model serving, and execution).

## Quickstart

```bash
python -m infinitrade.main
```

You should see a small simulation of events flowing through:

1. event bus
2. feature engine
3. inference service
4. strategy layer
5. risk check
6. paper execution path


## Design notes

- Strategy decisions are **cost-aware** and abstain when edge is below threshold.
- Risk limits enforce both max position and per-minute order throttling with a rolling time window.
- Order size scales with edge (bounded by configuration) to keep exposure proportional.

## Next steps

- Replace simulated collectors with real WebSocket connectors.
- Persist raw events to a partitioned data lake.
- Add a real calibrated model (e.g., LightGBM) in `InferenceService`.
- Extend execution to Polymarket order placement and reconciliation.
- Implement hard risk limits and kill switch integration.

See [`docs/architecture.md`](docs/architecture.md) for a detailed architecture map.
