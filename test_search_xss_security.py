import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def test_search_query_is_rendered_as_text(self):
        query = '<b>marker</b>'

        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(f'搜索关键词：{query}', response.text)
        self.assertIn('搜索关键词：&lt;b&gt;marker&lt;/b&gt;', response.text)


if __name__ == '__main__':
    unittest.main()
