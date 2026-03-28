# Prosperity 4 Backtester — Design Spec
**Date:** 2026-03-27

## Overview

A Python CLI backtester for the IMC Prosperity 4 algorithmic trading competition. Built as a thin wrapper around `prosperity3bt` (jmerle's open-source backtester), extended with Prosperity 4 product/position-limit configuration. Runs against P3 market data as a proxy until P4 data is released.

**Goals:**
- Fast iteration on strategy logic (quick feedback loop)
- Rich P&L and trade analysis output
- Visualizer-compatible JSON log output (compatible with jmerle's P2/P3 visualizers)

---

## Architecture

```
backtester/
├── backtester.py          # CLI entrypoint — thin wrapper around prosperity3bt
├── datamodel.py           # P4 datamodel (adapted from P3, updated for P4 products)
├── config.py              # P4 product registry: position limits, listing metadata
├── data/                  # Market data CSVs (prices + trades per round/day)
│   └── README.md          # Instructions for adding P4 data when available
├── strategies/            # Trader algorithm files live here
│   └── example.py         # Example Trader class
└── requirements.txt       # prosperity3bt + dependencies
```

**Flow:**
1. User writes a `Trader` class in `strategies/`
2. `backtester.py` CLI loads the strategy, reads CSVs from `data/`, and delegates simulation to `prosperity3bt`'s engine with P4 config injected
3. Output: visualizer-compatible JSON log (stdout or `--out` file) + optional terminal P&L summary

---

## CLI Interface

```bash
# Run against a specific round (all days)
python backtester.py strategies/my_algo.py 1

# Run a specific round + day
python backtester.py strategies/my_algo.py 1-0

# Run multiple rounds
python backtester.py strategies/my_algo.py 1 2 3

# Write log to file (for visualizer upload)
python backtester.py strategies/my_algo.py 1 --out results/round1.log

# Print P&L summary to terminal
python backtester.py strategies/my_algo.py 1 --print

# Auto-open in browser visualizer
python backtester.py strategies/my_algo.py 1 --vis

# Control trade matching strictness
python backtester.py strategies/my_algo.py 1 --match-trades worse
```

Flags mirror `prosperity3bt`'s interface for familiarity. `--out` is the main addition.

---

## Data

- **Format:** Semicolon-delimited CSVs following `prosperity3bt` naming convention:
  - `data/prices_round_{R}_day_{D}.csv`
  - `data/trades_round_{R}_day_{D}_nn.csv`
- **Initial data:** P3 data (rounds 1–5, days 0–2) used as proxy during development
- **P4 data:** Drop new CSVs into `data/` when available — no code changes required

---

## Configuration (`config.py`)

Defines P4 product registry with position limits. Seeded from P3 products; updated each round as P4 announces new products.

```python
PRODUCTS = {
    "RAINFOREST_RESIN": {"position_limit": 50},
    "KELP":             {"position_limit": 50},
    "SQUID_INK":        {"position_limit": 50},
    # Add P4 products here as they are announced
}
```

One file to update when new products or limits are announced.

---

## Order Matching & P&L

Fully delegated to `prosperity3bt`. Inherited behaviors:

- **Order matching:** Depth-first (bot book), then market trades at submitted price if depth exhausted
- **Position limits:** All orders for a product cancelled if any would breach the limit
- **P&L:** Realized from fills + unrealized mark-to-market at mid-price per tick
- **State persistence:** `traderData` string passed through between ticks
- **Conversions:** Supported for products using the conversion mechanic (e.g., MACARONS)
- **Log format:** Identical to `prosperity3bt` — compatible with jmerle's P2/P3 visualizers

---

## Dependencies

- `prosperity3bt` — simulation engine, order matching, log output
- Python >= 3.9

---

## Out of Scope

- Web UI or notebook interface (CLI only for now)
- Custom order matching reimplementation
- Optimizer / parameter sweep tooling
