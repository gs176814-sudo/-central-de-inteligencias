import unittest

from ci_test_selection import select_test_files


AVAILABLE = {
    "test_backtesting.py",
    "test_central_store.py",
    "test_central_web.py",
    "test_ci_test_selection.py",
    "test_market_api.py",
    "test_mt5_bridge.py",
    "test_paper_trading.py",
    "test_forecast_workflow.py",
}


class TestImpactSelection(unittest.TestCase):
    def test_changed_unit_module_adds_api_regression_suite(self):
        selected = select_test_files(
            ["central/backtesting.py"], AVAILABLE
        )
        self.assertEqual(
            selected, ["test_backtesting.py", "test_market_api.py"]
        )

    def test_paper_trading_adds_store_and_api_regressions(self):
        selected = select_test_files(
            ["central/paper_trading.py"], AVAILABLE
        )
        self.assertEqual(
            selected,
            ["test_central_store.py", "test_market_api.py", "test_paper_trading.py"],
        )

    def test_dashboard_html_selects_dashboard_contract_tests(self):
        self.assertEqual(
            select_test_files(["central/web/index.html"], AVAILABLE),
            ["test_central_web.py"],
        )

    def test_server_change_requires_full_suite(self):
        self.assertIsNone(select_test_files(["central/server.py"], AVAILABLE))

    def test_known_central_workflow_changes_run_configuration_tests_only(self):
        self.assertEqual(
            select_test_files(
                [".github/workflows/central-tests.yml", "central/backtesting.py"],
                AVAILABLE,
            ),
            ["test_ci_test_selection.py", "test_forecast_workflow.py"],
        )
        self.assertEqual(
            select_test_files([".github/workflows/forecast-evaluation.yml"], AVAILABLE),
            ["test_ci_test_selection.py", "test_forecast_workflow.py"],
        )

    def test_unknown_workflow_or_dependency_change_requires_full_suite(self):
        self.assertIsNone(
            select_test_files([".github/workflows/unknown.yml"], AVAILABLE)
        )
        self.assertIsNone(
            select_test_files(["requirements-central.txt"], AVAILABLE)
        )

    def test_changed_test_module_runs_only_that_module(self):
        self.assertEqual(
            select_test_files(["tests/test_backtesting.py"], AVAILABLE),
            ["test_backtesting.py"],
        )

    def test_test_helper_change_requires_full_suite(self):
        self.assertIsNone(
            select_test_files(["tests/helpers.py"], AVAILABLE)
        )

    def test_unknown_or_unmapped_code_requires_full_suite(self):
        self.assertIsNone(
            select_test_files(["central/new_unmapped_module.py"], AVAILABLE)
        )
        self.assertIsNone(
            select_test_files(["new_root_module.py"], AVAILABLE)
        )

    def test_local_bridge_runs_bridge_and_api_regressions(self):
        self.assertEqual(
            select_test_files(["local/mt5_bridge.py"], AVAILABLE),
            ["test_market_api.py", "test_mt5_bridge.py"],
        )

    def test_documentation_does_not_force_full_suite_for_code_changes(self):
        self.assertEqual(
            select_test_files(
                ["central/backtesting.py", "docs/BACKTESTING.md"],
                AVAILABLE,
            ),
            ["test_backtesting.py", "test_market_api.py"],
        )

    def test_selector_change_runs_its_dedicated_tests(self):
        self.assertEqual(
            select_test_files(["ci_test_selection.py"], AVAILABLE),
            ["test_ci_test_selection.py"],
        )

    def test_dispatch_override_requires_full_suite(self):
        self.assertIsNone(
            select_test_files(["central/backtesting.py"], AVAILABLE, force_full=True)
        )


if __name__ == "__main__":
    unittest.main()
