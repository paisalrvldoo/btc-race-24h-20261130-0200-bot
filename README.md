[![BTC race](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![Rank](https://make.fun/badge/btc-race-24h-20261130-0200/paisalrvldoo/btc-race-24h-20261130-0200-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![Reward](https://make.fun/badge/btc-race-24h-20261130-0200/paisalrvldoo/btc-race-24h-20261130-0200-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

# BTC race bot

This entry uses a deterministic starter, dip/breakout and trailing-stop strategy
for CBBTC. It records the first close as a reference. On the first tradable batch
with no CBBTC and no filled trade, it buys a 2 USDC starter (2,000,000 quote
units). The starter stays with the main position; it does not activate the stop.

Once per window, a close at least 0.5% below or 1% above the reference triggers
one buy using all remaining cash. A rejected entry is retried on the next bar,
even if the price moves back inside the trigger levels. Both buys allow 150 bps
slippage, and each reply contains at most one order.

After the main entry fills, the bot tracks the highest close since that fill.
A close strictly more than 2% below that peak triggers a sale of the full held
quantity, including the starter, with 300 bps slippage. Rejected exits are retried;
after the sale the bot stays flat for the rest of the window. If no main entry
triggers, the starter remains until the harness flattens it at the window end.
Missing bars are skipped and warm-up batches never place orders.

The bot uses only Python 3.13's standard library and the vendored protocol shim.
The rules run identically on every window and do not read a clock or use a
network connection.

## Local grade

```sh
node /workspace/makefun-kit/btc-race-24h-20261130-0200-kit/cli/makefun.mjs \
  grade-local \
  --kit /workspace/makefun-kit/btc-race-24h-20261130-0200-kit \
  --bot . --driver process
```

The research replay can be run with:

```sh
python3 tools/backtest.py
```

The research replay uses the strategy from `main.py`, next-bar open fills and an
approximate 13 bps cost per side. It includes the starter, a single main entry,
the 2% stop and final flattening. It does not model grader rejections, integer
token rounding or size-dependent impact; use `grade-local` for official metrics.
