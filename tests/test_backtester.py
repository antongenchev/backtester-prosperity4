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
