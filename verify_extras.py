import unittest
import os
import app
import tempfile
import sqlite3
from werkzeug.security import check_password_hash

class ExtrasTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, app.DATABASE = tempfile.mkstemp()
        app.app.config['TESTING'] = True
        app.app.config['WTF_CSRF_ENABLED'] = False
        app.app.config['UPLOAD_FOLDER'] = 'static/test_extras'
        os.makedirs(app.app.config['UPLOAD_FOLDER'], exist_ok=True)
        self.client = app.app.test_client()
        with app.app.app_context():
            app.init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(app.DATABASE)

    def login(self, username, password):
        return self.client.post('/login', data=dict(username=username, password=password), follow_redirects=True)

    def test_reports_access(self):
        self.login('admin', 'admin123')
        rv = self.client.get('/reports')
        self.assertEqual(rv.status_code, 200)
        self.assertIn(b'Laporan Aset', rv.data)
        print("Reports Page Verified!")

    def test_change_password(self):
        self.login('admin', 'admin123')
        
        # Change Password
        rv = self.client.post('/settings', data=dict(
            current_password='admin123',
            new_password='newpassword123',
            confirm_password='newpassword123'
        ), follow_redirects=True)
        
        self.assertIn(b'Password berhasil diubah', rv.data)
        
        # Logout
        self.client.get('/logout')
        
        # Try login with old pass (fail)
        rv_fail = self.login('admin', 'admin123')
        self.assertIn(b'Username atau Password salah', rv_fail.data)
        
        # Try login with new pass (success)
        rv_success = self.login('admin', 'newpassword123')
        self.assertIn(b'dashboard', rv_success.data)
        print("Change Password Flow Verified!")

if __name__ == '__main__':
    unittest.main()
