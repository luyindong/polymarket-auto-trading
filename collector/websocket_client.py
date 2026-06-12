from __future__ import annotations
import json
import asyncio
from typing import Optional, Callable, Awaitable
from datetime import datetime
import websockets
from loguru import logger
from config.config import settings


class MarketWebSocket:
    """WebSocket client for real-time Polymarket orderbook data."""

    def __init__(self):
        self.url = settings.ws_market_url
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self._running = False
        self._on_orderbook: Optional[Callable] = None
        self._on_trade: Optional[Callable] = None
        self._subscriptions: set = set()

    def on_orderbook(self, callback: Callable[[dict], Awaitable[None]]):
        self._on_orderbook = callback

    def on_trade(self, callback: Callable[[dict], Awaitable[None]]):
        self._on_trade = callback

    async def subscribe(self, asset: str = "BTC", channels: list = None):
        """Subscribe to a market channel."""
        if channels is None:
            channels = ["orderbook", "trades"]
        channel_name = f"market:{asset.lower()}"
        msg = {
            "type": "subscribe",
            "channel": channel_name,
            "markets": channels,
        }
        if self.ws:
            await self.ws.send(json.dumps(msg))
            self._subscriptions.add(channel_name)
            logger.info(f"Subscribed to {channel_name}")

    async def unsubscribe(self, asset: str = "BTC"):
        channel_name = f"market:{asset.lower()}"
        if self.ws:
            await self.ws.send(json.dumps({
                "type": "unsubscribe",
                "channel": channel_name,
            }))
            self._subscriptions.discard(channel_name)

    async def connect(self):
        """Connect to WebSocket and listen for messages."""
        self._running = True
        while self._running:
            try:
                async with websockets.connect(
                    self.url,
                    ping_interval=30,
                    ping_timeout=10,
                ) as ws:
                    self.ws = ws
                    logger.info(f"WebSocket connected: {self.url}")

                    # Re-subscribe on reconnect
                    for sub in list(self._subscriptions):
                        channel, markets = sub.split(":", 1) if ":" in sub else (sub, "")
                        await self.subscribe(channel)

                    async for raw in ws:
                        try:
                            data = json.loads(raw)
                            await self._handle_message(data)
                        except json.JSONDecodeError:
                            continue
                        except Exception as e:
                            logger.error(f"WS message error: {e}")

            except websockets.ConnectionClosed:
                logger.warning("WebSocket disconnected, reconnecting in 5s...")
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                if self._running:
                    await asyncio.sleep(5)

    async def _handle_message(self, data: dict):
        msg_type = data.get("type", "")
        if msg_type == "orderbook" and self._on_orderbook:
            await self._on_orderbook(data)
        elif msg_type in ("trade", "trades") and self._on_trade:
            await self._on_trade(data)

    async def close(self):
        self._running = False
        if self.ws:
            await self.ws.close()
            self.ws = None
