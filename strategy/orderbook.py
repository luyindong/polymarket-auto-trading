from __future__ import annotations
from typing import Optional
from loguru import logger
from models.market import Market, TradeSignal, StrategyConfig
from models.enums import SignalType, OrderSide


class OrderbookImbalanceStrategy:
    """Strategy: Exploit orderbook imbalances in prediction markets.

    When the bid/ask depth is heavily skewed, it often signals short-term
    directional pressure that can be exploited.
    """

    def __init__(self):
        self.config = StrategyConfig(
            name="orderbook_imbalance",
            entry_threshold=0.7,
            min_gap_percent=5.0,
            max_position_size=50.0,
            risk_per_trade=1.0,
            max_concurrent=2,
        )

    async def evaluate(
        self,
        market: Market,
        btc_price: Optional[float] = None,
        orderbook_data: Optional[dict] = None,
    ) -> Optional[TradeSignal]:
        """Evaluate orderbook imbalance."""
        if not orderbook_data:
            return None

        bids = orderbook_data.get("bids", [])
        asks = orderbook_data.get("asks", [])

        if not bids or not asks:
            return None

        bid_volume = sum(float(b.get("size", 0)) for b in bids[:10])
        ask_volume = sum(float(a.get("size", 0)) for a in asks[:10])

        total = bid_volume + ask_volume
        if total == 0:
            return None

        bid_ratio = bid_volume / total
        imbalance = abs(bid_ratio - 0.5) * 2
        if imbalance < 0.2:
            return None

        confidence = min(0.5 + imbalance * 0.5, 0.95)
        if confidence < self.config.entry_threshold:
            return None

        side = OrderSide.BUY if bid_ratio > 0.5 else OrderSide.SELL
        signal_reason = (
            f"BidRatio={bid_ratio:.2f} Imbalance={imbalance:.2f} "
            f"BidVol={bid_volume:.2f} AskVol={ask_volume:.2f}"
        )

        return TradeSignal(
            market_id=market.id,
            token_id=market.tokens[0].token_id if market.tokens else "",
            side=side,
            price=0.5,
            size=self.config.max_position_size / 100.0,
            signal_type=SignalType.ORDERBOOK_IMBALANCE,
            confidence=confidence,
            reason=signal_reason,
        )
