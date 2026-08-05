import importlib.util
from pathlib import Path
import sys
import unittest


PARSER_PATH = Path(__file__).parents[1] / "trendradar" / "crawler" / "rss" / "parser.py"
SPEC = importlib.util.spec_from_file_location("trendradar_rss_parser_test", PARSER_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)
RSSParser = MODULE.RSSParser


class SohuMediaParserTests(unittest.TestCase):
    def test_extracts_and_deduplicates_public_articles(self):
        content = """
        <script>window.blockRenderData = {
          "page": {"list": [
            {"id": 123, "title": "财经标题", "url": "//m.sohu.com/a/123_100145014",
             "postTime": 1785482339000, "brief": "摘要", "authorName": "搜狐号财经"},
            {"id": 123, "title": "财经标题", "url": "//m.sohu.com/a/123_100145014",
             "postTime": 1785482339000}
          ]}
        };</script>
        """
        items = RSSParser().parse_sohu_media(content, "https://m.sohu.com/media/100145014")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "财经标题")
        self.assertEqual(items[0].url, "https://m.sohu.com/a/123_100145014")
        self.assertEqual(items[0].guid, "123")
        self.assertEqual(items[0].author, "搜狐号财经")
        self.assertTrue(items[0].published_at.startswith("2026-"))


if __name__ == "__main__":
    unittest.main()
