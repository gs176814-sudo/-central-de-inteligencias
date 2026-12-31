import unittest

from central.execution_state_machine import (
    ExecutionStateMachine,
    SimulatedExecutionGateway,
    StateTransitionError,
)


HASH = "a" * 64
DRY_RUN = {
    "state": "dry_run_ready",
    "execution_mode": "dry_run",
    "payload_hash": HASH,
    "execution_enabled": False,
    "broker_request_sent": False,
    "live_execution_available": False,
}


class ExecutionStateMachineTests(unittest.TestCase):
    def setUp(self):
        self.machine = ExecutionStateMachine()
        self.machine.create("order-1", HASH, "1")
        self.machine.apply("order-1", "approve")
        self.machine.apply("order-1", "preflight_passed")

    def test_happy_path_requires_ordered_transitions(self):
        self.machine.apply("order-1", "submit")
        result = self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.assertEqual(result["state"], "acknowledged")

    def test_out_of_order_transition_is_rejected(self):
        with self.assertRaises(StateTransitionError):
            self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")

    def test_timeout_before_submit_is_rejected_without_unknown_state(self):
        result = self.machine.apply("order-1", "timeout_before_submit")
        self.assertEqual(result["state"], "rejected")
        self.assertEqual(result["reason"], "timeout_before_submission")

    def test_timeout_after_submit_becomes_unknown(self):
        self.machine.apply("order-1", "submit")
        result = self.machine.apply("order-1", "timeout_after_submit")
        self.assertEqual(result["state"], "unknown")
        self.assertEqual(result["reason"], "submission_outcome_unknown")

    def test_reconciliation_not_found_stays_blocked(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "timeout_after_submit")
        result = self.machine.apply("order-1", "reconcile", status="not_found")
        self.assertEqual(result["state"], "reconciliation_required")
        with self.assertRaises(StateTransitionError):
            self.machine.apply("order-1", "submit")

    def test_reconciliation_can_confirm_acknowledged(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "timeout_after_submit")
        result = self.machine.apply("order-1", "reconcile", status="acknowledged")
        self.assertEqual(result["state"], "acknowledged")

    def test_partial_fills_update_remaining_and_weighted_average(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        partial = self.machine.apply("order-1", "fill", quantity="0.4", price="100", event_id="fill-1")
        final = self.machine.apply("order-1", "fill", quantity="0.2", price="110", event_id="fill-2")
        self.assertEqual(partial["state"], "partially_filled")
        self.assertEqual(final["filled_quantity"], "0.6")
        self.assertEqual(final["remaining_quantity"], "0.4")
        self.assertEqual(final["average_fill_price"], "103.3333333333333333333333333")

    def test_fill_cannot_exceed_approved_quantity(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        with self.assertRaises(StateTransitionError):
            self.machine.apply("order-1", "fill", quantity="1.1", price="100", event_id="fill-over")

    def test_full_fill_is_terminal(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        result = self.machine.apply("order-1", "fill", quantity="1", price="100", event_id="fill-full")
        self.assertEqual(result["state"], "filled")
        with self.assertRaises(StateTransitionError):
            self.machine.apply("order-1", "cancel_request")

    def test_duplicate_fill_event_is_idempotent(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        first = self.machine.apply("order-1", "fill", quantity="0.2", price="100", event_id="fill-dup")
        second = self.machine.apply("order-1", "fill", quantity="0.2", price="100", event_id="fill-dup")
        self.assertEqual(first, second)
        self.assertEqual(second["filled_quantity"], "0.2")

    def test_cancel_request_is_not_cancellation_confirmation(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        requested = self.machine.apply("order-1", "cancel_request")
        self.assertEqual(requested["state"], "cancel_requested")
        canceled = self.machine.apply("order-1", "cancel_confirmed")
        self.assertEqual(canceled["state"], "canceled")

    def test_rejected_cancel_returns_to_acknowledged(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.machine.apply("order-1", "cancel_request")
        result = self.machine.apply("order-1", "cancel_rejected")
        self.assertEqual(result["state"], "acknowledged")

    def test_rejected_cancel_after_partial_fill_preserves_partial_state(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.machine.apply("order-1", "fill", quantity="0.3", price="100", event_id="fill-before-cancel")
        self.machine.apply("order-1", "cancel_request")
        result = self.machine.apply("order-1", "cancel_rejected")
        self.assertEqual(result["state"], "partially_filled")
        self.assertEqual(result["filled_quantity"], "0.3")

    def test_cancel_confirmation_preserves_prior_partial_fill(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.machine.apply("order-1", "fill", quantity="0.3", price="100", event_id="fill-before-cancel")
        self.machine.apply("order-1", "cancel_request")
        result = self.machine.apply("order-1", "cancel_confirmed")
        self.assertEqual(result["state"], "canceled")
        self.assertEqual(result["filled_quantity"], "0.3")
        self.assertEqual(result["remaining_quantity"], "0.7")

    def test_reconciliation_rejects_inconsistent_fill_quantity(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "timeout_after_submit")
        with self.assertRaises(ValueError):
            self.machine.apply("order-1", "reconcile", status="filled", filled_quantity="0.5")

    def test_terminal_state_cannot_be_reopened(self):
        self.machine.apply("order-1", "timeout_before_submit")
        with self.assertRaises(StateTransitionError):
            self.machine.apply("order-1", "approve")

    def test_duplicate_event_id_does_not_duplicate_fill(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        first = self.machine.apply("order-1", "fill", quantity="0.25", price="100", event_id="same-event")
        second = self.machine.apply("order-1", "fill", quantity="0.5", price="100", event_id="same-event")
        self.assertEqual(first["filled_quantity"], second["filled_quantity"])

    def test_same_event_id_is_scoped_to_each_order(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.machine.create("order-2", HASH, "1")
        self.machine.apply("order-2", "approve")
        self.machine.apply("order-2", "preflight_passed")
        self.machine.apply("order-2", "submit")
        self.machine.apply("order-2", "acknowledge", external_order_id="sim-2")
        first = self.machine.apply("order-1", "fill", quantity="0.2", price="100", event_id="exchange-fill-1")
        second = self.machine.apply("order-2", "fill", quantity="0.3", price="105", event_id="exchange-fill-1")
        self.assertEqual(first["filled_quantity"], "0.2")
        self.assertEqual(second["filled_quantity"], "0.3")

    def test_gateway_requires_dry_run_approval(self):
        gateway = SimulatedExecutionGateway()
        with self.assertRaises(StateTransitionError):
            gateway.submit(client_order_id="g-1", payload_hash=HASH, quantity="1", dry_run_result={"state": "rejected"}, kill_switch_active=False)


    def test_gateway_requires_explicit_dry_run_mode_and_all_safety_flags(self):
        gateway = SimulatedExecutionGateway()
        invalid_results = [
            {**DRY_RUN, "execution_mode": "live"},
            {key: value for key, value in DRY_RUN.items() if key != "execution_enabled"},
            {**DRY_RUN, "execution_enabled": True},
            {**DRY_RUN, "broker_request_sent": True},
            {**DRY_RUN, "live_execution_available": True},
        ]
        for index, invalid in enumerate(invalid_results):
            with self.subTest(index=index):
                with self.assertRaises(StateTransitionError):
                    gateway.submit(
                        client_order_id=f"unsafe-dry-run-{index}", payload_hash=HASH,
                        quantity="1", dry_run_result=invalid, kill_switch_active=False,
                    )

    def test_fill_during_pending_cancel_keeps_cancel_pending_until_confirmation(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.machine.apply("order-1", "cancel_request")
        partial = self.machine.apply(
            "order-1", "fill", quantity="0.2", price="100", event_id="late-fill"
        )
        self.assertEqual(partial["state"], "cancel_requested")
        canceled = self.machine.apply("order-1", "cancel_confirmed")
        self.assertEqual(canceled["state"], "canceled")
        self.assertEqual(canceled["filled_quantity"], "0.2")
        self.assertEqual(canceled["remaining_quantity"], "0.8")

    def test_reconciliation_cannot_reduce_previously_confirmed_fill(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "acknowledge", external_order_id="sim-1")
        self.machine.apply("order-1", "fill", quantity="0.4", price="100", event_id="known-fill")
        self.machine.apply("order-1", "timeout_after_submit")
        with self.assertRaises(ValueError):
            self.machine.apply(
                "order-1", "reconcile", status="partially_filled",
                filled_quantity="0.2", average_fill_price="100",
            )

    def test_gateway_blocks_active_or_unavailable_kill_switch(self):
        gateway = SimulatedExecutionGateway()
        for value in (True, None):
            with self.subTest(kill_switch_active=value):
                with self.assertRaises(StateTransitionError):
                    gateway.submit(
                        client_order_id=f"kill-{value}",
                        payload_hash=HASH,
                        quantity="1",
                        dry_run_result=DRY_RUN,
                        kill_switch_active=value,
                    )

    def test_gateway_is_local_only_and_live_execution_cannot_be_enabled(self):
        gateway = SimulatedExecutionGateway()
        self.assertFalse(gateway.execution_enabled)
        with self.assertRaises(ValueError):
            SimulatedExecutionGateway(execution_enabled=True)

    def test_gateway_submit_creates_only_simulated_acknowledgement(self):
        gateway = SimulatedExecutionGateway()
        result = gateway.submit(client_order_id="g-2", payload_hash=HASH, quantity="1", dry_run_result=DRY_RUN, kill_switch_active=False)
        self.assertEqual(result["state"], "acknowledged")
        self.assertEqual(result["external_order_id"], "sim-g-2")
        self.assertFalse(gateway.execution_enabled)

    def test_gateway_same_id_same_payload_is_idempotent(self):
        gateway = SimulatedExecutionGateway()
        first = gateway.submit(client_order_id="g-3", payload_hash=HASH, quantity="1", dry_run_result=DRY_RUN, kill_switch_active=False)
        second = gateway.submit(client_order_id="g-3", payload_hash=HASH, quantity="1", dry_run_result=DRY_RUN, kill_switch_active=False)
        self.assertEqual(first, second)

    def test_gateway_same_id_different_payload_is_rejected(self):
        gateway = SimulatedExecutionGateway()
        gateway.submit(client_order_id="g-4", payload_hash=HASH, quantity="1", dry_run_result=DRY_RUN, kill_switch_active=False)
        with self.assertRaises(StateTransitionError):
            gateway.submit(client_order_id="g-4", payload_hash="b" * 64, quantity="1", dry_run_result=DRY_RUN, kill_switch_active=False)

    def test_reconciliation_mismatch_is_rejected_before_submission(self):
        with self.assertRaises(StateTransitionError):
            self.machine.apply("order-1", "reconcile_mismatch")

    def test_partial_reconciliation_requires_a_valid_average_price(self):
        self.machine.apply("order-1", "submit")
        self.machine.apply("order-1", "timeout_after_submit")
        with self.assertRaises(ValueError):
            self.machine.apply("order-1", "reconcile", status="partially_filled", filled_quantity="0.4")
        result = self.machine.apply(
            "order-1", "reconcile", status="partially_filled",
            filled_quantity="0.4", average_fill_price="101.25",
        )
        self.assertEqual(result["filled_quantity"], "0.4")
        self.assertEqual(result["average_fill_price"], "101.25")

    def test_durable_ledger_restores_order_audit_and_event_deduplication_after_restart(self):
        import tempfile
        from pathlib import Path
        from central.server import CentralStore

        with tempfile.TemporaryDirectory() as directory:
            store = CentralStore(str(Path(directory) / "execution.sqlite3"))
            first = SimulatedExecutionGateway(store=store, state_key="test:restart")
            first.submit(client_order_id="persist-1", payload_hash=HASH, quantity="1",
                         dry_run_result=DRY_RUN, kill_switch_active=False)
            first.fill("persist-1", quantity="0.25", price="100", event_id="exchange-fill-1")
            audit_count = len(first.state_machine.audit_events())

            recovered = SimulatedExecutionGateway(store=store, state_key="test:restart")
            restored = recovered.state_machine.get("persist-1")
            self.assertEqual(restored["state"], "partially_filled")
            self.assertEqual(restored["filled_quantity"], "0.25")
            self.assertEqual(len(recovered.state_machine.audit_events()), audit_count)

            duplicate = recovered.fill("persist-1", quantity="0.75", price="110",
                                       event_id="exchange-fill-1")
            self.assertEqual(duplicate["filled_quantity"], "0.25")
            self.assertEqual(len(recovered.state_machine.audit_events()), audit_count)

    def test_two_gateway_instances_serialize_same_event_id_without_double_fill(self):
        import tempfile
        from pathlib import Path
        from central.server import CentralStore

        with tempfile.TemporaryDirectory() as directory:
            store = CentralStore(str(Path(directory) / "execution.sqlite3"))
            first = SimulatedExecutionGateway(store=store, state_key="test:concurrent")
            first.submit(client_order_id="shared-1", payload_hash=HASH, quantity="1",
                         dry_run_result=DRY_RUN, kill_switch_active=False)
            second = SimulatedExecutionGateway(store=store, state_key="test:concurrent")
            first.fill("shared-1", quantity="0.3", price="100", event_id="same-fill")
            result = second.fill("shared-1", quantity="0.3", price="100", event_id="same-fill")
            self.assertEqual(result["filled_quantity"], "0.3")
            self.assertEqual(second.state_machine.get("shared-1")["remaining_quantity"], "0.7")

    def test_corrupt_durable_ledger_fails_closed(self):
        import tempfile
        from pathlib import Path
        from central.server import CentralStore

        with tempfile.TemporaryDirectory() as directory:
            store = CentralStore(str(Path(directory) / "execution.sqlite3"))
            store.initialize()
            with store.session() as db:
                db.execute(
                    "INSERT INTO runtime_state(state_key, data, updated_at) VALUES (?, ?, ?) "
                    "ON CONFLICT(state_key) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at",
                    ("test:corrupt", "{not-json", "2026-12-31T00:00:00+00:00"),
                )
            gateway = SimulatedExecutionGateway(store=store, state_key="test:corrupt")
            with self.assertRaises(RuntimeError):
                gateway.state_machine.all_orders()

    def test_concurrent_gateway_submissions_are_atomic_and_idempotent(self):
        import tempfile
        from concurrent.futures import ThreadPoolExecutor
        from pathlib import Path
        from central.server import CentralStore

        with tempfile.TemporaryDirectory() as directory:
            store = CentralStore(str(Path(directory) / "execution.sqlite3"))
            gateways = [
                SimulatedExecutionGateway(store=store, state_key="test:concurrent-submit"),
                SimulatedExecutionGateway(store=store, state_key="test:concurrent-submit"),
            ]
            def submit(gateway):
                return gateway.submit(
                    client_order_id="same-client-order", payload_hash=HASH, quantity="1",
                    dry_run_result=DRY_RUN, kill_switch_active=False,
                )
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(submit, gateways))
            self.assertEqual([item["state"] for item in results], ["acknowledged", "acknowledged"])
            recovered = gateways[0].state_machine.get("same-client-order")
            self.assertEqual(recovered["state"], "acknowledged")
            created = [
                item for item in gateways[0].state_machine.audit_events()
                if item["event"] == "created"
            ]
            self.assertEqual(len(created), 1)

    def test_invalid_transition_does_not_mutate_durable_state(self):
        import tempfile
        from pathlib import Path
        from central.server import CentralStore

        with tempfile.TemporaryDirectory() as directory:
            store = CentralStore(str(Path(directory) / "execution.sqlite3"))
            gateway = SimulatedExecutionGateway(store=store, state_key="test:rollback")
            gateway.submit(client_order_id="rollback-1", payload_hash=HASH, quantity="1",
                           dry_run_result=DRY_RUN, kill_switch_active=False)
            before = gateway.state_machine.get("rollback-1")
            with self.assertRaises(StateTransitionError):
                gateway.state_machine.apply("rollback-1", "fill", quantity="2", price="100",
                                            event_id="overfill")
            after = gateway.state_machine.get("rollback-1")
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
