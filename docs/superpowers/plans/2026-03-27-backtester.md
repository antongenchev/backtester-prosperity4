# Prosperity 4 Backtester Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI backtester for Prosperity 4 that wraps `prosperity3bt`'s simulation engine with P4-specific config and visualizer-compatible output.

**Architecture:** Thin Python wrapper around `prosperity3bt`'s `run_backtest()` Python API. `config.py` holds P4 product/position-limit definitions. `backtester.py` is the CLI entrypoint that loads a trader file, runs it against market data, and outputs visualizer-compatible JSON logs plus a terminal P&L summary.

**Tech Stack:** Python 3.9+, `prosperity3bt` (simulation engine + order matching), `typer`/`argparse` (CLI), `pytest` (tests)

---

### Task 1: Project skeleton and dependencies

**Files:**
- Create: `requirements.txt`
- Create: `data/.gitkeep`
- Create: `strategies/.gitkeep`

- [ ] **Step 1: Create requirements.txt**

```
prosperity3bt>=1.0.0
pytest>=7.0.0
```

- [ ] **Step 2: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: prosperity3bt installs successfully. Verify with `prosperity3bt --help`.

- [ ] **Step 3: Create placeholder files**

```bash
touch data/.gitkeep strategies/.gitkeep
```

- [ ] **Step 4: Commit**

```bash
git init
git add requirements.txt data/.gitkeep strategies/.gitkeep
git commit -m "chore: project skeleton and dependencies"
```

---

### Task 2: datamodel.py

**Files:**
- Create: `datamodel.py`
- Create: `tests/test_datamodel.py`

The `datamodel.py` must be importable by trader algorithms. It must be API-compatible with what the Prosperity platform provides.

- [ ] **Step 1: Write the failing test**

Create `tests/test_datamodel.py`:

```python
from datamodel import (
    Listing, Order, OrderDepth, Trade, TradingState,
    Observation, ConversionObservation, ProsperityEncoder,
)
import json


def test_order_creation():
    o = Order("RAINFOREST_RESIN", 9999, 10)
    assert o.symbol == "RAINFOREST_RESIN"
    assert o.price == 9999
    assert o.quantity == 10


def test_order_depth():
    od = OrderDepth()
    od.buy_orders[9999] = 10
    od.sell_orders[10001] = -10
    assert od.buy_orders[9999] == 10
    assert od.sell_orders[10001] == -10


def test_trading_state_serialization():
    state = TradingState(
        traderData="",
        timestamp=0,
        listings={},
        order_depths={},
        own_trades={},
        market_trades={},
        position={},
        observations=Observation({}, {}),
    )
    encoded = json.dumps(state, cls=ProsperityEncoder)
    assert "timestamp" in encoded


def test_conversion_observation_fields():
    co = ConversionObservation(
        bidPrice=100.0,
        askPrice=101.0,
        transportFees=0.5,
        exportTariff=0.1,
        importTariff=0.1,
        sugarPrice=50.0,
        sunlightIndex=7.5,
    )
    assert co.bidPrice == 100.0
    assert co.sunlightIndex == 7.5
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_datamodel.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'datamodel'`

- [ ] **Step 3: Write datamodel.py**

Create `datamodel.py`:

```python
"""
Prosperity 4 datamodel — API-compatible with the IMC Prosperity platform.
Adapted from prosperity3bt's datamodel with P4 field additions.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional

# Type aliases
Time = int
Symbol = str
Product = str
Position = int
UserId = str
ObservationValue = int


@dataclass
class Listing:
    symbol: Symbol
    product: Product
    denomination: Product


@dataclass
class ConversionObservation:
    bidPrice: float
    askPrice: float
    transportFees: float
    exportTariff: float
    importTariff: float
    sugarPrice: float
    sunlightIndex: float


@dataclass
class Observation:
    plainValueObservations: Dict[Product, ObservationValue]
    conversionObservations: Dict[Product, ConversionObservation]


@dataclass
class Order:
    symbol: Symbol
    price: int
    quantity: int

    def __str__(self) -> str:
        return f"Order({self.symbol}, {self.price}, {self.quantity})"

    def __repr__(self) -> str:
        return self.__str__()


@dataclass
class OrderDepth:
    buy_orders: Dict[int, int] = field(default_factory=dict)
    sell_orders: Dict[int, int] = field(default_factory=dict)


@dataclass
class Trade:
    symbol: Symbol
    price: int
    quantity: int
    buyer: Optional[UserId]
    seller: Optional[UserId]
    timestamp: int = 0

    def __str__(self) -> str:
        return (
            f"Trade({self.symbol}, {self.price}, {self.quantity}, "
            f"{self.buyer}, {self.seller}, {self.timestamp})"
        )

    def __repr__(self) -> str:
        return self.__str__()


@dataclass
class TradingState:
    traderData: str
    timestamp: Time
    listings: Dict[Symbol, Listing]
    order_depths: Dict[Symbol, OrderDepth]
    own_trades: Dict[Symbol, List[Trade]]
    market_trades: Dict[Symbol, List[Trade]]
    position: Dict[Product, Position]
    observations: Observation

    def toJSON(self) -> str:
        return json.dumps(self, cls=ProsperityEncoder, separators=(",", ":"))


class ProsperityEncoder(json.JSONEncoder):
    def default(self, o):
        return o.__dict__
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_datamodel.py -v
```

Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add datamodel.py tests/test_datamodel.py
git commit -m "feat: add P4-compatible datamodel"
```

---

### Task 3: config.py — P4 product registry

**Files:**
- Create: `config.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_config.py`:

```python
from config import PRODUCTS, get_position_limit


