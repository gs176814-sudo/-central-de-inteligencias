import json
import os
import unittest
from unittest.mock import patch

from central.binance_account import account_connection_status, fetch_spot_account, BinanceAccountUnavailable


class BinanceAccountTests(unittest.TestCase):
    def test_unconfigured_status(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(account_connection_status()["configured"])
            with self.assertRaises(BinanceAccountUnavailable):
                fetch_spot_account()

    @patch("central.binance_account.urlopen")
    def test_fetches_only_nonzero_balances(self, mocked):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"canTrade":False,"accountType":"SPOT","updateTime":123,"balances":[
                    {"asset":"USDT","free":"10","locked":"0"},
                    {"asset":"BTC","free":"0","locked":"0"}
                ]}).encode()
        mocked.return_value=Response()
        with patch.dict(os.environ, {"BINANCE_API_KEY":"key","BINANCE_API_SECRET":"secret"}):
            result=fetch_spot_account()
        request = mocked.call_args.args[0]
        self.assertTrue(request.full_url.startswith("https://api-gcp.binance.com/api/v3/account?"))
        self.assertEqual(result["balance_count"],1)
        self.assertEqual(result["balances"][0]["asset"],"USDT")
        self.assertEqual(result["mode"],"read_only")

    @patch("central.binance_account.urlopen")
    def test_rejects_exchange_auth_failure(self, mocked):
        from urllib.error import HTTPError
        mocked.side_effect=HTTPError("https://api-gcp.binance.com",401,"unauthorized",{},None)
        with patch.dict(os.environ, {"BINANCE_API_KEY":"key","BINANCE_API_SECRET":"secret"}):
            with self.assertRaises(BinanceAccountUnavailable) as raised:
                fetch_spot_account()
        self.assertIn("HTTP 401", str(raised.exception))

    @patch("central.binance_account.urlopen")
    def test_451_exposes_sanitized_exchange_reason(self, mocked):
        from urllib.error import HTTPError
        from io import BytesIO
        body = json.dumps({
            "code": 0,
            "msg": "Service unavailable from a restricted location"
        }).encode()
        mocked.side_effect=HTTPError(
            "https://api-gcp.binance.com",451,"Unavailable For Legal Reasons",{},
            BytesIO(body)
        )
        with patch.dict(os.environ, {"BINANCE_API_KEY":"key","BINANCE_API_SECRET":"secret"}):
            with self.assertRaises(BinanceAccountUnavailable) as raised:
                fetch_spot_account()
        self.assertIn("HTTP 451", str(raised.exception))
        self.assertIn("restricted location", str(raised.exception))
        self.assertNotIn("signature", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
