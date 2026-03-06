import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'database.db'

def reset_password():
    conn = sqlite3.connect(DATABASE)
    new_password = 'admin123'
    hashed_password = generate_password_hash(new_password)
    
    conn.execute('UPDATE users SET password = ? WHERE username = ?', (hashed_password, 'admin'))
    conn.commit()
    conn.close()
    print(f"Password for user 'admin' has been reset to '{new_password}'.")

if __name__ == "__main__":
    reset_password()
