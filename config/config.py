from __future__ import annotations
from typing import Optional
from pathlib import Path
from pydantic_settings import BaseSettings
from models.enums import TradingMode
import os


class Settings(BaseSettings):
    # Network
    http_proxy: str = "http://127.0.0.1:7897"
    https_proxy: str = "http://127.0.0.1:7897"

    # Polymarket
    poly_private_key: str = ""
    poly_funder_address: str = ""
    polymarket_api_key: str = ""
    polymarket_secret: str = ""

    # Polygon RPC
    polygon_rpc_url: str = "https://polygon-rpc.com"
    polygon_chain_id: int = 137

    # Strategy
    strategy: str = "price_gap"
    entry_threshold: float = 0.75
    min_gap_percent: float = 10.0
    max_position_size_usdc: float = 100.0
    risk_per_trade_percent: float = 2.0
    max_concurrent_trades: int = 3

    # Web UI
    webui_port: int = 8080
    webui_host: str = "0.0.0.0"

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/trading.log"

    # Mode
    trading_mode: TradingMode = TradingMode.SIMULATION

    # API endpoints
    clob_api_url: str = "https://clob.polymarket.com"
    gamma_api_url: str = "https://gamma-api.polymarket.com"
    data_api_url: str = "https://data-api.polymarket.com"
    ws_market_url: str = "wss://ws-subscriptions-clob.polymarket.com/ws/market"
    relayer_url: str = "https://relayer-v2.polymarket.com"
    bridge_url: str = "https://bridge.polymarket.com"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

os.environ["HTTP_PROXY"] = settings.http_proxy
os.environ["HTTPS_PROXY"] = settings.https_proxy
