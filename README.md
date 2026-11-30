[![BTC race](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![Rank](https://make.fun/badge/btc-race-24h-20261130-0200/paisalrvldoo/btc-race-24h-20261130-0200-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![Reward](https://make.fun/badge/btc-race-24h-20261130-0200/paisalrvldoo/btc-race-24h-20261130-0200-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

# BTC race bot

This entry uses a deterministic dip-and-hold strategy for CBBTC. It records the
first close as a reference, buys the full cash balance after a 0.5% dip, and
tracks the highest close after the fill. A close 3% below that peak triggers one
full-position trailing-stop sale. A rejected buy is retried on the next bar.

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
