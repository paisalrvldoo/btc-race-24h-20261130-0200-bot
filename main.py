"""One dip entry, then hold until a trailing stop; identical rules in every window."""

from fractions import Fraction
import os
import sys

DIP = Fraction("0.005")
STOP = Fraction("0.03")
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

    def on_batch(self, state, batch):
        # Orders fill on the next bar; account state already includes those fills here.
        holding = state.positions.get(SYMBOL)
        if holding and holding.qty > 0:
            self.entered = True
        bar = next((b for b in batch["bars"] if b["symbol"] == SYMBOL), None)
        # Missing minutes are valid protocol input; keep state unchanged and wait.
        if bar is None:
            return []
        close = int(bar["c"])
        if self.ref is None:
            self.ref = close
        if holding and holding.qty > 0:
            self.peak = close if self.peak is None else max(self.peak, close)
            if close < self.peak * (1 - STOP):
                self.stopping = True
            if self.stopping and not state.warming_up and holding.qty > 0:
                return [{"side": "sell", "symbol": SYMBOL, "qty": holding.qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        elif not self.entered:
            if close <= self.ref * (1 - DIP):
                self.entry_triggered = True
            if self.entry_triggered and not state.warming_up and state.cash > 0:
                # A rejected buy leaves us flat, so this intentionally retries on the next bar.
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": state.cash,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


if __name__ == "__main__":
    makefun_bars.run(DipAndHold().on_batch)
