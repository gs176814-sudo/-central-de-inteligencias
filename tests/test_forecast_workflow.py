from pathlib import Path
import unittest


class ForecastWorkflowConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.workflow = (
            Path(__file__).resolve().parents[1]
            / ".github" / "workflows" / "forecast-evaluation.yml"
        ).read_text(encoding="utf-8")
        self.ci_workflow = (
            Path(__file__).resolve().parents[1]
            / ".github" / "workflows" / "central-tests.yml"
        ).read_text(encoding="utf-8")

    def test_schedule_and_manual_dispatch_are_enabled(self):
        self.assertIn('cron: "*/15 * * * *"', self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)

    def test_secret_is_checked_without_printing_its_value(self):
        self.assertIn("secrets.CENTRAL_CEO_TOKEN", self.workflow)
        self.assertIn("CENTRAL_CEO_TOKEN", self.workflow)
        self.assertIn("${#CENTRAL_CEO_TOKEN}", self.workflow)
        self.assertIn("at least 32 characters", self.workflow)
        self.assertNotIn('echo "$CENTRAL_CEO_TOKEN"', self.workflow)

    def test_missing_secret_skips_request_and_explains_configuration(self):
        self.assertIn("steps.token.outputs.configured == 'true'", self.workflow)
        self.assertIn("No API request was sent.", self.workflow)
        self.assertIn("CENTRAL_API_TOKEN", self.workflow)

    def test_request_is_bounded_and_uses_bearer_auth(self):
        self.assertIn("--retry 3", self.workflow)
        self.assertIn("--max-time 120", self.workflow)
        self.assertIn('Authorization: Bearer ${CENTRAL_CEO_TOKEN}', self.workflow)
        self.assertIn("/api/market/forecasts/evaluate?limit=3", self.workflow)

    def test_chromium_e2e_only_runs_for_web_or_e2e_changes(self):
        self.assertIn("Detect changes that affect the web interface", self.ci_workflow)
        self.assertIn("central/web/", self.ci_workflow)
        self.assertIn("tests/e2e/", self.ci_workflow)
        self.assertIn("tests/test_.*web.*\\.py", self.ci_workflow)
        self.assertIn("Skipping Chromium E2E", self.ci_workflow)
        self.assertIn("steps.web-changes.outputs.web == 'true'", self.ci_workflow)

    def test_zero_checked_is_reported_as_no_matured_not_completed(self):
        self.assertIn('processing_status = "no_matured_forecasts" if not errors else "blocked_or_partial"', self.workflow)
        self.assertIn('result["processing_status"] = processing_status', self.workflow)
        self.assertIn("processing_status:** {processing_status}", self.workflow)

    def test_nonzero_checked_distinguishes_errors_from_clean_evaluation(self):
        self.assertIn('processing_status = "evaluated_with_errors" if errors else "evaluated"', self.workflow)

    def test_result_checks_persistence_and_never_enables_execution(self):
        self.assertIn('result.get("cursor_persisted") is not True', self.workflow)
        self.assertIn('result.get("execution") != "disabled"', self.workflow)
        self.assertIn("forecast-evaluation.json", self.workflow)
        self.assertIn("actions/upload-artifact@v4", self.workflow)


if __name__ == "__main__":
    unittest.main()
