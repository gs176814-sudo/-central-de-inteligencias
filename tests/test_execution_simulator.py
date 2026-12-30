import unittest
from central.execution_simulator import ExecutionSimulator, payload_digest

class ExecutionSimulatorTests(unittest.TestCase):
    def setUp(self):
        self.simulator = ExecutionSimulator()
        self.payload = {"venue":"binance","market":"spot","symbol":"BTCUSDT",
                        "side":"buy","type":"limit","quantity":"0.001",
                        "limit_price":"50000","client_order_id":"dry-run-001"}
        self.now = "2026-12-30T12:00:00Z"
        self.approval = {"approved":True,"approval_id":"approval-001",
                         "payload_hash":payload_digest(self.payload),
                         "approved_at":"2026-12-30T11:59:00Z",
                         "expires_at":"2026-12-30T12:05:00Z"}
        self.preflight = {"market_open":True,"quote_fresh":True,
                          "spread_within_limit":True,"depth_sufficient":True,
                          "balance_verified":True,"broker_filters_valid":True,
                          "risk_limits_ok":True,"no_conflicting_order":True}

    def test_payload_digest_is_independent_of_dictionary_key_order(self):
        self.assertEqual(payload_digest({"symbol":"BTCUSDT","side":"buy"}),
                         payload_digest({"side":"buy","symbol":"BTCUSDT"}))

    def test_success_is_only_dry_run_and_never_sends_broker_request(self):
        result=self.simulator.simulate(self.payload,self.approval,self.preflight,"idem-001",now=self.now)
        self.assertEqual(result["state"],"dry_run_ready")
        self.assertEqual(result["execution_mode"],"dry_run")
        self.assertFalse(result["execution_enabled"])
        self.assertFalse(result["broker_request_sent"])
        self.assertFalse(result["live_execution_available"])

    def test_live_execution_cannot_be_enabled_in_constructor(self):
        with self.assertRaises(ValueError): ExecutionSimulator(execution_enabled=True)

    def test_missing_approval_is_rejected(self):
        result=self.simulator.simulate(self.payload,None,self.preflight,"idem-002",now=self.now)
        self.assertIn("Aprovação explícita ausente.",result["reasons"])

    def test_payload_changed_after_approval_is_rejected(self):
        changed={**self.payload,"quantity":"0.002"}
        result=self.simulator.simulate(changed,self.approval,self.preflight,"idem-003",now=self.now)
        self.assertIn("Hash da aprovação não corresponde ao payload.",result["reasons"])

    def test_expired_approval_is_rejected(self):
        expired={**self.approval,"expires_at":"2026-12-30T11:59:59Z"}
        result=self.simulator.simulate(self.payload,expired,self.preflight,"idem-004",now=self.now)
        self.assertIn("Aprovação expirada.",result["reasons"])

    def test_future_approval_is_rejected(self):
        future={**self.approval,"approved_at":"2026-12-30T12:01:00Z"}
        result=self.simulator.simulate(self.payload,future,self.preflight,"idem-005",now=self.now)
        self.assertIn("Aprovação ainda não estava válida no horário informado.",result["reasons"])

    def test_every_preflight_gate_is_mandatory(self):
        for gate in self.preflight:
            with self.subTest(gate=gate):
                failed={**self.preflight,gate:False}
                result=self.simulator.simulate(self.payload,self.approval,failed,f"idem-{gate}",now=self.now)
                self.assertEqual(result["state"],"rejected")
                self.assertTrue(any(gate in reason for reason in result["reasons"]))

    def test_missing_preflight_is_rejected(self):
        result=self.simulator.simulate(self.payload,self.approval,None,"idem-006",now=self.now)
        self.assertEqual(result["state"],"rejected")

    def test_same_idempotency_key_and_payload_returns_same_result(self):
        first=self.simulator.simulate(self.payload,self.approval,self.preflight,"idem-007",now=self.now)
        second=self.simulator.simulate(self.payload,self.approval,self.preflight,"idem-007",now=self.now)
        self.assertEqual(first,second)
        self.assertEqual(len(self.simulator.audit_events()),1)

    def test_reusing_idempotency_key_for_different_payload_is_rejected(self):
        self.simulator.simulate(self.payload,self.approval,self.preflight,"idem-008",now=self.now)
        changed={**self.payload,"quantity":"0.003"}
        result=self.simulator.simulate(changed,self.approval,self.preflight,"idem-008",now=self.now)
        self.assertEqual(result["state"],"rejected")
        self.assertEqual(result["reason_code"],"idempotency_conflict")

    def test_payload_rejects_nan_and_non_json_values(self):
        with self.assertRaises(ValueError): payload_digest({"quantity":float("nan")})
        with self.assertRaises(ValueError): payload_digest({"quantity":object()})

    def test_approval_timestamps_must_include_timezone(self):
        invalid={**self.approval,"approved_at":"2026-12-30T11:59:00"}
        result=self.simulator.simulate(self.payload,invalid,self.preflight,"idem-009",now=self.now)
        self.assertEqual(result["state"],"rejected")

    def test_audit_does_not_store_order_payload_or_secrets(self):
        self.simulator.simulate(self.payload,self.approval,self.preflight,"idem-010",now=self.now)
        event=self.simulator.audit_events()[0]
        self.assertNotIn("payload",event)
        self.assertNotIn("quantity",event)
        self.assertEqual(event["payload_hash"],payload_digest(self.payload))

if __name__ == "__main__":
    unittest.main()
