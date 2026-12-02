import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from app import create_app


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)

    def handle_data(self, data):
        self.text.append(data)


class SearchXssSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({'TESTING': True,
                               'DATABASE': str(Path(self.tmp.name) / 'shop.db')})
        self.client = self.app.test_client()

    def test_search_query_is_text_not_markup(self):
        query = '<b>x</b>'
        response = self.client.get('/', query_string={'q': query})
        page = PageParser()
        page.feed(response.text)
        self.assertNotIn('b', page.tags, 'Search query was rendered as HTML')
        self.assertEqual(response.status_code, 200)
        self.assertIn(f'搜索关键词：{query}', ''.join(page.text))


if __name__ == '__main__':
    unittest.main()
