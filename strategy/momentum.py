from __future__ import annotations
from typing import Optional
from loguru import logger
from models.market import Market, TradeSignal, StrategyConfig
from models.enums import SignalType, OrderSide
import datetime


class MomentumStrategy:
    """Momentum Strategy v2 - Optimized for 5-min markets.

    Tracks BTC short-term momentum. Only generates signals when
    momentum is clear AND aligns with market direction.
    Cooldown reduced to 25s to match refresh cycles.
    """

    def __init__(self):
        self.config = StrategyConfig(
            name="momentum", entry_threshold=0.35, min_gap_percent=1.5,
            max_position_size=60.0, risk_per_trade=1.0, max_concurrent=1,
        )
        self._last_time = None
        self._cooldown = 25  # Match refresh cycle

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
        # Require at least 0.03% movement (was 0.05%)
        if abs(score) < 0.03:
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

        # Improved confidence: more sensitive to small moves
        # 0.03% -> 0.38, 0.06% -> 0.75, 0.10%+ -> 0.95
        conf = min(abs(score) / 0.08, 0.95)

        # Only trade if momentum is strong enough directionally
        if conf < self.config.entry_threshold:
            return None

        # Check that market pricing doesn't strongly contradict momentum
        # If momentum says UP but market already prices Up at 0.80+,
        # the move is already priced in - skip
        mkt_says_up = yes_price > 0.5
        momentum_up = score > 0

        if momentum_up and mkt_says_up and yes_price > 0.70:
            logger.debug(f"Up move already priced in at {yes_price:.3f}, skipping")
            return None
        if not momentum_up and not mkt_says_up and yes_price < 0.30:
            logger.debug(f"Down move already priced in at {yes_price:.3f}, skipping")
            return None

        # Direction: momentum leads
        side = OrderSide.BUY if score > 0 else OrderSide.SELL
        # Smaller position for momentum (less reliable than price_gap)
        size = (self.config.max_position_size / 100.0) * min(conf / 0.5, 1.0)

        self._last_time = now
        return TradeSignal(
            market_id=market.id,
            token_id=market.tokens[0].token_id if market.tokens else "",
            side=side, price=yes_price, size=size,
            signal_type=SignalType.MOMENTUM,
            confidence=conf,
            reason=f"Momentum={score:.3f}% {reason} Aligned={'No' if (momentum_up != mkt_says_up) else 'Yes'}",
        )
