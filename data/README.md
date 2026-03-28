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
