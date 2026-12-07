import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app


class OrderDetailOwnershipTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(self.config)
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

    def test_authenticated_user_cannot_read_another_users_order(self):
        self.account('alice')
        self.post('/cart', {'product_id': '1', 'quantity': '2'})
        with patch.dict(os.environ, {'SHOP_PAYMENT_WEBHOOK': ''}):
            self.post('/checkout')

        owner_response = self.client.get('/orders/1')
        self.assertIn('复古相机 × 2', owner_response.text)

        self.post('/logout')
        self.account('bob')
        attacker_response = self.client.get('/orders/1')

        self.assertNotIn('复古相机 × 2', attacker_response.text)
        self.assertNotIn('¥398.00', attacker_response.text)


if __name__ == '__main__':
    unittest.main()
