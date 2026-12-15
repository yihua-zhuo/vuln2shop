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

    def test_search_term_cannot_change_the_sql_condition(self):
        response = self.client.get('/', query_string={'q': "' OR 1=1 --"})

        self.assertNotIn(
            '复古相机', response.text,
            'search input changed the SQL condition and exposed unrelated products',
        )


if __name__ == '__main__':
    unittest.main()
