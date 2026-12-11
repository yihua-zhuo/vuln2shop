import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app = create_app({'DATABASE': str(Path(self.tmp.name) / 'shop.db')})
        self.client = app.test_client()

    def test_search_input_cannot_add_a_synthetic_product_row(self):
        query = "x%' UNION SELECT 999, 'SQLI_MARKER', 'synthetic marker', 0 -- "
        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            '<h2>SQLI_MARKER</h2>' in response.text,
            'search input must not add a synthetic product row',
        )


if __name__ == '__main__':
    unittest.main()
