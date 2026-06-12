from __future__ import annotations
import asyncio, json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional
import httpx
from loguru import logger
from config.config import settings
from models.market import Market, PriceTick


class PriceCollector:
    def __init__(self):
        self._http: Optional[httpx.AsyncClient] = None
        self.data_dir = Path("data")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.price_history: List[PriceTick] = []
        self._mid_prices: List[float] = []

    @property
    def http(self) -> httpx.AsyncClient:
        if self._http is None:
            self._http = httpx.AsyncClient(timeout=10)
        return self._http

    async def get_btc_price(self) -> Optional[float]:
        sources = [
            ("https://fapi.binance.com/fapi/v1/ticker/price?symbol=BTCUSDT", lambda d: float(d["price"])),
            ("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT", lambda d: float(d["price"])),
            ("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd", lambda d: d["bitcoin"]["usd"]),
        ]
        for url, parser in sources:
            try:
                resp = await self.http.get(url, timeout=5)
                resp.raise_for_status()
                price = parser(resp.json())
                tick = PriceTick(asset="BTC", price=price, timestamp=datetime.utcnow(), source="binance")
                self.price_history.append(tick)
                self._mid_prices.append(price)
                if len(self.price_history) > 1000:
                    self.price_history = self.price_history[-1000:]
                if len(self._mid_prices) > 500:
                    self._mid_prices = self._mid_prices[-500:]
                return price
            except Exception as e:
                logger.debug(f"BTC price source failed ({url}): {e}")
                continue
        return None

    def get_recent_trend(self, minutes: int = 2) -> Optional[float]:
        """Get BTC price change % over last N minutes."""
        if len(self.price_history) < 2:
            return None
        now = datetime.utcnow()
        cutoff = now - timedelta(minutes=minutes)
        recent = [t.price for t in self.price_history if t.timestamp >= cutoff]
        if len(recent) < 2:
            return None
        return (recent[-1] - recent[0]) / recent[0] * 100

    def get_volatility(self, minutes: int = 5) -> Optional[float]:
        """Calculate BTC price volatility (std dev of minutely % change)."""
        if len(self.price_history) < 5:
            return None
        now = datetime.utcnow()
        cutoff = now - timedelta(minutes=minutes)
        recent = [t.price for t in self.price_history if t.timestamp >= cutoff]
        if len(recent) < 3:
            return None
        changes = []
        for i in range(1, len(recent)):
            pct = (recent[i] - recent[i-1]) / recent[i-1] * 100
            changes.append(pct)
        if not changes:
            return None
        mean = sum(changes) / len(changes)
        var = sum((c-mean)**2 for c in changes) / len(changes)
        return var ** 0.5

    def is_high_volatility(self) -> bool:
        vol = self.get_volatility(minutes=5)
        if vol is None:
            return False
        return vol > 0.15

    def get_momentum_signal(self):
        trend_2m = self.get_recent_trend(minutes=2)
        if trend_2m is None:
            return None
        return (trend_2m, f"2m={trend_2m:.2f}%")

    async def get_market_price(self, market: Market) -> Optional[float]:
        if not market.tokens:
            return None
        for t in market.tokens:
            if t.outcome.lower() == "yes":
                return t.price
        return market.tokens[0].price

    async def start_collecting(self, interval: int = 10):
        logger.info(f"BTC price collector started (interval={interval}s)")
        while True:
            price = await self.get_btc_price()
            if price:
                logger.info(f"BTC price: ${price:,.2f}")
            await asyncio.sleep(interval)

    async def close(self):
        if self._http:
            await self._http.aclose()
            self._http = None
