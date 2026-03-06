from app import app, init_db
from werkzeug.security import generate_password_hash

def test_login_flow():
    client = app.test_client()
    
    # Try login with CORRECT credentials
    print("Testing login with admin/admin123...")
    rv = client.post('/login', data=dict(
        username='admin',
        password='admin123'
    ), follow_redirects=True)
    
    if b'Dashboard' in rv.data or b'Logout' in rv.data:
        print("SUCCESS: Logged in and reached Dashboard/Logout.")
    else:
        print("FAILURE: Could not reach Dashboard after login.")
        # print(rv.data.decode('utf-8')[:500]) # Print first 500 chars of response

    # Try login with INCORRECT credentials to check SweetAlert2
    print("\nTesting incorrect login for SweetAlert2...")
    rv = client.post('/login', data=dict(
        username='admin',
        password='wrongpassword'
    ), follow_redirects=True)
    
    if b'Swal.fire' in rv.data:
        print("SUCCESS: SweetAlert2 code found in response.")
        if b'Username atau Password salah!' in rv.data:
            print("SUCCESS: Flash message correctly passed to Swal.fire.")
    else:
        print("FAILURE: SweetAlert2 code NOT found.")

if __name__ == "__main__":
    test_login_flow()
