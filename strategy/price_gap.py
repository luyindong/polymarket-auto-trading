from __future__ import annotations
from typing import Optional
from loguru import logger
from models.market import Market, TradeSignal, StrategyConfig
from models.enums import SignalType, OrderSide


class PriceGapStrategy:
    """Price Gap Strategy v2 - Optimized confidence scaling.

    Detects when market pricing deviates from BTC trend direction.
    The larger the gap, the more confident the signal.

    Confidence formula (improved):
      gap=3%  -> 0.45 (minimum edge)
      gap=10% -> 0.60
      gap=20% -> 0.75
      gap=30% -> 0.90
      gap=40%+ -> 0.95
    """

    def __init__(self):
        self.config = StrategyConfig(
            name="price_gap", entry_threshold=0.40, min_gap_percent=2.5,
            max_position_size=100.0, risk_per_trade=2.0, max_concurrent=3,
        )

    async def evaluate(self, market, btc_price=None, orderbook_data=None, collector=None):
        if not market.tokens or btc_price is None:
            return None

        yes_price = None
        for t in market.tokens:
            if t.outcome.lower() == "yes":
                yes_price = t.price; break
        if yes_price is None and market.tokens:
            yes_price = market.tokens[0].price
        if yes_price is None:
            return None

        # Determine real BTC trend
        real_up = None
        if collector:
            sig = collector.get_momentum_signal()
            if sig:
                real_up = sig[0] > 0
        if real_up is None:
            real_up = btc_price > 63000

        pred_up = yes_price > 0.5
        gap = abs(yes_price - 0.5) / 0.5 * 100
        if gap < self.config.min_gap_percent:
            return None

        if pred_up == real_up:
            return None  # Market agrees with trend - no edge

        # Better confidence formula: more sensitive at small gaps, saturates at large gaps
        # Logistic-inspired: conf = min(0.4 + gap * 0.015, 0.95)
        confidence = min(0.4 + gap * 0.015, 0.95)

        # Boost confidence if volatility is high (trend more meaningful)
        if collector and collector.is_high_volatility():
            confidence = min(confidence * 1.15, 0.95)
            logger.debug(f"High vol boost: {confidence:.2f}")

        if confidence < self.config.entry_threshold:
            return None

        # Position sizing: scale with confidence
        size_mult = min(confidence / 0.5, 1.0)
        size = (self.config.max_position_size / 100.0) * size_mult

        side = OrderSide.SELL if pred_up and not real_up else OrderSide.BUY
        return TradeSignal(
            market_id=market.id,
            token_id=market.tokens[0].token_id if market.tokens else "",
            side=side, price=0.5, size=size,
            signal_type=SignalType.PRICE_GAP,
            confidence=confidence,
            reason=f"Gap={gap:.1f}% Mkt={yes_price:.3f} Trend={'Up' if real_up else 'Down'}",
        )
