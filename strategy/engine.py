from __future__ import annotations
from typing import Optional, List
import datetime
from loguru import logger
from models.market import Market, TradeSignal
from models.enums import SignalType, OrderSide
from strategy.price_gap import PriceGapStrategy
from strategy.orderbook import OrderbookImbalanceStrategy
from strategy.momentum import MomentumStrategy


class StrategyEngine:
    """Combined strategy engine with multi-strategy voting and time-based params."""

    def __init__(self):
        self.strategies = {
            "momentum": MomentumStrategy(),
            "price_gap": PriceGapStrategy(),
            "orderbook_imbalance": OrderbookImbalanceStrategy(),
        }
        self.enabled_strategies = ["momentum", "price_gap"]

    def _get_session_adjustment(self) -> float:
        """Adjust thresholds based on trading session (US hours = more volatile)."""
        now = datetime.datetime.utcnow()
        us_hour = (now.hour - 4) % 24
        if 9 <= us_hour <= 16:
            return 0.7
        elif 19 <= us_hour <= 23:
            return 1.3
        return 1.0

    async def evaluate(self, market, btc_price=None, orderbook_data=None, collector=None):
        adjustment = self._get_session_adjustment()
        signals = []

        for name in self.enabled_strategies:
            strategy = self.strategies.get(name)
            if not strategy:
                continue
            try:
                sig = await strategy.evaluate(market, btc_price, orderbook_data, collector=collector)
                if sig:
                    sig.confidence = min(sig.confidence / adjustment, 0.95)
                    signals.append(sig)
            except Exception as e:
                logger.error(f"Strategy {name} error: {e}")

        if not signals:
            return None

        best = max(signals, key=lambda s: s.confidence)
        buy_n = sum(1 for s in signals if s.side == OrderSide.BUY)
        sell_n = sum(1 for s in signals if s.side == OrderSide.SELL)
        total = len(signals)

        if total >= 2:
            consensus = buy_n > sell_n
            aligned = (best.side == OrderSide.BUY and consensus) or (best.side == OrderSide.SELL and not consensus)
            if aligned:
                boost = min(max(buy_n, sell_n) / total * 0.2, 0.1)
                best.confidence = min(best.confidence + boost, 0.95)
                best.reason += f" C={max(buy_n,sell_n)}/{total}"
            else:
                best.confidence *= 0.8
                best.reason += " Minority"

        logger.info(f"SIG {best.signal_type.value} {best.side.value} "
                    f"@{best.price:.4f} c={best.confidence:.2f} a={adjustment:.2f} | {best.reason}")
        return best
