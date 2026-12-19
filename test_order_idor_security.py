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
        self.client = create_app(config).test_client()

    def post(self, url, data=None):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url, data={**(data or {}), 'csrf': token}, follow_redirects=True
        )

    def account(self, name):
        self.post('/register', {'username': name, 'password': 'password123'})
        return self.post('/login', {'username': name, 'password': 'password123'})

    def test_customer_cannot_read_another_customers_order(self):
        self.account('alice')
        self.post('/cart', {'product_id': '1', 'quantity': '2'})
        self.post('/checkout')
        self.post('/logout')

        self.account('bob')
        self.assertIn('暂无订单', self.client.get('/orders').text)

        response = self.client.get('/orders/1')

        self.assertNotIn(
            '复古相机 × 2',
            response.text,
            'another customer can read this order',
        )


if __name__ == '__main__':
    unittest.main()
