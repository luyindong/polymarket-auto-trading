from __future__ import annotations
from typing import Optional, List, Dict, Any
import time
import hashlib
import hmac
from datetime import datetime
import httpx
from loguru import logger
from config.config import settings
from models.market import Order, Orderbook, OrderbookLevel
from models.enums import OrderSide, OrderType, OrderStatus


class ClobClient:
    def __init__(self):
        self.base_url = settings.clob_api_url
        self.chain_id = settings.polygon_chain_id
        self.private_key = settings.poly_private_key
        self.api_key = settings.polymarket_api_key
        self.api_secret = settings.polymarket_secret
        self._http: Optional[httpx.Client] = None
        self._auth_headers: Dict[str, str] = {}

    @property
    def http(self) -> httpx.Client:
        if self._http is None:
            self._http = httpx.Client(base_url=self.base_url, timeout=30)
        return self._http

    def authenticate(self):
        if self.api_key and self.api_secret:
            timestamp = str(int(time.time() * 1000))
            message = f"{timestamp}GET/authorize"
            signature = hmac.new(self.api_secret.encode(), message.encode(), hashlib.sha256).hexdigest()
            self._auth_headers = {
                "POLY_API_KEY": self.api_key,
                "POLY_SIGNATURE": signature,
                "POLY_TIMESTAMP": timestamp,
            }
            logger.info("CLOB auth headers generated")
        else:
            logger.warning("No API credentials - read-only mode")

    def get_orderbook(self, token_id: str) -> Optional[Orderbook]:
        try:
            resp = self.http.get(f"/orderbook/{token_id}")
            resp.raise_for_status()
            data = resp.json()
            bids = [OrderbookLevel(price=float(b.get("price", 0)), size=float(b.get("size", 0))) for b in data.get("bids", [])]
            asks = [OrderbookLevel(price=float(a.get("price", 0)), size=float(a.get("size", 0))) for a in data.get("asks", [])]
            mid = spread = 0.0
            if bids and asks:
                best_bid, best_ask = bids[0].price, asks[0].price
                mid = (best_bid + best_ask) / 2
                spread = best_ask - best_bid
            return Orderbook(market_id=token_id, bids=bids, asks=asks, mid_point=mid, spread=spread)
        except Exception as e:
            logger.error(f"get_orderbook error: {e}")
            return None

    def get_midpoint(self, token_id: str) -> Optional[float]:
        ob = self.get_orderbook(token_id)
        return ob.mid_point if ob else None

    def place_order(self, token_id: str, side: OrderSide, price: float, size: float, order_type: OrderType = OrderType.GTC, neg_risk: bool = False) -> Optional[Order]:
        if settings.trading_mode.value == "simulation":
            return self._simulate_order(token_id, side, price, size, order_type)
        from uuid import uuid4
        headers = {**self._auth_headers}
        payload = {"token_id": token_id, "side": side.value, "price": str(price), "size": str(size), "order_type": order_type.value, "neg_risk": neg_risk}
        try:
            resp = self.http.post("/order", json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            order = Order(id=str(data.get("id", "")), market_id=token_id, token_id=token_id, side=side, price=price, size=size, status=OrderStatus.OPEN, order_type=order_type, neg_risk=neg_risk)
            logger.info(f"Order placed: {order.id} {side.value} {size} @ {price}")
            return order
        except Exception as e:
            logger.error(f"place_order error: {e}")
            return None

    def cancel_order(self, order_id: str) -> bool:
        if settings.trading_mode.value == "simulation":
            logger.info(f"[SIM] Cancel order {order_id}")
            return True
        headers = {**self._auth_headers}
        try:
            resp = self.http.delete(f"/orders/{order_id}", headers=headers)
            resp.raise_for_status()
            logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"cancel_order error: {e}")
            return False

    def get_orders(self, status: OrderStatus = OrderStatus.OPEN) -> List[Order]:
        if settings.trading_mode.value == "simulation":
            return []
        headers = {**self._auth_headers}
        try:
            resp = self.http.get("/orders", params={"status": status.value}, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            items = data if isinstance(data, list) else data.get("data", [])
            return [Order(
                id=str(i.get("id", "")),
                market_id=str(i.get("condition_id", "")),
                token_id=str(i.get("token_id", "")),
                side=OrderSide(i.get("side", "BUY")),
                price=float(i.get("price", 0)),
                size=float(i.get("size", 0)),
                filled_size=float(i.get("filled_size", 0)),
                status=OrderStatus(i.get("status", "OPEN")),
                created_at=datetime.fromisoformat(i.get("created_at", datetime.utcnow().isoformat())),
            ) for i in items]
        except Exception as e:
            logger.error(f"get_orders error: {e}")
            return []

    def _simulate_order(self, token_id: str, side: OrderSide, price: float, size: float, order_type: OrderType) -> Order:
        from uuid import uuid4
        logger.info(f"[SIM] {side.value} {size} x {token_id[:8]} @ {price} ({order_type.value})")
        return Order(id=f"sim_{uuid4().hex[:12]}", market_id=token_id, token_id=token_id, side=side, price=price, size=size, filled_size=size, status=OrderStatus.FILLED, order_type=order_type)

    def close(self):
        if self._http:
            self._http.close()
            self._http = None
