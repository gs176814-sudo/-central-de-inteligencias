import unittest
from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import patch

from local.mt5_bridge import bridge


class FakeTick:
    def _asdict(self):
        return {
            "time_msc": 1789999000000, "bid": 1.1000, "ask": 1.1002,
            "last": 1.1001, "volume": 0, "volume_real": 0.0, "flags": 2,
        }


class FakeMT5:
    TIMEFRAME_H1 = 16385

    def __init__(self):
        self.selected = []
        self.copy_args = None

    def symbol_select(self, symbol, selected):
        self.selected.append((symbol, selected))
        return True

    def symbol_info_tick(self, symbol):
        return FakeTick()

    def copy_rates_from_pos(self, symbol, timeframe, start_pos, count):
        self.copy_args = (symbol, timeframe, start_pos, count)
        return [
            {
                "time": 1789990000 + index * 3600,
                "open": 1.1, "high": 1.101, "low": 1.099,
                "close": 1.100 + index / 100000,
                "tick_volume": 100 + index, "spread": 2,
                "real_volume": 0,
            }
            for index in range(60)
        ]

    def last_error(self):
        return (0, "ok")


class MT5BridgeTests(unittest.TestCase):
    def test_collect_snapshot_uses_closed_bars_only(self):
        mt5 = FakeMT5()
        result = bridge.collect_snapshot(mt5, "EURUSD", "1h", 200)
        self.assertEqual(result["source"], "MetaTrader5")
        self.assertEqual(result["symbol"], "EURUSD")
        self.assertEqual(result["timeframe"], "1h")
        self.assertEqual(len(result["rates"]), 60)
        self.assertEqual(mt5.copy_args, ("EURUSD", FakeMT5.TIMEFRAME_H1, 1, 200))
        self.assertEqual(result["tick"]["bid"], 1.1)

    def test_rejects_unsupported_timeframe(self):
        with self.assertRaises(ValueError):
            bridge.collect_snapshot(FakeMT5(), "EURUSD", "2h", 100)

    @patch("local.mt5_bridge.bridge.urlopen")
    def test_post_snapshot_uses_separate_bearer_token(self, mocked):
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return b'{"status":"received","bars":60}'
        mocked.return_value = Response()
        payload = bridge.collect_snapshot(FakeMT5(), "EURUSD", "1h", 100)
        result = bridge.post_snapshot("https://central.test", "x" * 48, payload)
        self.assertEqual(result["status"], "received")
        request = mocked.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer " + "x" * 48)
        self.assertIn("/api/connectors/mt5/snapshot", request.full_url)

    def test_bridge_source_has_no_trading_or_account_access_calls(self):
        source = Path(bridge.__file__).read_text(encoding="utf-8")
        for forbidden in ("order_send(", "positions_get(", "orders_get(", "account_info(", "login("):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
