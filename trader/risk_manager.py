from __future__ import annotations
from typing import Optional, Dict
from loguru import logger
from models.market import TradeSignal, Balance
from config.config import settings


class RiskManager:
    """Risk management and position sizing."""

    def __init__(self):
        self.balance: Optional[Balance] = None
        self.daily_trades: int = 0
        self.daily_pnl: float = 0.0
        self.active_positions: Dict[str, float] = {}
        self.max_daily_trades = 20
        self.max_daily_loss = -50.0  # USDC
        self.max_concurrent = settings.max_concurrent_trades

    def can_trade(self, signal: TradeSignal) -> bool:
        """Check if a trade is allowed under risk rules."""
        checks = [
            (self._check_balance, "balance check"),
            (self._check_concurrent, "concurrent positions"),
            (self._check_daily_loss, "daily loss limit"),
            (self._check_daily_trades, "daily trade count"),
            (self._check_confidence, "confidence threshold"),
        ]
        for check_fn, label in checks:
            passed, reason = check_fn(signal)
            if not passed:
                logger.warning(f"Risk check failed: {label} - {reason}")
                return False
        return True

    def _check_balance(self, signal: TradeSignal):
        if not self.balance:
            return True, ""
        cost = signal.price * signal.size
        if cost > self.balance.available:
            return False, f"Insufficient balance: need {cost:.2f}, have {self.balance.available:.2f}"
        return True, ""

    def _check_concurrent(self, signal: TradeSignal):
        if len(self.active_positions) >= self.max_concurrent:
            return False, f"Max concurrent positions ({self.max_concurrent}) reached"
        return True, ""

    def _check_daily_loss(self, signal: TradeSignal):
        if self.daily_pnl <= self.max_daily_loss:
            return False, f"Daily loss limit reached: {self.daily_pnl:.2f}"
        return True, ""

    def _check_daily_trades(self, signal: TradeSignal):
        if self.daily_trades >= self.max_daily_trades:
            return False, f"Daily trade limit ({self.max_daily_trades}) reached"
        return True, ""

    def _check_confidence(self, signal: TradeSignal):
        threshold = settings.entry_threshold
        if signal.confidence < threshold:
            return False, f"Confidence {signal.confidence:.2f} < threshold {threshold}"
        return True, ""

    def record_trade(self, signal: TradeSignal):
        """Record a trade for risk tracking."""
        self.daily_trades += 1
        self.active_positions[signal.market_id] = signal.size

    def record_pnl(self, market_id: str, pnl: float):
        """Record PnL for a closed position."""
        self.daily_pnl += pnl
        self.active_positions.pop(market_id, None)

    def reset_daily(self):
        """Reset daily counters."""
        self.daily_trades = 0
        self.daily_pnl = 0.0
