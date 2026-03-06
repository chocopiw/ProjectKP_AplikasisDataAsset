import unittest
import os
import app
import tempfile
import sqlite3

class QRManagementTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, app.DATABASE = tempfile.mkstemp()
        app.app.config['TESTING'] = True
        app.app.config['WTF_CSRF_ENABLED'] = False
        app.app.config['UPLOAD_FOLDER'] = 'static/test_qrcode_mgmt'
        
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

    def test_qr_management_page_stats(self):
        self.login('admin', 'admin123')
        
        # Add 2 assets
        self.client.post('/aset/tambah', data=dict(
            kode_aset='QR-TEST-01', nama_aset='Asset 1', jenis_aset='HW', spesifikasi='-', kondisi='Baik', lokasi='Lab', jumlah=1, tahun_pengadaan=2024
        ), follow_redirects=True)
        
        # Manually remove QR file for the first one to simulate "Missing"
        # Wait, the add logic creates it. Let's find it and delete it.
        conn = app.get_db_connection()
        aset1 = conn.execute('SELECT * FROM aset WHERE kode_aset = ?', ('QR-TEST-01',)).fetchone()
        conn.close()
        
        qr_path = os.path.join(app.app.config['UPLOAD_FOLDER'], aset1['qr_code'])
        if os.path.exists(qr_path):
            os.remove(qr_path)
            
        # Add another asset (Ready)
        self.client.post('/aset/tambah', data=dict(
            kode_aset='QR-TEST-02', nama_aset='Asset 2', jenis_aset='HW', spesifikasi='-', kondisi='Baik', lokasi='Lab', jumlah=1, tahun_pengadaan=2024
        ), follow_redirects=True)
        
        # Access QR Management Page
        rv = self.client.get('/qr-management')
        self.assertEqual(rv.status_code, 200)
        
        # Check Stats in HTML (simple string check)
        # Total should be 2, Missing 1, Ready 1 (ignoring default admin user, wait, assets logic only counts assets table)
        # We need to check if the template received correct counts context or rendered them
        # Let's check for "MISSING QR" text in response
        self.assertIn(b'MISSING QR', rv.data)
        self.assertIn(b'Asset 1', rv.data)
        self.assertIn(b'Asset 2', rv.data)
        
        # Test Generate Single QR route
        aset1_id = aset1['id']
        rv_gen = self.client.get(f'/qr/generate/{aset1_id}', follow_redirects=True)
        self.assertIn(b'QR Code berhasil digenerate ulang!', rv_gen.data)
        
        # Verify file is back (or recreated)
        # Note: filename might change if logic appends unique string, but logic uses same name pattern 'qr_{id}.png'
        # Check if file exists now
        self.assertTrue(os.path.exists(qr_path))
        print("QR Management Page & Generation Logic Verified!")

if __name__ == '__main__':
    unittest.main()
