# Prosperity 4 Backtester

A Python CLI backtester for the [IMC Prosperity 4](https://prosperity.imc.com/) algorithmic trading competition. Wraps the `prosperity3bt` simulation engine with Prosperity 4 product configuration and visualizer-compatible output.

## Quick Start

```bash
pip install -r requirements.txt
python backtester.py strategies/example.py 1
```

## Usage

```bash
# Backtest round 1 (all days)
python backtester.py strategies/my_algo.py 1

# Backtest a specific round and day
python backtester.py strategies/my_algo.py 1-0

# Backtest multiple rounds
python backtester.py strategies/my_algo.py 1 2 3

# Write visualizer-compatible log file
python backtester.py strategies/my_algo.py 1 --out results/round1.log

# Open output in browser visualizer
python backtester.py strategies/my_algo.py 1 --vis

# Use custom P4 data directory
python backtester.py strategies/my_algo.py 1 --data data/

# Change trade matching mode (all / worse / none)
python backtester.py strategies/my_algo.py 1 --match-trades worse
```

## Writing a Strategy

Create a Python file in `strategies/` with a `Trader` class:

```python
from datamodel import Order, TradingState

class Trader:
    def run(self, state: TradingState) -> tuple:
        result = {}
        # your logic here
        return result, 0, state.traderData
```

See `strategies/example.py` for a simple market-maker on RAINFOREST_RESIN.

## Market Data

The backtester currently uses Prosperity 3 data (bundled inside `prosperity3bt`) as a proxy until Prosperity 4 data is released. See `data/README.md` for instructions on adding P4 data when it becomes available.

## Visualizer

Log files written with `--out` are compatible with the [IMC Prosperity 3 Visualizer](https://jmerle.github.io/imc-prosperity-3-visualizer/).

## Product Configuration

`config.py` holds position limits for all known products. Update it each round as Prosperity 4 announces new products.

## Project Structure

```
backtester.py       # CLI entrypoint
datamodel.py        # P4-compatible trading datamodel
config.py           # Product registry and position limits
strategies/         # Put your trader algorithms here
data/               # Market data CSVs (P4 data goes here)
tests/              # Unit tests
```
