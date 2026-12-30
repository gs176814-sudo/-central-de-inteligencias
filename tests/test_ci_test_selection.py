import unittest

from ci_test_selection import select_test_files


AVAILABLE = {
    "test_backtesting.py",
    "test_central_store.py",
    "test_central_web.py",
    "test_market_api.py",
    "test_mt5_bridge.py",
    "test_paper_trading.py",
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

    def test_workflow_or_dependency_change_requires_full_suite(self):
        self.assertIsNone(
            select_test_files(
                [".github/workflows/central-tests.yml", "central/backtesting.py"],
                AVAILABLE,
            )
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

    def test_mixed_known_markdown_docs_and_code_selects_affected_modules(self):
        self.assertEqual(
            select_test_files(
                ["docs/BACKTESTING.md", "README.md", "central/backtesting.py"],
                AVAILABLE,
            ),
            ["test_backtesting.py", "test_market_api.py"],
        )
        self.assertEqual(
            select_test_files(
                ["ROADMAP.md", "central/web/index.html"],
                AVAILABLE,
            ),
            ["test_central_web.py"],
        )

    def test_documentation_only_does_not_select_a_partial_test_set(self):
        self.assertIsNone(
            select_test_files(["docs/BACKTESTING.md", "README.md"], AVAILABLE)
        )

    def test_unrecognized_documentation_asset_fails_safe_to_full_suite(self):
        self.assertIsNone(
            select_test_files(["docs/provider-layout.yaml", "central/backtesting.py"], AVAILABLE)
        )

    def test_dispatch_override_requires_full_suite(self):
        self.assertIsNone(
            select_test_files(["central/backtesting.py"], AVAILABLE, force_full=True)
        )


if __name__ == "__main__":
    unittest.main()
