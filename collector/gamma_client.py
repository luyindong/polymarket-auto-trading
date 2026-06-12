from __future__ import annotations
import json
from typing import List, Optional
import httpx
from loguru import logger
from config.config import settings
from models.market import Market, CToken, Event


class GammaClient:
    """Polymarket Gamma API client for market data queries."""

    def __init__(self):
        self.base_url = settings.gamma_api_url
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(
                base_url=self.base_url,
                timeout=30,
            )
        return self._client

    def get_markets(
        self,
        tag: Optional[str] = None,
        slug: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        closed: bool = False,
    ) -> List[Market]:
        """Fetch markets from Gamma API."""
        params = {"limit": limit, "offset": offset}
        if tag:
            params["tag"] = tag
        if slug:
            params["slug"] = slug
        if closed:
            params["closed"] = "true"

        try:
            resp = self.client.get("/markets", params=params)
            resp.raise_for_status()
            data = resp.json()

            markets = []
            for item in data if isinstance(data, list) else data.get("data", []):
                market = self._parse_market(item)
                if market:
                    markets.append(market)
            return markets
        except Exception as e:
            logger.error(f"Gamma API get_markets error: {e}")
            return []

    def get_market(self, market_id: str) -> Optional[Market]:
        """Fetch single market by ID. Falls back to slug search."""
        try:
            resp = self.client.get(f"/markets/{market_id}")
            resp.raise_for_status()
            return self._parse_market(resp.json())
        except Exception as e:
            logger.debug(f"Gamma API get_market({market_id}) direct failed: {e}")
        try:
            # Fallback: search all markets and find by ID
            resp = self.client.get(f"/markets?limit=50&offset=0")
            resp.raise_for_status()
            for item in resp.json() if isinstance(resp.json(), list) else resp.json().get("data", []):
                if str(item.get("id", "")) == str(market_id):
                    return self._parse_market(item)
            return None
        except Exception as e2:
            logger.error(f"Gamma API get_market({market_id}) fallback error: {e2}")
            return None

    def get_market_by_slug(self, slug: str) -> Optional[Market]:
        results = self.get_markets(slug=slug, limit=1)
        return results[0] if results else None

    def get_events(self, limit: int = 20, tag: Optional[str] = None) -> List[Event]:
        params = {"limit": limit}
        if tag:
            params["tag"] = tag
        try:
            resp = self.client.get("/events", params=params)
            resp.raise_for_status()
            data = resp.json()
            events = []
            for item in data if isinstance(data, list) else data.get("data", []):
                evt = self._parse_event(item)
                if evt:
                    events.append(evt)
            return events
        except Exception as e:
            logger.error(f"Gamma API get_events error: {e}")
            return []

    def get_crypto_markets(self, asset: str = "BTC", period: str = "5m") -> List[Market]:
        slug = f"{asset.lower()}-{period.lower()}"
        results = self.get_markets(slug=slug, limit=50)
        if not results:
            results = self.get_markets(tag=slug.lower(), limit=50)
        return results



    def _parse_market(self, data: dict) -> Optional[Market]:
        try:
            tokens = []
            # Standard tokens field
            for t in data.get("tokens", []):
                tokens.append(CToken(
                    token_id=str(t.get("token_id", "")),
                    outcome=t.get("outcome", ""),
                    price=float(t.get("price", 0)),
                    winner=t.get("winner", False),
                ))

            # BTC 5m markets: clobTokenIds + outcomes + outcomePrices
            if not tokens:
                clob_ids = data.get("clobTokenIds", [])
                if isinstance(clob_ids, str):
                    clob_ids = json.loads(clob_ids) if clob_ids else []
                outcomes_raw = data.get("outcomes", ["Yes", "No"])
                if isinstance(outcomes_raw, str):
                    outcomes = json.loads(outcomes_raw) if outcomes_raw else ["Up", "Down"]
                else:
                    outcomes = outcomes_raw
                prices_raw = data.get("outcomePrices", [])
                if isinstance(prices_raw, str):
                    prices_raw = json.loads(prices_raw) if prices_raw else ["0.5", "0.5"]
                for i, outcome in enumerate(outcomes):
                    token_id = clob_ids[i] if i < len(clob_ids) else ""
                    price = float(prices_raw[i]) if i < len(prices_raw) else 0.5
                    tokens.append(CToken(
                        token_id=str(token_id),
                        outcome=outcome,
                        price=price,
                    ))

            cond_id = data.get("condition_id", "") or data.get("conditionId", "")
            vol = data.get("volume24h") or data.get("volume24hr") or data.get("volume", 0)
            liq = data.get("liquidity", 0) or data.get("liquidityNum", 0)

            return Market(
                id=str(data.get("id", "")),
                condition_id=str(cond_id),
                question=data.get("question", ""),
                description=data.get("description", ""),
                slug=data.get("slug", ""),
                tokens=tokens,
                volume_24h=float(vol),
                liquidity=float(liq),
                neg_risk=data.get("neg_risk", False),
            )
        except Exception as e:
            logger.debug(f"_parse_market error: {e}")
            return None


    def _parse_event(self, data: dict) -> Optional[Event]:
        try:
            markets = []
            for m in data.get("markets", []):
                market = self._parse_market(m)
                if market:
                    markets.append(market)
            return Event(
                id=str(data.get("id", "")),
                slug=data.get("slug", ""),
                title=data.get("title", ""),
                description=data.get("description", ""),
                markets=markets,
            )
        except Exception as e:
            logger.debug(f"parse event error: {e}")
            return None

    def close(self):
        if self._client:
            self._client.close()
            self._client = None
