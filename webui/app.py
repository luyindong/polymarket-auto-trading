import sys, os, json
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import uvicorn
from loguru import logger
from config.config import settings

base = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="Polymarket Dashboard")
ws_clients = set()

# Shared state
state = {
    "markets": [], "signals": [], "btc_price": None,
    "system_status": "idle", "trades_today": 0, "pnl_today": 0.0,
    "balance": {"available": 0.0, "total": 0.0, "locked": 0.0},
}

def json_serial(obj):
    if isinstance(obj, (datetime,)): return obj.isoformat()
    if hasattr(obj, "dict"): return obj.dict()
    if hasattr(obj, "__dict__"): return obj.__dict__
    return str(obj)

with open(os.path.join(base, "templates", "index.html"), "r", encoding="utf-8") as f:
    INDEX_HTML = f.read()

@app.get("/", response_class=HTMLResponse)
async def index():
    return HTMLResponse(INDEX_HTML)

@app.get("/api/status")
async def get_status():
    return state

@app.post("/api/start")
async def start_bot():
    state["system_status"] = "running"
    return {"status": "started"}

@app.post("/api/stop")
async def stop_bot():
    state["system_status"] = "stopped"
    return {"status": "stopped"}

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    ws_clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_clients.discard(ws)

async def broadcast_state():
    dead = set()
    payload = json.dumps(state, default=json_serial, ensure_ascii=False)
    for ws in ws_clients:
        try:
            await ws.send_text(payload)
        except Exception:
            dead.add(ws)
    ws_clients -= dead

def run(host=None, port=None):
    h = host or settings.webui_host
    p = port or settings.webui_port
    logger.info(f"Web UI: http://{h}:{p}")
    uvicorn.run(app, host=h, port=p, log_level="info")

if __name__ == "__main__":
    run()
