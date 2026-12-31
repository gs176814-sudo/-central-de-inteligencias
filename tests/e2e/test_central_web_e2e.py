import json
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[2]
WEB_ROOT = ROOT / "central" / "web"


class CentralWebE2ETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.socket = socket.socket()
        cls.socket.bind(("127.0.0.1", 0))
        cls.port = cls.socket.getsockname()[1]
        cls.socket.close()
        cls.server = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(cls.port), "--bind", "127.0.0.1"],
            cwd=WEB_ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        for _ in range(50):
            try:
                with urlopen(cls.base_url, timeout=1):
                    break
            except Exception:
                if cls.server.poll() is not None:
                    raise RuntimeError("Static web server stopped before becoming ready.")
                time.sleep(0.1)
        else:
            cls.server.terminate()
            raise RuntimeError("Static web server did not become ready.")
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.terminate()
        cls.server.wait(timeout=5)

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 1440, "height": 1000})
        self.page.goto(self.base_url, wait_until="domcontentloaded")

    def tearDown(self):
        self.page.close()

    def test_skip_link_moves_keyboard_user_to_main_content(self):
        self.page.keyboard.press("Tab")
        self.assertTrue(self.page.locator("a.skip-link").evaluate("(el) => el === document.activeElement"))
        self.page.keyboard.press("Enter")
        self.assertEqual(self.page.locator("main").get_attribute("id"), "main-content")
        self.assertEqual(self.page.evaluate("location.hash"), "#main-content")

    def test_primary_navigation_switches_pages_without_reload(self):
        self.page.locator('nav.nav button[data-page="brokers"]').click()
        self.assertIn("active", (self.page.locator("#brokers").get_attribute("class") or "").split())
        self.assertEqual(self.page.locator("#brokers h2").inner_text(), "Minhas Corretoras e fontes")
        self.page.locator('nav.nav button[data-page="market"]').click()
        self.assertIn("active", (self.page.locator("#market").get_attribute("class") or "").split())
        self.assertEqual(self.page.locator("#market h2").inner_text(), "Inteligência de mercado")

    def test_mobile_viewport_renders_and_captures_visual_evidence(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.reload(wait_until="domcontentloaded")
        self.assertTrue(self.page.locator("h1").is_visible())
        self.assertTrue(self.page.locator("nav.nav").is_visible())
        self.assertLessEqual(
            self.page.locator("main").evaluate("(el) => el.getBoundingClientRect().width"),
            390,
        )
        artifact_dir = ROOT / "artifacts"
        artifact_dir.mkdir(exist_ok=True)
        self.page.screenshot(path=str(artifact_dir / "central-mobile.png"), full_page=True)

    def test_kraken_spot_radar_uses_venue_specific_pairs_and_source(self):
        self.page.reload(wait_until="domcontentloaded")
        self.page.evaluate("window.centralGetApiToken = () => 'e2e-test-token'")
        requests = []

        def mock_analysis(route):
            from urllib.parse import parse_qs, urlparse
            query = parse_qs(urlparse(route.request.url).query)
            requests.append(query)
            payload = {
                "symbol": query["symbol"][0], "price": 100.0, "bias": "neutro",
                "indicators": {"rsi14": 50.0, "volume_vs_avg20": 1.1,
                               "volume_sma5_vs_avg20": 1.0, "taker_buy_ratio_20": None},
                "liquidity": {"spread_bps": 2.0, "bid_depth_quote_0_1pct": 1000,
                              "ask_depth_quote_0_1pct": 1000, "bid_depth_quote_0_5pct": 2000,
                              "ask_depth_quote_0_5pct": 2000, "bid_depth_quote_1pct": 3000,
                              "ask_depth_quote_1pct": 3000},
                "technical_evidence": {"gap_count": 0},
                "freshness_age_seconds": 10,
                "radar_gate": {"status": "approved", "reasons": []},
            }
            route.fulfill(status=200, content_type="application/json", body=json.dumps(payload))

        self.page.route("**/api/market/analysis?*", mock_analysis)
        self.page.locator('nav.nav button[data-page="manager"]').click()
        self.page.locator("#guidedPlatform").select_option("kraken")
        self.assertEqual(self.page.locator("#guidedSymbol").input_value(), "XBTUSD")
        self.page.locator("#guidedNext").click()
        self.page.locator("#guidedNext").click()
        self.assertFalse(self.page.locator('#guidedAssetMode option[value="scan"]').is_disabled())
        self.page.locator("#guidedAssetMode").select_option("scan")
        self.page.locator("#guidedScan").click()
        self.page.locator("#guidedStatus").get_by_text("Triagem Kraken Spot concluída").wait_for(timeout=15000)
        self.assertEqual(len(requests), 8)
        self.assertTrue(all(item.get("source") == ["kraken_spot"] for item in requests))
        self.assertTrue(all(item.get("include_liquidity") == ["true"] for item in requests))
        self.assertIn("XBTUSD", [item["symbol"][0] for item in requests])

    def test_backtest_source_selector_uses_venue_specific_limits_and_default_symbols(self):
        self.page.locator('nav.nav button[data-page="market"]').click()
        self.page.locator("#btSource").select_option("kraken_spot")
        self.assertEqual(self.page.locator("#marketSymbol").input_value(), "XBTUSD")
        self.page.locator("#btSource").select_option("binance_spot")
        self.assertEqual(self.page.locator("#marketSymbol").input_value(), "BTCUSDT")
        script = self.page.locator("#backtestPanel").inner_text()
        self.assertIn("500 candles", script)
        self.assertIn("3.000 candles", script)

    def test_personal_binance_connection_panel_is_present_and_secret_fields_are_masked(self):
        self.page.locator('nav.nav button[data-page="brokers"]').click()
        self.assertEqual(self.page.locator("#brokers h2").inner_text(), "Minhas Corretoras e fontes")
        self.page.locator('#platform-binance-spot button[data-broker-target="binanceAccountPanel"]').click()
        panel = self.page.locator("#binanceAccountPanel")
        self.assertTrue(panel.is_visible())
        self.assertTrue(self.page.get_by_role("heading", name="Conectar minha conta Binance Spot").is_visible())
        api_key = self.page.locator("#binanceApiKey")
        api_secret = self.page.locator("#binanceApiSecret")
        self.assertEqual(api_key.get_attribute("type"), "password")
        self.assertEqual(api_secret.get_attribute("type"), "password")
        self.assertEqual(api_key.get_attribute("autocomplete"), "off")
        self.assertEqual(api_secret.get_attribute("autocomplete"), "off")
        self.assertTrue(self.page.locator("#saveBinanceCredentials").is_visible())
        self.assertTrue(self.page.locator("#testBinanceConnection").is_visible())
        self.assertTrue(self.page.locator("#removeBinanceCredentials").is_visible())
        self.assertFalse(self.page.evaluate("Object.keys(localStorage).some(k => /binance|credential|secret/i.test(k))"))
        artifact_dir = ROOT / "artifacts"
        artifact_dir.mkdir(exist_ok=True)
        self.page.screenshot(path=str(artifact_dir / "binance-connection-desktop.png"), full_page=True)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.screenshot(path=str(artifact_dir / "binance-connection-mobile.png"), full_page=True)

    def test_desktop_viewport_renders_and_captures_visual_evidence(self):
        self.page.set_viewport_size({"width": 1440, "height": 1000})
        self.page.reload(wait_until="domcontentloaded")
        self.assertTrue(self.page.locator("main").is_visible())
        artifact_dir = ROOT / "artifacts"
        artifact_dir.mkdir(exist_ok=True)
        self.page.screenshot(path=str(artifact_dir / "central-desktop.png"), full_page=True)


    def test_kraken_spot_broker_card_is_visible_and_handles_missing_session(self):
        self.page.locator('nav.nav button[data-page="brokers"]').click()
        card = self.page.locator("#platform-kraken-spot")
        self.assertTrue(card.is_visible())
        self.assertEqual(self.page.locator("#krakenPair").input_value(), "XBTUSD")
        self.assertTrue(self.page.locator("#loadKrakenContext").is_visible())
        self.page.locator("#loadKrakenContext").click()
        self.assertIn("Conecte a sessão", self.page.locator("#krakenContextResult").inner_text())
        artifact_dir = ROOT / "artifacts"
        artifact_dir.mkdir(exist_ok=True)
        self.page.screenshot(path=str(artifact_dir / "kraken-spot-desktop.png"), full_page=True)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.screenshot(path=str(artifact_dir / "kraken-spot-mobile.png"), full_page=True)


    def test_kraken_spot_market_analysis_requires_ceo_session_before_request(self):
        self.page.locator('nav.nav button[data-page="market"]').click()
        self.page.locator("#marketSource").select_option("kraken_spot")
        self.page.locator("#marketSymbol").fill("XBTUSD")
        self.page.locator("#marketSubmit").click()
        self.assertIn("Conecte o backend", self.page.locator("#marketStatus").inner_text())
        self.assertIn("Sessão CEO não conectada", self.page.locator("#marketResult").inner_text())


    def test_okx_spot_broker_card_is_visible_and_handles_missing_session(self):
        self.page.locator('nav.nav button[data-page="brokers"]').click()
        card = self.page.locator("#platform-okx-spot")
        self.assertTrue(card.is_visible())
        self.assertEqual(self.page.locator("#okxInstrument").input_value(), "BTC-USDT")
        self.assertTrue(self.page.locator("#loadOkxContext").is_visible())
        self.page.locator("#loadOkxContext").click()
        self.assertIn("Conecte a sessão CEO", self.page.locator("#okxContextResult").inner_text())

    def test_okx_spot_market_analysis_requires_ceo_session_before_request(self):
        self.page.locator('nav.nav button[data-page="market"]').click()
        self.page.locator("#marketSource").select_option("kraken_spot")
        self.assertEqual(self.page.locator("#marketSymbol").input_value(), "XBTUSD")
        self.page.locator("#marketSource").select_option("okx_spot")
        self.assertEqual(self.page.locator("#marketSymbol").input_value(), "BTC-USDT")
        self.page.locator("#marketSymbol").fill("BTC-USDT")
        self.page.locator("#marketSubmit").click()
        self.assertIn("Conecte o backend", self.page.locator("#marketStatus").inner_text())
        self.assertIn("Sessão CEO não conectada", self.page.locator("#marketResult").inner_text())


    def test_local_execution_bridge_panel_is_visible_and_requires_ceo_session(self):
        self.page.locator('nav.nav button[data-page="brokers"]').click()
        panel = self.page.locator("#localExecutionBridgePanel")
        self.assertTrue(panel.is_visible())
        self.assertTrue(panel.get_by_role("button", name="Gerar código de pareamento").is_visible())
        self.assertIn("não conecta à Binance", panel.inner_text())
        self.page.locator("#executionBridgePair").click()
        self.assertIn("Conecte a sessão da Central primeiro", self.page.locator("#executionBridgePairingStatus").inner_text())


if __name__ == "__main__":
    unittest.main()
