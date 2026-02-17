# Core Architecture: Polymarket BTC 5–10m Up/Down Bot

This project uses two tightly coupled systems:

1. **Research system** (collect data → train model → backtest)
2. **Live trading system** (stream data → predict → place orders → manage risk)

## 1) Live Trading Architecture

### A. Market Selector (Polymarket-specific)

- Polls Gamma/market metadata.
- Tracks the currently active BTC market.
- Maintains active market context: start/end times and token IDs.

### B. Data Ingestion Layer (real-time feeds)

Three critical streams:

1. **Polymarket CLOB WebSocket**
   - order book updates (UP and DOWN)
   - trades/fills
   - own order status updates
2. **BTC exchange feed** (start with one exchange)
   - trade stream
   - L2 order book stream
3. **Settlement/reference feed**
   - preferably the same source used for market resolution

Every event should include:

- `exchange_timestamp` (if available)
- `local_receive_timestamp` (always)

### C. Event Bus

All normalized events enter a common bus, e.g.:

- `pm_book_events`
- `pm_trade_events`
- `btc_book_events`
- `btc_trade_events`
- `reference_price_events`

### D. Feature Engine

Build rolling features every second (or faster):

- Polymarket microstructure: spread, mid, depth, imbalance
- BTC microstructure: short-horizon returns, volatility, OFI
- Reference-feed consistency: staleness and basis

Outputs:

- online feature store (in-memory/Redis)
- raw append-only event logs

### E. Inference Service

Consumes feature vectors and outputs calibrated **`p(UP)`**.

### F. Strategy + Execution Engine

Decision layer:

- read executable prices (`UP_ask`, `DOWN_ask`)
- compute EV net of spread, fees, and slippage
- trade only when edge exceeds threshold

Execution layer:

- place/cancel orders
- track positions and fills
- reconcile state safely on disconnect/retry

### G. Risk Manager

Hard constraints:

- max position per market
- max daily loss / drawdown stop
- max orders per minute
- kill switch for stale data or degraded confidence

### H. Monitoring + Alerts

Track:

- latency budget across the pipeline
- fill rate, slippage, fee drag
- PnL and drawdown
- calibration and win-rate drift

## 2) Research / Training Architecture

### A. Data Lake

Store all raw feed messages in append-only partitions by source/date/hour/market.

### B. Label Builder

Build settlement-correct labels from the market resolution definition and exact interval boundaries.

### C. Dataset Builder

Join features at decision time `t` to labels at `t + horizon` with strict as-of joins and latency simulation.

### D. Backtest Engine

Event-driven and book-aware:

- replay depth snapshots/updates
- simulate fills with latency and depth constraints
- include fees/slippage
- reject orders that would miss

### E. Model Training + Calibration

Suggested progression:

1. LightGBM/XGBoost baseline
2. sequence model for order-book dynamics
3. calibrated ensemble for robust probabilities

## System Diagram

```mermaid
flowchart LR
  A[Gamma / Market metadata] --> B[Market Selector]
  B --> C[Active Market Cache: token IDs, window times]

  D[Polymarket CLOB WS] --> E[Event Bus]
  F[BTC Exchange WS] --> E
  G[Reference/Settlement Feed] --> E

  E --> H[Raw Event Log / Data Lake]
  E --> I[Rolling Feature Engine]
  I --> J[Online Feature Store (Redis/In-mem)]

  J --> K[Inference Service (p(UP))]
  K --> L[Decision Policy (edge after costs)]
  L --> M[Execution Engine]
  M --> N[Polymarket Orders API]

  M --> O[Positions & PnL]
  O --> P[Risk Manager + Kill Switch]
  P --> M

  O --> Q[Monitoring + Alerts]
  K --> Q
  I --> Q

  H --> R[Offline: Label Builder + Dataset Builder]
  R --> S[Training + Backtesting]
  S --> K
```

## MVP Build Order

- single machine and in-process queues
- three collectors (Polymarket, one exchange, one reference feed)
- raw logs to disk first
- simple feature engine and baseline model
- paper trading before real capital
- strict risk switches from day one
