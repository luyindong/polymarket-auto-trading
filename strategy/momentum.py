from __future__ import annotations
from typing import Optional
from loguru import logger
from models.market import Market, TradeSignal, StrategyConfig
from models.enums import SignalType, OrderSide
import datetime


class MomentumStrategy:
    """Momentum strategy: trade based on BTC short-term price trend."""

    def __init__(self):
        self.config = StrategyConfig(
            name="momentum", entry_threshold=0.55, min_gap_percent=2.0,
            max_position_size=80.0, risk_per_trade=1.5, max_concurrent=2,
        )
        self._last_time = None
        self._cooldown = 120

    async def evaluate(self, market, btc_price=None, orderbook_data=None, collector=None):
        if not market.tokens or not collector:
            return None
        now = datetime.datetime.utcnow()
        if self._last_time:
            elapsed = (now - self._last_time).total_seconds()
            if elapsed < self._cooldown:
                return None

        momentum = collector.get_momentum_signal()
        if momentum is None:
            return None
        score, reason = momentum
        if abs(score) < 0.05:
            return None

        yes_price = None
        for t in market.tokens:
            o = t.outcome.lower()
            if o in ("yes", "up"):
                yes_price = t.price; break
        if yes_price is None and market.tokens:
            yes_price = market.tokens[0].price
        if yes_price is None:
            return None

        conf = min(abs(score) / 0.2, 0.95)
        if conf < 0.50:
            return None

        side = OrderSide.BUY if score > 0 else OrderSide.SELL
        size = self.config.max_position_size * min(abs(score) / 0.5, 1.0)

        self._last_time = now
        return TradeSignal(
            market_id=market.id,
            token_id=market.tokens[0].token_id if market.tokens else "",
            side=side, price=yes_price, size=size / 100.0,
            signal_type=SignalType.MOMENTUM,
            confidence=conf,
            reason=f"Momentum={score:.3f}% {reason}",
        )
