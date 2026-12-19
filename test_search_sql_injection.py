import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def test_search_term_cannot_return_unrelated_products(self):
        injected = self.client.get(
            '/', query_string={'q': "no-match-xyz' OR 1=1 -- "}
        )
        self.assertNotIn(
            '复古相机',
            injected.text,
        )


if __name__ == '__main__':
    unittest.main()
