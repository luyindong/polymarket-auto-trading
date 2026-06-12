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
    """Strategy Engine v2 - Optimized aggregation.

    Features:
    1. Volatility-based threshold adjustment
    2. Smart consensus (boost when price_gap + momentum agree)
    3. Signal quality filtering
    4. Anti-noise: skip contradictory signals
    """

    def __init__(self):
        self.strategies = {
            "momentum": MomentumStrategy(),
            "price_gap": PriceGapStrategy(),
            "orderbook_imbalance": OrderbookImbalanceStrategy(),
        }
        self.enabled_strategies = ["price_gap", "momentum"]

    def _get_adjustment(self, collector=None) -> float:
        """Volatility-based threshold adjustment.
        High vol -> lower threshold (capture more signals)
        Low vol -> higher threshold (filter noise)
        """
        if collector and collector.is_high_volatility():
            return 0.75  # Lower thresholds in high vol
        return 1.0

    async def evaluate(self, market, btc_price=None, orderbook_data=None, collector=None):
        adjustment = self._get_adjustment(collector)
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

        # Select best signal
        best = max(signals, key=lambda s: s.confidence)
        buy_n = sum(1 for s in signals if s.side == OrderSide.BUY)
        sell_n = sum(1 for s in signals if s.side == OrderSide.SELL)
        total = len(signals)

        # Smart consensus:
        # If price_gap and momentum agree -> strong signal (+boost)
        # If they disagree -> use only the highest confidence one (no boost)
        if total >= 2:
            # Check if the two primary strategies agree
            pg = next((s for s in signals if s.signal_type.value == "price_gap"), None)
            mom = next((s for s in signals if s.signal_type.value == "momentum"), None)
            if pg and mom and pg.side == mom.side:
                # Both agree! Major boost
                boost = min(0.15, pg.confidence * 0.15 + mom.confidence * 0.15)
                best.confidence = min(best.confidence + boost, 0.95)
                best.reason += f" AGREE={boost:.2f}"
            elif pg and mom:
                # Disagree - favor price_gap (historically more reliable)
                best = pg  # price_gap over momentum when they conflict
                best.reason += " PREFER_PG"

        if best.confidence < 0.35:
            return None

        logger.info(f"SIG {best.signal_type.value} {best.side.value} "
                    f"@{best.price:.4f} c={best.confidence:.2f} | {best.reason}")
        return best
