import sqlite3
from werkzeug.security import check_password_hash

DATABASE = 'database.db'

def verify_password():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    user = conn.execute('SELECT * FROM users WHERE username = ?', ('admin',)).fetchone()
    conn.close()
    
    if user:
        password_to_test = 'admin123'
        matches = check_password_hash(user['password'], password_to_test)
        print(f"Username: {user['username']}")
        print(f"Hashed Password in DB: {user['password']}")
        print(f"Testing against: '{password_to_test}'")
        print(f"Match result: {matches}")
    else:
        print("User 'admin' not found.")

if __name__ == "__main__":
    verify_password()
