import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from app import create_app


class ElementCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({'TESTING': True,
                               'DATABASE': str(Path(self.tmp.name) / 'shop.db')})
        self.client = self.app.test_client()

    def test_search_term_does_not_create_html_element(self):
        response = self.client.get('/', query_string={'q': '<x-marker>'})
        parser = ElementCollector()
        parser.feed(response.text)
        self.assertNotIn('x-marker', parser.tags,
                         'Search term must not create an HTML element')


if __name__ == '__main__':
    unittest.main()
