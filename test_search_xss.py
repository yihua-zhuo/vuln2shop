import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def test_search_term_is_not_rendered_as_html(self):
        response = self.client.get('/', query_string={'q': '<b>marker</b>'})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            '<b>marker</b>',
            response.get_data(as_text=True),
            'attacker HTML was rendered as markup',
        )


if __name__ == '__main__':
    unittest.main()
