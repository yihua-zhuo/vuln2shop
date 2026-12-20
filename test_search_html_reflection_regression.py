"""Untrusted storefront search text must not create HTML elements."""

from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest

from app import create_app


class ElementCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.tags.append(tag)


class SearchHtmlReflectionRegressionTest(unittest.TestCase):
    def test_search_term_is_not_interpreted_as_html(self):
        with tempfile.TemporaryDirectory() as directory:
            app = create_app({
                'TESTING': True,
                'DATABASE': str(Path(directory) / 'shop.db'),
            })
            with app.test_client() as client:
                ordinary = client.get('/', query_string={'q': '咖啡'})
                self.assertEqual(ordinary.status_code, 200)
                self.assertIn('咖啡豆', ordinary.get_data(as_text=True))

                # A custom marker element detects HTML interpretation without
                # scripts, handlers, resource loads, or external side effects.
                response = client.get(
                    '/', query_string={'q': '<x-search-regression-marker>'}
                )
                self.assertIn(response.status_code, (200, 400, 422))
                document = ElementCollector()
                document.feed(response.get_data(as_text=True))
                self.assertNotIn(
                    'x-search-regression-marker',
                    document.tags,
                    'Search input was interpreted as an HTML element',
                )


if __name__ == '__main__':
    unittest.main()
