"""A starter, one dip or breakout entry, then a trailing stop in every window."""

from fractions import Fraction
import os
import sys

DIP = Fraction("0.005")
BREAKOUT = Fraction("0.01")
STOP = Fraction("0.02")
STARTER = 2_000_000
MAX_SLIPPAGE_BPS = 150
SYMBOL = "CBBTC"

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars


class DipAndHold:
    def __init__(self):
        self.ref = None
        self.peak = None
        self.entered = False
        self.entry_triggered = False
        self.stopping = False
        self.made_trade = False
        self.main_qty_before = None

    def on_batch(self, state, batch):
        # Orders fill on the next bar; account state already includes those fills here.
        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding else 0
        if qty > 0:
            self.made_trade = True
        if self.main_qty_before is not None:
            # Only an increase after a main order counts as its fill, not the starter.
            if qty > self.main_qty_before:
                self.entered = True
            self.main_qty_before = None
        bar = next((b for b in batch["bars"] if b["symbol"] == SYMBOL), None)
        # Missing minutes are valid protocol input; keep state unchanged and wait.
        if bar is None:
            return []
        close = int(bar["c"])
        if self.ref is None:
            self.ref = close
        if self.entered and qty > 0:
            self.peak = close if self.peak is None else max(self.peak, close)
            if close < self.peak * (1 - STOP):
                self.stopping = True
            if self.stopping and not state.warming_up:
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": 300}]
        elif not self.entered:
            if close <= self.ref * (1 - DIP) or close >= self.ref * (1 + BREAKOUT):
                self.entry_triggered = True
            if not state.warming_up and qty == 0 and not self.made_trade:
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": STARTER,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            if self.entry_triggered and not state.warming_up and state.cash > 0:
                # A rejection leaves quantity unchanged; retry even if the trigger recedes.
                self.main_qty_before = qty
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": state.cash,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


if __name__ == "__main__":
    makefun_bars.run(DipAndHold().on_batch)
