import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def test_public_search_does_not_accept_injected_union_rows(self):
        benign = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('复古相机', benign.text)

        marker = 'injected-marker'
        injection = "' UNION SELECT 999999, 'injected-marker', 'injected-marker', 0 -- "
        response = self.client.get('/', query_string={'q': injection})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            f'<h2>{marker}</h2>' in response.text,
            'public search injected a synthetic product row',
        )


if __name__ == '__main__':
    unittest.main()
