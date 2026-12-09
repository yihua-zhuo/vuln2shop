import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_search_input_cannot_add_rows_to_product_results(self):
        description_marker = 'description_marker_from_union_row'
        query = (
            "' UNION SELECT 999, 'name_marker', "
            f"'{description_marker}', 0 -- "
        )

        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(f'<p>{description_marker}</p>', response.text)


if __name__ == '__main__':
    unittest.main()
