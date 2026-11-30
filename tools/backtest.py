#!/usr/bin/env python3
"""Replay the dip-and-hold rules on the bundled CBBTC bars.

This compact research replay uses the bar open one minute after a signal and
approximates the full round-trip fees, slippage, and impact with 13 bps per side.
"""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

DIP = 0.005
STOP = 0.03
ROUND_TRIP_COST = 0.0026
SIDE_COST = ROUND_TRIP_COST / 2
START_CASH = 1000.0


def load_bars(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay CBBTC bars with the entry rules")
    parser.add_argument("path", nargs="?", type=Path, default=Path("/workspace/makefun-kit/btc-race-24h-20261130-0200-kit/dataset/bars/CBBTC.ndjson.gz"))
    args = parser.parse_args()
    path = args.path
    bars = list(load_bars(path))
    if not bars:
        raise SystemExit("no bars found")

    cash = START_CASH
    qty = 0.0
    ref = None
    peak = None
    pending = None
    trades = 0

    for i, bar in enumerate(bars):
        # A signal on bar i fills at the next bar's open.
        if pending == "buy" and qty == 0.0 and i < len(bars):
            fill = float(bar["o"]) * (1.0 + SIDE_COST)
            qty = cash / fill
            cash = 0.0
            trades += 1
        elif pending == "sell" and qty > 0.0:
            fill = float(bar["o"]) * (1.0 - SIDE_COST)
            cash = qty * fill
            qty = 0.0
            trades += 1
            peak = None
        pending = None

        close = float(bar["c"])
        if ref is None:
            ref = close
        if qty > 0.0:
            peak = close if peak is None else max(peak, close)
            if close < peak * (1.0 - STOP):
                pending = "sell"
        elif close <= ref * (1.0 - DIP):
            pending = "buy"

    if qty > 0.0:
        cash = qty * float(bars[-1]["c"]) * (1.0 - SIDE_COST)
        trades += 1
    print(f"bars={len(bars)} trades={trades} final_cash={cash:.6f} pnl={cash - START_CASH:.6f} USDC")


if __name__ == "__main__":
    main()
