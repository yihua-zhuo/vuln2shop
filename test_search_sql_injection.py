import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(16),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_does_not_render_rows_injected_into_product_query(self):
        marker = 'injected_product_marker'
        attack_input = (
            "%' UNION SELECT 999, 'injected_product_marker', "
            "'marker description', 0 -- "
        )

        response = self.client.get('/', query_string={'q': attack_input})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            marker,
            response.text,
            'search results contain a row injected through the search query',
        )


if __name__ == '__main__':
    unittest.main()
