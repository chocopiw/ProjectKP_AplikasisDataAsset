import unittest
import os
import app
import tempfile
import sqlite3

class AssetQRTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, app.DATABASE = tempfile.mkstemp()
        app.app.config['TESTING'] = True
        app.app.config['WTF_CSRF_ENABLED'] = False
        app.app.config['UPLOAD_FOLDER'] = 'static/test_qrcode'
        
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

    def test_create_asset_generates_qr(self):
        self.login('admin', 'admin123')
        
        rv = self.client.post('/aset/tambah', data=dict(
            kode_aset='TEST-QR-001',
            nama_aset='Test Asset QR',
            jenis_aset='Perangkat Keras (Hardware)',
            spesifikasi='Spec Test',
            kondisi='Baik',
            lokasi='Lab Test',
            jumlah=1,
            tahun_pengadaan=2024
        ), follow_redirects=True)
        
        self.assertIn(b'Data aset berhasil ditambahkan', rv.data)
        
        # Check DB for QR path
        conn = app.get_db_connection()
        aset = conn.execute('SELECT * FROM aset WHERE kode_aset = ?', ('TEST-QR-001',)).fetchone()
        conn.close()
        
        self.assertIsNotNone(aset)
        self.assertIsNotNone(aset['qr_code'])
        print(f"\nQR Filename in DB: {aset['qr_code']}")
        
        # Check if file exists
        qr_path = os.path.join(app.app.config['UPLOAD_FOLDER'], aset['qr_code'])
        self.assertTrue(os.path.exists(qr_path), f"QR file not found at {qr_path}")
        print("QR Code file successfully generated!")

if __name__ == '__main__':
    unittest.main()
