from __future__ import annotations
import asyncio, sys, typer
from loguru import logger
from rich.console import Console
from rich.table import Table
from config.config import settings
from collector.gamma_client import GammaClient
from collector.price_collector import PriceCollector
from strategy.engine import StrategyEngine
from trader.clob_client import ClobClient
from trader.order_manager import OrderManager
from trader.risk_manager import RiskManager
from models.enums import TradingMode

app = typer.Typer()
console = Console()

state = {
    "markets": [], "signals": [], "btc_price": None,
    "system_status": "running", "trades_today": 0, "pnl_today": 0.0,
    "balance": {"available": 0.0, "total": 0.0, "locked": 0.0},
}

def setup_logging():
    logger.remove()
    logger.add(sys.stderr, level=settings.log_level,
        format="<g>{time:HH:mm:ss}</g> | <lvl>{level:<8}</lvl> | {message}", colorize=True)
    logger.add(settings.log_file, rotation="100 MB", retention="7 days", level="DEBUG")

async def find_btc_markets(gamma_client):
    logger.info("Searching for crypto prediction markets...")
    all_markets, seen_ids = [], set()
    for method, terms in [
        ("slug", ["btc-5m","btc-15m","bitcoin-5m","sol-5m"]),
        ("tag", ["btc","crypto","price"]),
    ]:
        for term in terms:
            results = gamma_client.get_markets(slug=term, limit=30) if method == "slug" else gamma_client.get_markets(tag=term, limit=30)
            for m in results:
                if m.id not in seen_ids:
                    text = (m.slug + " " + m.question).lower()
                    if any(k in text for k in ["btc","bitcoin","price","crypto","5m"]):
                        seen_ids.add(m.id)
                        all_markets.append(m)
    return all_markets

async def trading_loop():
    from webui import state as wst
    gamma = GammaClient()
    collector = PriceCollector()
    engine = StrategyEngine()
    clob = ClobClient()
    orders = OrderManager(clob)
    risk = RiskManager()

    if settings.trading_mode == TradingMode.LIVE:
        clob.authenticate()

    logger.info("=" * 50)
    logger.info("Polymarket Auto Trading (Optimized)")
    logger.info(f"Mode: {settings.trading_mode.value}")
    logger.info(f"Strategies: {engine.enabled_strategies}")
    logger.info(f"Max position: {settings.max_position_size_usdc} USDC")
    logger.info("=" * 50)

    wst["markets"] = await find_btc_markets(gamma)
    cycle = 0

    while True:
        try:
            cycle += 1
            logger.info(f"--- Cycle {cycle} ---")

            # 1. Get BTC price (feeds trend analysis)
            btc_price = await collector.get_btc_price()
            if btc_price:
                wst["btc_price"] = btc_price
                logger.info(f"BTC: ${btc_price:,.2f}")

            # 2. Check trend & volatility
            trend = collector.get_recent_trend(minutes=2)
            vol = collector.get_volatility()
            if trend is not None:
                logger.info(f"Trend(2m)={trend:+.2f}% Volatility={vol:.3f}%")

            # 3. Evaluate each market
            for market in wst["markets"][:5]:
                fresh = gamma.get_market(market.id)
                if fresh:
                    market.tokens = fresh.tokens

                token_id = market.tokens[0].token_id if market.tokens else ""
                ob = None
                if token_id:
                    obd = clob.get_orderbook(token_id)
                    if obd:
                        ob = {"bids": [{"price":b.price,"size":b.size} for b in obd.bids[:10]],
                              "asks": [{"price":a.price,"size":a.size} for a in obd.asks[:10]]}

                # Pass collector to strategy engine for trend analysis
                signal = await engine.evaluate(market, btc_price, ob, collector=collector)

                if signal and risk.can_trade(signal):
                    order = await orders.execute_signal(signal)
                    if order:
                        risk.record_trade(signal)
                        d = signal.dict() if hasattr(signal, "dict") else signal.__dict__
                        wst["signals"].append(d)
                        wst["trades_today"] = risk.daily_trades
                        wst["pnl_today"] = risk.daily_pnl
                await asyncio.sleep(1)

            if cycle % 10 == 0:
                wst["markets"] = await find_btc_markets(gamma)
            await asyncio.sleep(30)

        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Loop error: {e}")
            await asyncio.sleep(10)

def run_webui():
    import uvicorn
    from webui.app import app as wa
    logger.info(f"Web UI starting on {settings.webui_host}:{settings.webui_port}")
    uvicorn.run(wa, host=settings.webui_host, port=settings.webui_port, log_level="info")

@app.command()
def run(mode: str = typer.Option(None,"--mode","-m"),
        web: bool = typer.Option(True,"--web/--no-web"),
        port: int = typer.Option(8080,"--port","-p")):
    setup_logging()
    if mode:
        settings.trading_mode = TradingMode(mode)
    if web:
        import threading
        threading.Thread(target=run_webui, daemon=True).start()
    asyncio.run(trading_loop())

@app.command()
def scan(slug: str = typer.Argument("btc-5m"),
         limit: int = typer.Option(20,"--limit","-n")):
    setup_logging()
    gamma = GammaClient()
    t = Table(title=f"Markets: {slug}")
    t.add_column("ID",style="dim"); t.add_column("Slug",style="cyan")
    t.add_column("Question"); t.add_column("Price"); t.add_column("Vol")
    markets = gamma.get_markets(slug=slug, limit=limit, closed=False)
    if not markets:
        markets = gamma.get_markets(limit=limit, closed=False)
    for m in markets:
        p = m.tokens[0].price if m.tokens else 0
        t.add_row(m.id[:16], m.slug, m.question[:45], f"{p:.4f}",
                 f"${m.volume_24h:,.0f}" if m.volume_24h > 0 else "-")
    console.print(t)
    console.print(f"[dim]Total: {len(markets)}[/dim]")

@app.command()
def info():
    from rich.panel import Panel
    console.print(Panel(f"[bold]Polymarket Auto Trading[/bold]\n\n"
                        f"Mode: {settings.trading_mode.value}\n"
                        f"Strategies: momentum + price_gap\n"
                        f"MaxSize: {settings.max_position_size_usdc} USDC\n"
                        f"Risk: {settings.risk_per_trade_percent}%\n"
                        f"Web: http://{settings.webui_host}:{settings.webui_port}", title="System Info"))

if __name__ == "__main__":
    app()
