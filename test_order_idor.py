import tempfile
import unittest
from pathlib import Path

from app import create_app


class OrderOwnershipTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def post(self, url, data=None):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url,
            data={**(data or {}), 'csrf': token},
            follow_redirects=True,
        )

    def account(self, name):
        self.post('/register', {'username': name, 'password': 'password123'})
        return self.post('/login', {'username': name, 'password': 'password123'})

    def test_customer_cannot_read_another_customers_order_by_id(self):
        self.account('alice')
        self.post('/cart', {'product_id': '1', 'quantity': '2'})
        self.post('/checkout')

        owner_response = self.client.get('/orders/1')
        self.assertEqual(owner_response.status_code, 200)
        self.assertIn('复古相机 × 2', owner_response.text)
        self.assertIn('¥398.00', owner_response.text)

        self.post('/logout')
        self.account('bob')
        other_customer_response = self.client.get('/orders/1')

        self.assertFalse(
            '复古相机 × 2' in other_customer_response.text,
            'another customer must not see the order items',
        )
        self.assertFalse(
            '¥398.00' in other_customer_response.text,
            'another customer must not see the order total',
        )


if __name__ == '__main__':
    unittest.main()
