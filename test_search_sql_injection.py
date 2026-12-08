import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_search_term_cannot_expand_sql_results(self):
        response = self.client.get('/', query_string={'q': "%' OR 1=1 OR name LIKE '%"})

        self.assertIn(
            '没有找到相关商品',
            response.get_data(as_text=True),
            'SQL search input changed the query result',
        )


if __name__ == '__main__':
    unittest.main()
