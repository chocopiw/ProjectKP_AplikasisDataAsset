import unittest
from app import app, init_db

class AuthTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        with app.app_context():
            init_db()

    def login(self, username, password):
        return self.app.post('/login', data=dict(
            username=username,
            password=password
        ), follow_redirects=True)

    def logout(self):
        return self.app.get('/logout', follow_redirects=True)

    def test_login_logout(self):
        # Login with correct credentials
        rv = self.login('admin', 'admin123')
        self.assertIn(b'Logout', rv.data) # Check if Logout link is present (means logged in)
        
        # Logout
        rv = self.logout()
        self.assertIn(b'Login Admin', rv.data) # Check if back on login page

        # Login with incorrect credentials
        rv = self.login('admin', 'default')
        self.assertIn(b'Password salah.', rv.data)

        rv = self.login('wronguser', 'admin123')
        self.assertIn(b'Username salah.', rv.data)

    def test_login_required(self):
        # Access protected route without login
        rv = self.app.get('/aset', follow_redirects=True)
        self.assertIn(b'Login Admin', rv.data) # Should redirect to login

        # Access protected route with login
        self.login('admin', 'admin123')
        rv = self.app.get('/aset')
        self.assertEqual(rv.status_code, 200) # Should be OK

if __name__ == '__main__':
    unittest.main()
