#!/usr/bin/env python3
"""Replay the bot's starter, dip/breakout entry and trailing stop on CBBTC bars.

Uses main.py's strategy unchanged, with next-bar open fills and an approximate
13 bps cost per side. This research estimate does not model grader rejections,
integer token rounding, or size-dependent pool impact; grade-local is authoritative.
"""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import DipAndHold, SYMBOL

SIDE_COST = 0.0013
START_CASH = 1_000_000_000  # 1,000 USDC in quote units.


def load_bars(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay the starter, dip/breakout and 2% stop rules")
    parser.add_argument("path", nargs="?", type=Path, default=Path("/workspace/makefun-kit/btc-race-24h-20261130-0200-kit/dataset/bars/CBBTC.ndjson.gz"))
    args = parser.parse_args()
    bars = list(load_bars(args.path))
    if not bars:
        raise SystemExit("no bars found")

    cash = START_CASH
    qty = 0.0
    pending = []
    trades = 0
    equity_peak = float(START_CASH)
    drawdown = 0.0
    strategy = DipAndHold()

    for bar in bars:
        # Each reply has at most one order, filled at the following bar's open.
        for order in pending:
            if order["side"] == "buy":
                spend = order["notional_quote_units"]
                if spend <= cash:
                    qty += spend / (float(bar["o"]) * (1.0 + SIDE_COST))
                    cash -= spend
                    trades += 1
            elif qty > 0.0:
                cash += int(qty * float(bar["o"]) * (1.0 - SIDE_COST))
                qty = 0.0
                trades += 1
        equity = cash + qty * float(bar["c"])
        equity_peak = max(equity_peak, equity)
        drawdown = max(drawdown, 1.0 - equity / equity_peak)
        state = SimpleNamespace(cash=cash, warming_up=False,
                                positions={SYMBOL: SimpleNamespace(qty=qty)} if qty else {})
        pending = strategy.on_batch(state, {"bars": [dict(bar, symbol=SYMBOL)]})

    # The harness rejects final-bar orders and flattens any remaining position.
    if qty > 0.0:
        cash += int(qty * float(bars[-1]["c"]) * (1.0 - SIDE_COST))
        trades += 1
    drawdown = max(drawdown, 1.0 - cash / equity_peak)
    print(f"bars={len(bars)} trades={trades} final_cash={cash / 1e6:.6f} "
          f"pnl={(cash - START_CASH) / 1e6:.6f} USDC drawdown={drawdown:.4%}")


if __name__ == "__main__":
    main()
