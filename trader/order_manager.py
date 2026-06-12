from __future__ import annotations
from typing import List, Optional, Dict
from datetime import datetime
from loguru import logger
from models.market import Order, Position, Balance, TradeSignal
from models.enums import OrderStatus
from trader.clob_client import ClobClient


class OrderManager:
    """Manages order lifecycle: placement, tracking, cancellation."""

    def __init__(self, clob: ClobClient):
        self.clob = clob
        self.active_orders: Dict[str, Order] = {}
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[TradeSignal] = []

    async def execute_signal(self, signal: TradeSignal) -> Optional[Order]:
        """Execute a trade signal."""
        order = self.clob.place_order(
            token_id=signal.token_id,
            side=signal.side,
            price=signal.price,
            size=signal.size,
        )
        if order:
            self.active_orders[order.id] = order
            self.trade_history.append(signal)
            logger.info(f"Executed: {signal.side.value} {signal.size} @ {signal.price}")
        return order

    async def cancel_order(self, order_id: str) -> bool:
        """Cancel and remove an active order."""
        success = self.clob.cancel_order(order_id)
        if success and order_id in self.active_orders:
            del self.active_orders[order_id]
        return success

    async def cancel_all(self) -> int:
        """Cancel all active orders."""
        count = 0
        for order_id in list(self.active_orders.keys()):
            if await self.cancel_order(order_id):
                count += 1
        logger.info(f"Cancelled {count} active orders")
        return count

    async def sync_orders(self):
        """Sync with CLOB to get latest order statuses."""
        orders = self.clob.get_orders()
        for order in orders:
            self.active_orders[order.id] = order
            if order.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.EXPIRED):
                del self.active_orders[order.id]

    def get_summary(self) -> dict:
        """Get trading session summary."""
        return {
            "active_orders": len(self.active_orders),
            "positions": len(self.positions),
            "total_trades": len(self.trade_history),
            "last_trade": self.trade_history[-1] if self.trade_history else None,
        }
