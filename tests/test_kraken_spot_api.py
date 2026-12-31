import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import app

TOKEN = "kraken-api-test-token-long-enough-123456"


class KrakenSpotApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "kraken-api.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")
        self.headers = {"Authorization": "Bearer " + TOKEN}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    @patch("central.server.fetch_kraken_spot_context")
    def test_authenticated_route_returns_venue_specific_read_only_context(self, fetch):
        fetch.return_value = {
            "status": "available", "venue": "kraken", "market": "Kraken Spot",
            "symbol": "XBTUSD", "source": "Kraken Spot public API",
            "execution": "disabled", "ticker_24h": {"volume_24h_base": 10},
            "order_book": {"spread_bps": 2.0},
        }
        response = self.client.get("/api/market/kraken?pair=XBTUSD", headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["venue"], "kraken")
        self.assertEqual(response.json()["execution"], "disabled")
        fetch.assert_called_once_with("XBTUSD")

    def test_route_requires_ceo_authentication(self):
        response = self.client.get("/api/market/kraken?pair=XBTUSD")
        self.assertEqual(response.status_code, 401)

    @patch("central.server.fetch_kraken_spot_context")
    def test_invalid_pair_maps_to_422(self, fetch):
        fetch.side_effect = ValueError("invalid pair")
        response = self.client.get("/api/market/kraken?pair=BTC%2FUSD", headers=self.headers)
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
