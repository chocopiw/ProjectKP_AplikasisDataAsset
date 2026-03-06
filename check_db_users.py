import sqlite3

DATABASE = 'database.db'

def check_users():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    
    print(f"Total users found: {len(users)}")
    for user in users:
        print(f"ID: {user['id']}, Username: {user['username']}, Role: {user['role']}")

if __name__ == "__main__":
    check_users()