def test_products_dict_not_empty():
    assert len(PRODUCTS) > 0


def test_known_product_has_position_limit():
    assert "RAINFOREST_RESIN" in PRODUCTS
    assert PRODUCTS["RAINFOREST_RESIN"]["position_limit"] > 0


def test_get_position_limit_known_product():
    assert get_position_limit("RAINFOREST_RESIN") == 50


def test_get_position_limit_unknown_product_returns_default():
    assert get_position_limit("UNKNOWN_PRODUCT") == 20
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_config.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'config'`

- [ ] **Step 3: Write config.py**

Create `config.py`:

```python
"""
Prosperity 4 product registry.

Position limits are seeded from Prosperity 3. Update this file each round
when P4 announces new products or revised limits.
"""
from typing import Dict, Any

# Maps product symbol -> configuration dict
# Update position_limit values when P4 announces official limits.
PRODUCTS: Dict[str, Dict[str, Any]] = {
    # --- Prosperity 3 Round 1 products (P4 placeholders) ---
    "RAINFOREST_RESIN": {"position_limit": 50},
    "KELP":             {"position_limit": 50},
    "SQUID_INK":        {"position_limit": 50},

    # --- Prosperity 3 Round 2 products ---
    "CROISSANTS":       {"position_limit": 250},
    "JAMS":             {"position_limit": 350},
    "DJEMBES":          {"position_limit": 60},
    "PICNIC_BASKET1":   {"position_limit": 60},
    "PICNIC_BASKET2":   {"position_limit": 100},

    # --- Prosperity 3 Round 3 products (options) ---
    "VOLCANIC_ROCK":                {"position_limit": 400},
    "VOLCANIC_ROCK_VOUCHER_9500":   {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_9750":   {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_10000":  {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_10250":  {"position_limit": 200},
    "VOLCANIC_ROCK_VOUCHER_10500":  {"position_limit": 200},

    # --- Prosperity 3 Round 4 products (conversion) ---
    "MAGNIFICENT_MACARONS": {"position_limit": 75},
}

_DEFAULT_POSITION_LIMIT = 20


def get_position_limit(symbol: str) -> int:
    """Return position limit for a product, defaulting to 20 if unknown."""
    return PRODUCTS.get(symbol, {}).get("position_limit", _DEFAULT_POSITION_LIMIT)
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_config.py -v
```

Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add config.py tests/test_config.py
git commit -m "feat: add P4 product registry config"
```

---

### Task 4: backtester.py — CLI entrypoint

**Files:**
- Create: `backtester.py`
- Create: `tests/test_backtester.py`

- [ ] **Step 1: Write the failing test**

Create `tests/test_backtester.py`:

```python
import sys
from pathlib import Path

# Ensure project root is on path so strategies can import datamodel
sys.path.insert(0, str(Path(__file__).parent.parent))

from backtester import load_trader, parse_round_day, summarise_results


def test_parse_round_day_round_only():
    assert parse_round_day("1") == (1, None)


def test_parse_round_day_round_and_day():
    assert parse_round_day("1-0") == (1, 0)


def test_parse_round_day_negative_day():
    assert parse_round_day("1--2") == (1, -2)


def test_load_trader(tmp_path):
    algo = tmp_path / "algo.py"
    algo.write_text(
        "class Trader:\n"
        "    def run(self, state):\n"
        "        return {}, 0, ''\n"
    )
    trader = load_trader(str(algo))
    assert hasattr(trader, "run")


def test_summarise_results_empty():
    total = summarise_results([], print_output=False)
    assert total == 0.0
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_backtester.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'backtester'`

- [ ] **Step 3: Write backtester.py**

Create `backtester.py`:

```python
#!/usr/bin/env python3
"""
Prosperity 4 backtester CLI.

Wraps prosperity3bt's simulation engine with P4-specific product config
and visualizer-compatible JSON log output.

Usage:
    python backtester.py strategies/my_algo.py 1
    python backtester.py strategies/my_algo.py 1-0
    python backtester.py strategies/my_algo.py 1 2 --print
    python backtester.py strategies/my_algo.py 1 --out results/round1.log
    python backtester.py strategies/my_algo.py 1 --vis
    python backtester.py strategies/my_algo.py 1 --data data/ --match-trades worse
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
import webbrowser
from pathlib import Path
from typing import List, Optional, Tuple

from prosperity3bt.file_reader import FileSystemReader, PackageResourcesReader
from prosperity3bt.models import BacktestResult, TradeMatchingMode
from prosperity3bt.runner import run_backtest


def load_trader(algo_path: str) -> object:
    """Load and instantiate the Trader class from an algorithm file."""
    path = Path(algo_path).resolve()
    algo_dir = str(path.parent)
    # Add project root and algo dir to sys.path so datamodel is importable
    project_root = str(Path(__file__).parent)
    for p in [project_root, algo_dir]:
        if p not in sys.path:
            sys.path.insert(0, p)

    spec = importlib.util.spec_from_file_location("algo", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Trader()


def parse_round_day(arg: str) -> Tuple[int, Optional[int]]:
    """Parse '1' -> (1, None) or '1-0' -> (1, 0) or '1--2' -> (1, -2)."""
    # Split on first hyphen that is not a leading minus on day
    # Format: ROUND-DAY where DAY may be negative (e.g. 1--2)
    if arg.count("-") == 0:
        return int(arg), None
    # Find the split point: first '-' that is preceded by a digit
    for i, ch in enumerate(arg):
        if ch == "-" and i > 0 and arg[i - 1].isdigit():
            return int(arg[:i]), int(arg[i:])
    return int(arg), None


def summarise_results(results: List[BacktestResult], print_output: bool = True) -> float:
    """Print per-day P&L and return total. Returns 0.0 if no results."""
    total = 0.0
    for result in results:
        if not result.activity_logs:
            continue
        # Last activity log row's last column is cumulative P&L for the day
        pnl = float(result.activity_logs[-1].columns[-1])
        total += pnl
        if print_output:
            print(f"  Round {result.round_num}, Day {result.day_num}: {pnl:>12,.2f}")
    if print_output and results:
        print(f"  {'Total':>24}: {total:>12,.2f}")
    return total


def write_log(results: List[BacktestResult], out_path: Path) -> None:
    """Write visualizer-compatible JSON log file."""
    from prosperity3bt.__main__ import merge_results, write_output

    merged = merge_results(results)
    write_output(merged, out_path)


def run_days(
    trader,
    file_reader,
    round_num: int,
    day_num: Optional[int],
    match_mode: TradeMatchingMode,
) -> List[BacktestResult]:
    """Run a round (all days) or a specific round-day. Returns list of results."""
    results = []
    days = [day_num] if day_num is not None else [-2, -1, 0]

    for day in days:
        try:
            result = run_backtest(
                trader=trader,
                file_reader=file_reader,
                round_num=round_num,
                day_num=day,
                print_output=False,
                trade_matching_mode=match_mode,
                no_names=True,
                show_progress_bar=True,
            )
            results.append(result)
        except FileNotFoundError:
            pass  # Day data not available — skip silently

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prosperity 4 backtester",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("algo", help="Path to trader algorithm Python file")
    parser.add_argument(
        "rounds",
        nargs="+",
        help="Rounds/days to run. Examples: '1' (round 1 all days), '1-0' (round 1 day 0)",
    )
    parser.add_argument("--out", help="Write visualizer-compatible log to this file path")
    parser.add_argument("--print", action="store_true", dest="print_summary", help="Print P&L summary")
    parser.add_argument("--vis", action="store_true", help="Open output in browser visualizer")
    parser.add_argument("--data", help="Path to custom CSV data directory (for P4 data)")
    parser.add_argument(
        "--match-trades",
        choices=["all", "worse", "none"],
        default="all",
        dest="match_trades",
        help="Trade matching strictness (default: all)",
    )
    args = parser.parse_args()

    trader = load_trader(args.algo)
    file_reader = FileSystemReader(Path(args.data)) if args.data else PackageResourcesReader()
    match_mode = TradeMatchingMode[args.match_trades]

    all_results: List[BacktestResult] = []
    for round_arg in args.rounds:
        round_num, day_num = parse_round_day(round_arg)
        all_results.extend(run_days(trader, file_reader, round_num, day_num, match_mode))

    # Default behaviour: always print summary
    summarise_results(all_results, print_output=True)

    out_path: Optional[Path] = None
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        write_log(all_results, out_path)
        print(f"\nLog written to {out_path}")

    if args.vis:
        if out_path is None:
            import tempfile
            out_path = Path(tempfile.mktemp(suffix=".log"))
            write_log(all_results, out_path)
        visualizer_url = (
            "https://jmerle.github.io/imc-prosperity-3-visualizer/"
            f"?url=file://{out_path.absolute()}"
        )
        webbrowser.open(visualizer_url)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_backtester.py -v
```

Expected: 5 tests PASS

- [ ] **Step 5: Commit**

```bash
git add backtester.py tests/test_backtester.py
git commit -m "feat: add backtester CLI entrypoint"
```

---

### Task 5: strategies/example.py — example trader

**Files:**
- Create: `strategies/example.py`

- [ ] **Step 1: Create the example strategy**

Create `strategies/example.py`:

```python
"""
Example Prosperity 4 trader: simple market maker on RAINFOREST_RESIN.

RAINFOREST_RESIN has a stable fair value of ~10,000 SeaShells.
We post bids 1 below fair value and asks 1 above fair value,
sized to stay within the position limit.
"""
from datamodel import Order, TradingState

FAIR_VALUE = 10_000
POSITION_LIMIT = 50


class Trader:
    def run(self, state: TradingState) -> tuple:
        result = {}

        if "RAINFOREST_RESIN" in state.order_depths:
            pos = state.position.get("RAINFOREST_RESIN", 0)
            buy_capacity = POSITION_LIMIT - pos
            sell_capacity = POSITION_LIMIT + pos

            orders = []
            if buy_capacity > 0:
                orders.append(Order("RAINFOREST_RESIN", FAIR_VALUE - 1, buy_capacity))
            if sell_capacity > 0:
                orders.append(Order("RAINFOREST_RESIN", FAIR_VALUE + 1, -sell_capacity))

            result["RAINFOREST_RESIN"] = orders

        return result, 0, state.traderData
```

- [ ] **Step 2: Smoke-test the example strategy runs without error**

```bash
python backtester.py strategies/example.py 1-0 --print
```

Expected: Output shows P&L for Round 1, Day 0 with no exceptions.

- [ ] **Step 3: Commit**

```bash
git add strategies/example.py
git commit -m "feat: add example market-maker strategy"
```

---

### Task 6: data/README.md

**Files:**
- Create: `data/README.md`

- [ ] **Step 1: Create data README**

Create `data/README.md`:

```markdown
# Market Data

This directory holds CSV market data files for backtesting.

## Current state

Prosperity 4 data is not yet available. The backtester defaults to using
the market data bundled inside `prosperity3bt` (Prosperity 3 rounds 1–5).

## Adding Prosperity 4 data

When P4 data becomes available (typically released each round on the
competition platform), place the CSV files here using this naming convention:

```
prices_round_{R}_day_{D}.csv
trades_round_{R}_day_{D}_nn.csv
```

Where:
- `R` = round number (1–5)
- `D` = day number (-2, -1, or 0)
- `_nn` = anonymized counterparty names

Then run with the `--data` flag:

```bash
python backtester.py strategies/my_algo.py 1 --data data/
```

## CSV format

**prices_round_R_day_D.csv** — semicolon-delimited:
```
timestamp;product;bid_price_1;bid_volume_1;...;ask_price_3;ask_volume_3;mid_price
```

**trades_round_R_day_D_nn.csv** — semicolon-delimited:
```
timestamp;symbol;price;quantity;buyer;seller
```
```

- [ ] **Step 2: Commit**

```bash
git add data/README.md
git commit -m "docs: add data directory README with P4 data instructions"
```

---

### Task 7: Full run test

- [ ] **Step 1: Run all unit tests**

```bash
pytest tests/ -v
```

Expected: All tests PASS (no failures, no errors)

- [ ] **Step 2: Run backtester end-to-end on round 1**

```bash
python backtester.py strategies/example.py 1
```

Expected: Terminal output showing P&L for Round 1 Days -2, -1, 0 plus a Total line.

- [ ] **Step 3: Verify log output is generated**

```bash
python backtester.py strategies/example.py 1-0 --out /tmp/test.log
cat /tmp/test.log | python -m json.tool | head -20
```

Expected: Valid JSON output, no errors.

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "test: verify end-to-end backtester run"
```
