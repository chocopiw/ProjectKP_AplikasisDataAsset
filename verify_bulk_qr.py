import unittest
import os
import app
import tempfile
import time

class BulkRefeshTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, app.DATABASE = tempfile.mkstemp()
        app.app.config['TESTING'] = True
        app.app.config['WTF_CSRF_ENABLED'] = False
        app.app.config['UPLOAD_FOLDER'] = 'static/test_bulk_qr'
        os.makedirs(app.app.config['UPLOAD_FOLDER'], exist_ok=True)
        self.client = app.app.test_client()
        with app.app.app_context():
            app.init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(app.DATABASE)

    def login(self, username, password):
        return self.client.post('/login', data=dict(username=username, password=password), follow_redirects=True)

    def test_bulk_regenerate(self):
        self.login('admin', 'admin123')
        
        # Add Asset
        self.client.post('/aset/tambah', data=dict(
            kode_aset='BULK-01', nama_aset='Bulk Asset', jenis_aset='HW', spesifikasi='-', kondisi='Baik', lokasi='Lab', jumlah=1, tahun_pengadaan=2024
        ), follow_redirects=True)
        
        # Get file path
        conn = app.get_db_connection()
        asset = conn.execute('SELECT * FROM aset WHERE kode_aset = ?', ('BULK-01',)).fetchone()
        conn.close()
        
        qr_path = os.path.join(app.app.config['UPLOAD_FOLDER'], asset['qr_code'])
        self.assertTrue(os.path.exists(qr_path))
        
        # Get mod time
        initial_mtime = os.path.getmtime(qr_path)
        
        # Sleep briefly to ensure mtime changes
        time.sleep(1.1)
        
        # Trigger Bulk Regenerate
        rv = self.client.get('/qr/regenerate_all', follow_redirects=True)
        self.assertIn(b'Berhasil memperbarui', rv.data)
        
        # Check if file modified
        new_mtime = os.path.getmtime(qr_path)
        self.assertNotEqual(initial_mtime, new_mtime)
        print("Bulk Regenerate Verified: File updated!")

if __name__ == '__main__':
    unittest.main()
