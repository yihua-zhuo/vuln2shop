import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSQLInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_input_cannot_add_product_rows(self):
        attack_input = (
            "%' UNION SELECT 999, 'SQLI_TEST_PRODUCT', "
            "'injected marker', 0 --"
        )

        response = self.client.get('/', query_string={'q': attack_input})

        marker_heading = '<h2>SQLI_TEST_PRODUCT</h2>'
        self.assertFalse(
            marker_heading in response.text,
            'SQL injection marker appeared as a product',
        )


if __name__ == '__main__':
    unittest.main()
