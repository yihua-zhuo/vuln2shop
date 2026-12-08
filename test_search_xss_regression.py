import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssRegressionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_query_is_rendered_as_text(self):
        benign = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('搜索关键词：咖啡', benign.text)

        marker = '<b>x</b>'
        response = self.client.get('/', query_string={'q': marker})
        self.assertEqual(response.status_code, 200)
        self.assertIn('搜索关键词：&lt;b&gt;x&lt;/b&gt;', response.text)


if __name__ == '__main__':
    unittest.main()
