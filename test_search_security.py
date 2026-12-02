import secrets
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from app import create_app


class SearchMarkupParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.executable_marker = False

    def handle_starttag(self, tag, attrs):
        if tag == 'svg' and ('onload', 'alert(179621)') in attrs:
            self.executable_marker = True

    handle_startendtag = handle_starttag


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({'TESTING': True, 'SECRET_KEY': secrets.token_hex(32),
                               'DATABASE': str(Path(self.tmp.name) / 'shop.db')})
        self.client = self.app.test_client()

    def test_search_summary_treats_markup_as_text(self):
        query = '<svg onload="alert(179621)"></svg>'
        response = self.client.get('/', query_string={'q': query})
        parser = SearchMarkupParser()
        parser.feed(response.text)
        self.assertFalse(parser.executable_marker,
                         'Search markup must not be rendered as HTML')


if __name__ == '__main__':
    unittest.main()
