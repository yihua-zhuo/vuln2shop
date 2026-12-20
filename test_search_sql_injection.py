import tempfile
import unittest
from pathlib import Path

from app import create_app


class ProductSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_does_not_render_rows_from_injected_union(self):
        benign = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('复古相机', benign.text)

        marker = 'search-result-marker'
        attack = "' UNION SELECT 999, 'search-result-marker', 'synthetic-description', 0 -- "
        response = self.client.get('/', query_string={'q': attack})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            f'<h2>{marker}</h2>' in response.text,
            'SQL injection marker was rendered as a product',
        )


if __name__ == '__main__':
    unittest.main()
