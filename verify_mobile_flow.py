import unittest
import os
import app
import tempfile
import sqlite3

class AssetMobileQRTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, app.DATABASE = tempfile.mkstemp()
        app.app.config['TESTING'] = True
        app.app.config['WTF_CSRF_ENABLED'] = False
        app.app.config['UPLOAD_FOLDER'] = 'static/test_qrcode_mobile'
        
        os.makedirs(app.app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        self.client = app.app.test_client()
        
        with app.app.app_context():
            app.init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(app.DATABASE)
        # Clean up test qrcodes
        import shutil
        if os.path.exists(app.app.config['UPLOAD_FOLDER']):
            shutil.rmtree(app.app.config['UPLOAD_FOLDER'])

    def login(self, username, password):
        return self.client.post('/login', data=dict(
            username=username,
            password=password
        ), follow_redirects=True)

    def test_create_asset_points_to_scan_route(self):
        self.login('admin', 'admin123')
        
        # Create asset
        self.client.post('/aset/tambah', data=dict(
            kode_aset='MOB-001',
            nama_aset='Mobile Test Asset',
            jenis_aset='Perangkat Keras (Hardware)',
            spesifikasi='Mobile Spec',
            kondisi='Baik',
            lokasi='Mobile Lab',
            jumlah=1,
            tahun_pengadaan=2024
        ), follow_redirects=True)
        
        # Check DB
        conn = app.get_db_connection()
        aset = conn.execute('SELECT * FROM aset WHERE kode_aset = ?', ('MOB-001',)).fetchone()
        conn.close()
        
        asset_id = aset['id']
        
        # Verify Scan Route is accessible without login
        self.client.get('/logout', follow_redirects=True)
        rv = self.client.get(f'/aset/scan/{asset_id}')
        
        self.assertEqual(rv.status_code, 200)
        self.assertIn(b'Mobile Test Asset', rv.data)
        self.assertIn(b'Mobile Spec', rv.data)
        # Ensure it's using the mobile template (checking for class mobile-card)
        self.assertIn(b'mobile-card', rv.data)
        
        print("Mobile Scan Route verification successful!")

if __name__ == '__main__':
    unittest.main()
