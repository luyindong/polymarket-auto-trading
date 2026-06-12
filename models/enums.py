from __future__ import annotations
from enum import Enum, auto


class MarketStatus(str, Enum):
    ACTIVE = "active"
    CLOSED = "closed"
    PENDING = "pending"
    RESOLVED = "resolved"
    EXPIRED = "expired"


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    GTC = "GTC"
    GTD = "GTD"
    FOK = "FOK"
    FAK = "FAK"


class OrderStatus(str, Enum):
    OPEN = "OPEN"
    FILLED = "FILLED"
    CANCELED = "CANCELED"
    PARTIAL = "PARTIAL"
    EXPIRED = "EXPIRED"


class TimePeriod(str, Enum):
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    H4 = "4h"
    D1 = "24h"


class TradingMode(str, Enum):
    SIMULATION = "simulation"
    LIVE = "live"


class SignalType(str, Enum):
    PRICE_GAP = "price_gap"
    ORDERBOOK_IMBALANCE = "orderbook_imbalance"
    MOMENTUM = "momentum"
    ARBITRAGE = "arbitrage"
    AI_PREDICT = "ai_predict"
