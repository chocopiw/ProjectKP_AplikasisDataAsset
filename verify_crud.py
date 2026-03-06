import unittest
from app import app, init_db, get_db_connection

class CrudTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        with app.app_context():
            init_db()
            # Ensure DB is clean
            conn = get_db_connection()
            conn.execute('DELETE FROM aset')
            conn.commit()
            conn.close()
        
        # Verify Login
        rv = self.login('admin', 'admin123')
        if b'Logout' not in rv.data:
            print("LOGIN FAILED IN SETUP")
            raise Exception("Login failed")

    def tearDown(self):
        conn = get_db_connection()
        conn.execute('DELETE FROM aset')
        conn.commit()
        conn.close()

    def login(self, username, password):
        return self.app.post('/login', data=dict(
            username=username,
            password=password
        ), follow_redirects=True)

    def test_crud_flow(self):
        print("Testing Add Asset...")
        # 1. Add Asset
        rv = self.app.post('/aset/tambah', data=dict(
            kode_aset='A001',
            nama_aset='Laptop Dell',
            jenis_aset='Elektronik',
            kondisi='Baik',
            lokasi='Lab 1',
            jumlah='10',
            tahun_pengadaan='2023'
        ), follow_redirects=True)
        
        if b'Aset berhasil ditambahkan' not in rv.data:
            print(f"ADD FAILED. Status: {rv.status_code}")
            # print(rv.data)
        
        self.assertIn(b'Aset berhasil ditambahkan', rv.data)
        self.assertIn(b'Laptop Dell', rv.data)

        # 2. Verify in List
        rv = self.app.get('/aset')
        self.assertIn(b'A001', rv.data)

        # Get ID
        conn = get_db_connection()
        aset = conn.execute('SELECT id FROM aset WHERE kode_aset = ?', ('A001',)).fetchone()
        conn.close()
        
        if aset is None:
            self.fail("Asset not found in DB after adding")
            
        asset_id = aset['id']

        print(f"Asset ID: {asset_id}. Testing Edit...")

        # 3. Edit Asset
        rv = self.app.post(f'/aset/edit/{asset_id}', data=dict(
             kode_aset='A001', 
             nama_aset='Laptop Dell Updated',
             jenis_aset='Elektronik',
             kondisi='Rusak',
             lokasi='Gudang',
             jumlah='9',
             tahun_pengadaan='2023'
        ), follow_redirects=True)
        
        self.assertIn(b'Aset berhasil diperbarui', rv.data)
        self.assertIn(b'Laptop Dell Updated', rv.data)
        self.assertIn(b'Gudang', rv.data)

        print("Testing Duplicate...")
        # 4. Duplicate Code Check
        rv = self.app.post('/aset/tambah', data=dict(
            kode_aset='A001', 
            nama_aset='Barang Lain',
            jenis_aset='X',
            kondisi='X',
            lokasi='X',
            jumlah='1',
            tahun_pengadaan='2024'
        ), follow_redirects=True)
        self.assertIn(b'Aset dengan kode A001 sudah ada', rv.data)

        print("Testing Delete...")
        # 5. Delete Asset
        rv = self.app.get(f'/aset/hapus/{asset_id}', follow_redirects=True) 
        self.assertIn(b'Aset berhasil dihapus', rv.data)
        self.assertNotIn(b'Laptop Dell Updated', rv.data)
        print("CRUD Test Completed.")

if __name__ == '__main__':
    unittest.main()
