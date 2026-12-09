import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_term_cannot_broaden_sql_query(self):
        benign = self.client.get('/', query_string={'q': 'no-match-xyz'})
        self.assertIn('没有找到相关商品', benign.text)

        injected = self.client.get('/', query_string={
            'q': "no-match-xyz%' OR 1=1 -- ",
        })

        self.assertEqual(injected.status_code, 200)
        self.assertNotIn('复古相机', injected.text)


if __name__ == '__main__':
    unittest.main()
