import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchOutputSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def test_search_term_is_escaped_in_html(self):
        benign_response = self.client.get('/', query_string={'q': 'marker'})
        self.assertIn('搜索关键词：marker', benign_response.text)

        response = self.client.get('/', query_string={'q': '<b>marker</b>'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('搜索关键词：&lt;b&gt;marker&lt;/b&gt;', response.text)


if __name__ == '__main__':
    unittest.main()
