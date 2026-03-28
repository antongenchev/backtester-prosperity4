#!/usr/bin/env python3
"""
Prosperity 4 backtester CLI.

Wraps prosperity3bt's simulation engine with P4-specific product config
and visualizer-compatible JSON log output.

Usage:
    python backtester.py strategies/my_algo.py 1
    python backtester.py strategies/my_algo.py 1-0
    python backtester.py strategies/my_algo.py 1 2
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
    if arg.count("-") == 0:
        return int(arg), None
    # Find the split point: first '-' that is preceded by a digit
    for i, ch in enumerate(arg):
        if ch == "-" and i > 0 and arg[i - 1].isdigit():
            day_str = arg[i + 1:]  # strip the separator '-'
            day = int(day_str) if not day_str.startswith("-") else -int(day_str[1:])
            return int(arg[:i]), day
    return int(arg), None


def summarise_results(results: List[BacktestResult], print_output: bool = True) -> float:
    """Print per-day P&L and return total. Returns 0.0 if no results."""
    total = 0.0
    for result in results:
        if not result.activity_logs:
            continue
        # Sum P&L across all products at the last timestamp
        last_timestamp = result.activity_logs[-1].timestamp
        pnl = 0.0
        for row in reversed(result.activity_logs):
            if row.timestamp != last_timestamp:
                break
            pnl += float(row.columns[-1])
        total += pnl
        if print_output:
            print(f"  Round {result.round_num}, Day {result.day_num}: {pnl:>12,.2f}")
    if print_output and results:
        print(f"  {'Total':>24}: {total:>12,.2f}")
    return total


def write_log(results: List[BacktestResult], out_path: Path) -> None:
    """Write visualizer-compatible log file (prosperity3bt format)."""
    from functools import reduce
    from prosperity3bt.__main__ import merge_results, write_output

    if not results:
        return

    merged = reduce(
        lambda a, b: merge_results(a, b, merge_profit_loss=True, merge_timestamps=True),
        results,
    )
    write_output(out_path, merged)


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
                print_output=True,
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
            with tempfile.NamedTemporaryFile(suffix=".log", delete=False) as f:
                out_path = Path(f.name)
            write_log(all_results, out_path)
        visualizer_url = (
            "https://jmerle.github.io/imc-prosperity-3-visualizer/"
            f"?url=file://{out_path.absolute()}"
        )
        webbrowser.open(visualizer_url)


if __name__ == "__main__":
    main()
