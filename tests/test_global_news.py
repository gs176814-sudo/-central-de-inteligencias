import unittest

from central.global_news import parse_feed, fetch_global_central_bank_news


class GlobalNewsTests(unittest.TestCase):
    def test_parses_rss_items(self):
        xml = b'''<?xml version="1.0"?><rss><channel><item><title>Policy update</title><link>https://example.org/a</link><pubDate>Mon, 01 Jan 2026 12:00:00 GMT</pubDate><description>Official &amp; public update</description></item></channel></rss>'''
        items = parse_feed(xml, "Test", "https://example.org/feed")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Policy update")
        self.assertEqual(items[0]["summary"], "Official & public update")

    def test_parses_atom_items(self):
        xml = b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>ECB update</title><link href="https://example.org/entry"/><updated>2026-01-01T12:00:00Z</updated><summary>Text</summary></entry></feed>'''
        items = parse_feed(xml, "ECB", "https://example.org/feed")
        self.assertEqual(items[0]["url"], "https://example.org/entry")

    def test_rejects_oversized_feed(self):
        from central.global_news import NewsFeedError, MAX_BYTES
        with self.assertRaises(NewsFeedError):
            parse_feed(b"x" * (MAX_BYTES + 1), "Test", "https://example.org")

    def test_global_reader_returns_partial_sources(self):
        from unittest.mock import patch
        with patch("central.global_news._fetch_one", side_effect=[
            {"source": "Fed", "status": "available", "items": [{"title": "A"}]},
            {"source": "ECB", "status": "unavailable", "items": [], "error": "offline"},
            {"source": "BCB", "status": "available", "items": [{"title": "Ata"}]},
        ]):
            result = fetch_global_central_bank_news()
        self.assertEqual(result["available_sources"], 2)
        self.assertEqual(len(result["items"]), 2)
        self.assertIn("observed_at", result)
        self.assertEqual(len(result["sources"]), 3)


if __name__ == "__main__":
    unittest.main()
