from __future__ import annotations
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from models.enums import (
    MarketStatus, OrderSide, OrderType,
    OrderStatus, TimePeriod, SignalType,
)


class CToken(BaseModel):
    token_id: str = ""
    outcome: str = ""
    price: float = 0.0
    winner: bool = False


class Event(BaseModel):
    id: str = ""
    slug: str = ""
    title: str = ""
    description: str = ""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    markets: List[Market] = []


class Market(BaseModel):
    id: str = ""
    condition_id: str = ""
    question: str = ""
    description: str = ""
    slug: str = ""
    status: MarketStatus = MarketStatus.PENDING
    events: List[Event] = []
    tokens: List[CToken] = []
    volume_24h: float = 0.0
    liquidity: float = 0.0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    neg_risk: bool = False
    time_period: TimePeriod = TimePeriod.M5
    asset: str = "BTC"
    tick_size: float = 0.001


class OrderbookLevel(BaseModel):
    price: float = 0.0
    size: float = 0.0


class Orderbook(BaseModel):
    market_id: str = ""
    bids: List[OrderbookLevel] = []
    asks: List[OrderbookLevel] = []
    mid_point: float = 0.0
    spread: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Trade(BaseModel):
    id: str = ""
    market_id: str = ""
    side: OrderSide = OrderSide.BUY
    price: float = 0.0
    size: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    maker: bool = True


class Order(BaseModel):
    id: str = ""
    market_id: str = ""
    token_id: str = ""
    side: OrderSide = OrderSide.BUY
    price: float = 0.0
    size: float = 0.0
    filled_size: float = 0.0
    status: OrderStatus = OrderStatus.OPEN
    order_type: OrderType = OrderType.GTC
    neg_risk: bool = False
    signature: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None


class Position(BaseModel):
    market_id: str = ""
    token_id: str = ""
    side: OrderSide = OrderSide.BUY
    size: float = 0.0
    avg_price: float = 0.0
    unrealized_pnl: float = 0.0


class Balance(BaseModel):
    asset: str = "USDC.e"
    total: float = 0.0
    available: float = 0.0
    locked: float = 0.0


class PriceTick(BaseModel):
    asset: str = "BTC"
    price: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source: str = "chainlink"


class TradeSignal(BaseModel):
    market_id: str = ""
    token_id: str = ""
    side: OrderSide = OrderSide.BUY
    price: float = 0.0
    size: float = 0.0
    signal_type: SignalType = SignalType.PRICE_GAP
    confidence: float = 0.0
    reason: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class StrategyConfig(BaseModel):
    name: str = "default"
    entry_threshold: float = 0.75
    min_gap_percent: float = 10.0
    max_position_size: float = 100.0
    risk_per_trade: float = 2.0
    max_concurrent: int = 3
    enabled: bool = True
