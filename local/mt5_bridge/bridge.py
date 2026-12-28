"""Read-only local MetaTrader 5 bridge.

Only symbol selection, last tick, and closed OHLCV bars are read. This module
never calls account_info, positions_get, orders_get, order_send, or login.
"""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TIMEFRAME_ATTRS = {
    "1m": "TIMEFRAME_M1",
    "5m": "TIMEFRAME_M5",
    "15m": "TIMEFRAME_M15",
    "30m": "TIMEFRAME_M30",
    "1h": "TIMEFRAME_H1",
    "4h": "TIMEFRAME_H4",
    "1d": "TIMEFRAME_D1",
}
RATE_FIELDS = ("time", "open", "high", "low", "close", "tick_volume", "spread", "real_volume")
TICK_FIELDS = ("time_msc", "bid", "ask", "last", "volume", "volume_real", "flags")


def _native(value):
    return value.item() if hasattr(value, "item") else value


def build_payload(symbol, timeframe, rates, tick, now=None):
    rows = []
    for row in rates:
        rows.append({field: _native(row[field]) for field in RATE_FIELDS})
    tick_data = tick._asdict() if hasattr(tick, "_asdict") else dict(tick)
    clean_tick = {field: _native(tick_data.get(field, 0)) for field in TICK_FIELDS}
    return {
        "schema_version": 1,
        "source": "MetaTrader5",
        "symbol": str(symbol),
        "timeframe": str(timeframe).lower(),
        "collected_at": (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat(),
        "tick": clean_tick,
        "rates": rows,
    }


def collect_snapshot(mt5, symbol, timeframe, bars=200):
    timeframe = str(timeframe).lower()
    attribute = TIMEFRAME_ATTRS.get(timeframe)
    if not attribute:
        raise ValueError("Timeframe não permitido: " + timeframe)
    if not mt5.symbol_select(symbol, True):
        raise RuntimeError("Não foi possível selecionar o símbolo no Market Watch: " + symbol)
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError("Sem tick disponível para " + symbol + ": " + str(mt5.last_error()))
    # start_pos=1 intentionally skips the still-forming candle (index zero).
    rates = mt5.copy_rates_from_pos(symbol, getattr(mt5, attribute), 1, min(max(int(bars), 60), 300))
    if rates is None or len(rates) < 60:
        raise RuntimeError("Histórico insuficiente para " + symbol + " " + timeframe + ": " + str(mt5.last_error()))
    return build_payload(symbol, timeframe, rates, tick)


def post_snapshot(server_url, token, payload, timeout=10):
    url = server_url.rstrip("/") + "/api/connectors/mt5/snapshot"
    body = json.dumps(payload, separators=(",", ":"), allow_nan=False).encode("utf-8")
    request = Request(
        url, data=body, method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token,
            "User-Agent": "CentralMT5ReadOnlyBridge/1.0",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise RuntimeError("Ponte rejeitada pelo servidor. Verifique MT5_BRIDGE_TOKEN no Render e no arquivo .env.") from exc
        raise RuntimeError("Servidor respondeu HTTP " + str(exc.code) + " ao receber snapshot MT5.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise RuntimeError("Falha de comunicação com a Central: " + type(exc).__name__) from exc


def load_env_file(path):
    path = Path(path)
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if not os.environ.get(key.strip()):
            os.environ[key.strip()] = value.strip().strip('"').strip("'")


def main():
    root = Path(__file__).resolve().parent
    load_env_file(root / ".env")
    server_url = os.getenv("CENTRAL_URL", "https://central-de-inteligencias-2vea.onrender.com").strip()
    token = os.getenv("MT5_BRIDGE_TOKEN", "").strip()
    if len(token) < 32:
        print("MT5_BRIDGE_TOKEN ausente ou curto. Execute setup.bat e configure o mesmo valor no Render.")
        return 2
    config_path = root / "config.json"
    if not config_path.exists():
        print("config.json não encontrado. Execute setup.bat.")
        return 2
    config = json.loads(config_path.read_text(encoding="utf-8"))
    symbols = config.get("symbols", [])
    timeframes = config.get("timeframes", [])
    bars = int(config.get("bars", 200))
    poll_seconds = max(30, int(config.get("poll_seconds", 60)))
    if not symbols or not timeframes:
        print("Adicione símbolos e timeframes em config.json.")
        return 2

    try:
        import MetaTrader5 as mt5
    except ImportError:
        print("MetaTrader5 não instalado. Execute setup.bat.")
        return 2
    if not mt5.initialize():
        print("Não foi possível conectar ao terminal MT5:", mt5.last_error())
        mt5.shutdown()
        return 2

    print("Ponte MT5 somente leitura iniciada. Não envia ordens nem lê posições.")
    try:
        while True:
            for symbol in symbols:
                for timeframe in timeframes:
                    try:
                        payload = collect_snapshot(mt5, symbol, timeframe, bars)
                        result = post_snapshot(server_url, token, payload)
                        print(
                            datetime.now().strftime("%H:%M:%S"),
                            symbol, timeframe, result.get("status", "received"),
                            str(result.get("bars", 0)) + " candles",
                        )
                    except Exception as exc:
                        print("AVISO", symbol, timeframe, str(exc)[:220])
            time.sleep(poll_seconds)
    except KeyboardInterrupt:
        print("Encerrando ponte MT5...")
    finally:
        mt5.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
