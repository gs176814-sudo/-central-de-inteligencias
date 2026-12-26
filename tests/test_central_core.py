from datetime import datetime, timedelta, timezone
from decimal import Decimal
import unittest
from central.approval import ApprovalManager, ApprovalStatus
from central.connectors import ConnectorRegistry, PlatformConnector
from central.models import ConnectorCapabilities, ConnectorStatus, Instrument, MarketDataSnapshot, MarketType, OrderIntent, OrderSide

class DummyConnector(PlatformConnector):
    @property
    def capabilities(self): return ConnectorCapabilities("demo", (MarketType.SPOT,), read_market_data=True, live_execution=False)
    @property
    def status(self): return ConnectorStatus.READ_ONLY
    def fetch_market_data(self, instrument): return MarketDataSnapshot.now("demo", instrument.symbol, "test-fixture", {})

class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.instrument = Instrument("BTC/USDT", MarketType.SPOT, "binance", "USDT")
        self.intent = OrderIntent("binance", self.instrument, OrderSide.BUY, Decimal("0.001"))
        self.manager = ApprovalManager()
    def test_exact_scope_and_one_time_consumption(self):
        req = self.manager.request(self.intent, self.now)
        self.manager.decide(req.request_id, approve=True, actor="CEO", now=self.now)
        self.manager.consume(req.request_id, self.intent, self.now)
        self.assertEqual(req.status, ApprovalStatus.CONSUMED)
        with self.assertRaises(ValueError): self.manager.consume(req.request_id, self.intent, self.now)
    def test_changed_quantity_cannot_reuse_approval(self):
        req = self.manager.request(self.intent, self.now)
        self.manager.decide(req.request_id, approve=True, actor="CEO", now=self.now)
        changed = OrderIntent("binance", self.instrument, OrderSide.BUY, Decimal("0.002"))
        with self.assertRaises(ValueError): self.manager.consume(req.request_id, changed, self.now)
    def test_pending_and_rejected_requests_cannot_be_consumed(self):
        req = self.manager.request(self.intent, self.now)
        with self.assertRaises(ValueError): self.manager.consume(req.request_id, self.intent, self.now)
        self.manager.decide(req.request_id, approve=False, actor="CEO", now=self.now)
        with self.assertRaises(ValueError): self.manager.consume(req.request_id, self.intent, self.now)
    def test_expired_request_cannot_be_approved(self):
        req = self.manager.request(self.intent, self.now)
        with self.assertRaises(ValueError): self.manager.decide(req.request_id, approve=True, actor="CEO", now=self.now + timedelta(minutes=11))
        self.assertEqual(req.status, ApprovalStatus.EXPIRED)

class ConnectorTests(unittest.TestCase):
    def test_registry_rejects_duplicate_venues(self):
        registry = ConnectorRegistry(); registry.register(DummyConnector())
        with self.assertRaises(ValueError): registry.register(DummyConnector())
    def test_live_submission_fails_closed_by_default(self):
        instrument = Instrument("BTC/USDT", MarketType.SPOT, "demo")
        intent = OrderIntent("demo", instrument, OrderSide.BUY, Decimal("1"))
        with self.assertRaises(RuntimeError): DummyConnector().submit_order(intent)

if __name__ == "__main__": unittest.main()
