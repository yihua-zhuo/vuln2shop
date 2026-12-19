import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def test_search_cannot_add_a_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app({'TESTING': True, 'DATABASE': str(Path(tmp) / 'shop.db')})
            client = app.test_client()
            self.assertIn('复古相机', client.get('/', query_string={'q': '相机'}).text)
            term = "xyz' UNION SELECT 0,'search'||'marker','',0 --"
            response = client.get('/', query_string={'q': term})
            self.assertNotIn('searchmarker', response.text, 'Search added a synthetic row')
