from __future__ import annotations
from typing import Optional
from loguru import logger
from models.market import Market, TradeSignal, StrategyConfig
from models.enums import SignalType, OrderSide


class PriceGapStrategy:
    """Enhanced price gap strategy using collector for trend detection."""

    def __init__(self):
        self.config = StrategyConfig(
            name="price_gap", entry_threshold=0.55, min_gap_percent=3.0,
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
            return None

        confidence = min(gap / 30.0, 0.95)
        if confidence < self.config.entry_threshold:
            return None

        side = OrderSide.SELL if pred_up and not real_up else OrderSide.BUY
        return TradeSignal(
            market_id=market.id,
            token_id=market.tokens[0].token_id if market.tokens else "",
            side=side, price=0.5,
            size=self.config.max_position_size / 100.0,
            signal_type=SignalType.PRICE_GAP,
            confidence=confidence,
            reason=f"Gap={gap:.1f}% Mkt={yes_price:.3f} Trend={'Up' if real_up else 'Down'}",
        )
