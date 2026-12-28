import unittest
from datetime import datetime, timezone

from central.server import _manual_snapshot_fresh, parse_manual_market_csv


def make_csv(delimiter=",", decimal="."):
    now = int(datetime.now(timezone.utc).timestamp())
    floor = now // 3600 * 3600
    start = floor - 60 * 3600
    headers = ["time", "open", "high", "low", "close", "volume"]
    lines = [delimiter.join(headers)]
    for index in range(60):
        timestamp = start + index * 3600
        values = [str(timestamp), "1.1000", "1.1010", "1.0990", "1.1005", "120"]
        if decimal == ",":
            values = [value.replace(".", ",") if i in (1, 2, 3, 4, 5) else value
                      for i, value in enumerate(values)]
        lines.append(delimiter.join(values))
    return "\n".join(lines)


class ManualMarketDataTests(unittest.TestCase):
    def test_parses_fresh_iq_option_csv(self):
        data = parse_manual_market_csv({
            "venue": "IQ Option", "symbol": "EURUSD-OTC",
            "timeframe": "1h", "csv_text": make_csv(),
        })
        self.assertEqual(data["source"], "Manual CSV: IQ Option")
        self.assertEqual(data["symbol"], "EURUSD-OTC")
        self.assertEqual(len(data["rates"]), 60)
        self.assertTrue(_manual_snapshot_fresh(data))

    def test_parses_semicolon_csv_with_decimal_comma(self):
        data = parse_manual_market_csv({
            "venue": "Quotex", "symbol": "EURUSD_otc",
            "timeframe": "1h", "csv_text": make_csv(";", ","),
        })
        self.assertEqual(data["venue"], "Quotex")
        self.assertAlmostEqual(data["rates"][0]["open"], 1.1)
        self.assertEqual(data["symbol"], "EURUSD_OTC")

    def test_rejects_bad_ohlc_and_unsupported_columns(self):
        invalid = make_csv().replace("1.1010", "1.0500", 1)
        with self.assertRaises(ValueError):
            parse_manual_market_csv({
                "venue": "Quotex", "symbol": "EURUSD_otc",
                "timeframe": "1h", "csv_text": invalid,
            })
        with self.assertRaisesRegex(ValueError, "colunas não suportadas"):
            parse_manual_market_csv({
                "venue": "Quotex", "symbol": "EURUSD_otc",
                "timeframe": "1h",
                "csv_text": make_csv().replace("time,open", "time,account_balance,open", 1),
            })

    def test_rejects_candle_spacing_that_does_not_match_timeframe(self):
        lines = make_csv().splitlines()
        parts = lines[2].split(",")
        parts[0] = str(int(parts[0]) + 1800)
        lines[2] = ",".join(parts)
        with self.assertRaisesRegex(ValueError, "timestamps fora de ordem"):
            parse_manual_market_csv({
                "venue": "Other", "symbol": "EURUSD",
                "timeframe": "1h", "csv_text": "\n".join(lines),
            })

    def test_rejects_malformed_quoted_csv(self):
        malformed = make_csv().replace("1.1000", '"1.1000', 1)
        with self.assertRaisesRegex(ValueError, "CSV malformado"):
            parse_manual_market_csv({
                "venue": "Other", "symbol": "EURUSD",
                "timeframe": "1h", "csv_text": malformed,
            })

    def test_rejects_too_few_rows_and_invalid_timestamp_timezone(self):
        short = "\n".join(make_csv().splitlines()[:20])
        with self.assertRaisesRegex(ValueError, "pelo menos 60"):
            parse_manual_market_csv({
                "venue": "Other", "symbol": "EURUSD",
                "timeframe": "1h", "csv_text": short,
            })
        no_timezone = make_csv().replace(
            str(int(datetime.now(timezone.utc).timestamp()) // 3600 * 3600 - 60 * 3600),
            "2026-12-28T18:00:00", 1
        )
        with self.assertRaises(ValueError):
            parse_manual_market_csv({
                "venue": "Other", "symbol": "EURUSD",
                "timeframe": "1h", "csv_text": no_timezone,
            })

    def test_marks_historical_manual_snapshot_stale(self):
        data = parse_manual_market_csv({
            "venue": "Other", "symbol": "EURUSD",
            "timeframe": "1h", "csv_text": make_csv(),
        })
        data["rates"][-1]["time"] -= 24 * 3600
        self.assertFalse(_manual_snapshot_fresh(data))


if __name__ == "__main__":
    unittest.main()
