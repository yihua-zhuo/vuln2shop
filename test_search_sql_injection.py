import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from app import create_app


class ProductTitleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.titles = []

    def handle_starttag(self, tag, attrs):
        if tag == 'h2':
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == 'h2':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.titles.append(data)


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_search_input_cannot_inject_product_rows(self):
        benign = self.client.get('/', query_string={'q': 'no-match-xyz'})
        self.assertEqual(benign.status_code, 200)

        attack = (
            "x%' UNION SELECT 999, 'injected-row-marker', "
            "'injected-description-marker', 0 -- "
        )
        response = self.client.get('/', query_string={'q': attack})
        self.assertEqual(response.status_code, 200)

        titles = ProductTitleParser()
        titles.feed(response.text)
        self.assertNotIn(
            'injected-row-marker', titles.titles,
            'search input must not inject SQL rows',
        )


if __name__ == '__main__':
    unittest.main()
