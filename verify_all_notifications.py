from app import app, init_db
from werkzeug.security import generate_password_hash

def test_notifications():
    client = app.test_client()
    
    # Test Success Notification (Login Success)
    print("Testing success notification (Login Success)...")
    rv = client.post('/login', data=dict(
        username='admin',
        password='admin123'
    ), follow_redirects=True)
    
    # Check if SweetAlert2 code for success is in the response (from base.html)
    if b"icon: 'success'" in rv.data and b'Selamat Datang! Login Berhasil.' in rv.data:
        print("SUCCESS: Logined and success alert (Swal.fire) found in Dashboard.")
    else:
        print("FAILURE: Success alert NOT found.")

    # Test Error Notification (Login Failure)
    print("\nTesting error notification (Login Failure)...")
    rv = client.post('/login', data=dict(
        username='admin',
        password='wrongpassword'
    ), follow_redirects=True)
    
    # Check if SweetAlert2 code for error is in the response (from base.html)
    if b"icon: 'error'" in rv.data and b'Username atau Password salah!' in rv.data:
        print("SUCCESS: Error alert (Swal.fire) found on Login page.")
    else:
        print("FAILURE: Error alert NOT found.")

if __name__ == "__main__":
    test_notifications()
