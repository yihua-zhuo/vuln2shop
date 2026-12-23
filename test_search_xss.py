import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchRenderingSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_term_is_rendered_as_text(self):
        marker = 'search-marker'
        response = self.client.get('/', query_string={'q': f'<b>{marker}</b>'})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            f'<p>搜索关键词：<b>{marker}</b></p>',
            response.get_data(as_text=True),
        )


if __name__ == '__main__':
    unittest.main()
