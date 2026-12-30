import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from central.economic_calendar import (
    CalendarDataError, classify_bls_impact, fetch_economic_calendar,
    official_policy_events, parse_ics_calendar,
)


class EconomicCalendarTests(unittest.TestCase):
    def test_parses_ics_with_timezone_and_folded_lines(self):
        payload = (
            "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\n"
            "UID:test-1\r\nDTSTART;TZID=America/New_York:20270113T083000\r\n"
            "SUMMARY:Consumer Price Index\\, release\r\n"
            " continued\r\nURL:https://www.bls.gov/test\r\n"
            "END:VEVENT\r\nEND:VCALENDAR\r\n"
        ).encode()
        events = parse_ics_calendar(payload)
        self.assertEqual(len(events), 1)
        self.assertIn("Consumer Price Index, releasecontinued", events[0]["title"])
        self.assertEqual(events[0]["impact"], "high")
        self.assertEqual(events[0]["source_timezone"], "America/New_York")
        self.assertEqual(events[0]["starts_at"], "2027-01-13T13:30:00+00:00")

    def test_parses_all_day_event(self):
        payload = b"BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART;VALUE=DATE:20270101\nSUMMARY:Holiday\nEND:VEVENT\nEND:VCALENDAR"
        event = parse_ics_calendar(payload)[0]
        self.assertTrue(event["all_day"])
        self.assertEqual(event["starts_at"], "2027-01-01T05:00:00+00:00")
        self.assertEqual(event["source_timezone"], "America/New_York")

    def test_rejects_oversized_or_invalid_payload(self):
        with self.assertRaises(CalendarDataError):
            parse_ics_calendar(b"x" * 3_000_001)
        with self.assertRaises(CalendarDataError):
            parse_ics_calendar(b"\xff")

    def test_impact_heuristic_is_explicit(self):
        self.assertEqual(classify_bls_impact("Consumer Price Index"), "high")
        self.assertEqual(classify_bls_impact("Productivity and Costs"), "medium")
        self.assertEqual(classify_bls_impact("Regional wage data"), "low")

    def test_policy_meetings_and_strategy_events_match_official_schedule(self):
        events = official_policy_events()
        meetings = [x for x in events if x["id"].endswith("-meeting")]
        fed_decisions = [x for x in events if x["id"].startswith("fed-fomc-") and x["id"].endswith("-decision")]
        self.assertTrue(all(x["all_day"] for x in meetings))
        self.assertEqual(len(fed_decisions), 7)
        self.assertTrue(all(not x["all_day"] for x in fed_decisions))
        self.assertFalse(any(x["id"] == "fed-fomc-2027-10-decision" for x in events))
        strategy = next(x for x in events if x["id"] == "fed-fomc-2027-10-strategy")
        self.assertTrue(strategy["all_day"])
        self.assertIn("não há decisão", strategy["note"])
        self.assertTrue(any(x["id"] == "fed-fomc-2027-11-decision" for x in events))

    def test_policy_events_have_sources_and_ids(self):
        events = official_policy_events()
        self.assertTrue(events)
        self.assertEqual(len(events), len({item["id"] for item in events}))
        self.assertTrue(all(item["url"].startswith("https://") for item in events))
        fed_decision = next(x for x in events if x["id"] == "fed-fomc-2027-01-decision")
        self.assertEqual(fed_decision["starts_at"], "2027-01-27T19:00:00+00:00")

    @patch("central.economic_calendar.fetch_bls_events")
    def test_calendar_filters_horizon_and_keeps_partial_sources(self, mocked):
        mocked.return_value = {"source": "BLS", "status": "unavailable", "events": [],
                               "source_url": "https://www.bls.gov/schedule/news_release/bls.ics",
                               "error": "offline"}
        result = fetch_economic_calendar(
            days=45, now=datetime(2027, 1, 1, tzinfo=timezone.utc)
        )
        self.assertTrue(all(datetime.fromisoformat(x["starts_at"]) <
                            datetime(2027, 2, 15, tzinfo=timezone.utc)
                            for x in result["events"]))
        self.assertEqual(result["sources"][2]["status"], "unavailable")
        self.assertEqual(result["sources"][0]["status"], "available")

    def test_rejects_naive_now(self):
        with self.assertRaises(ValueError):
            fetch_economic_calendar(now=datetime(2027, 1, 1))


if __name__ == "__main__":
    unittest.main()
