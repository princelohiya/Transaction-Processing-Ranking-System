import sqlite3

def setup_database():
    # This creates a local file called 'app.db'
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    
    # Transactions table. The 'id' here is our Idempotency Key.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            amount REAL NOT NULL
        )
    ''')
    
    # Users table to store the summary totals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            total_amount REAL DEFAULT 0,
            transaction_count INTEGER DEFAULT 0
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database tables created successfully.")

if __name__ == '__main__':
    setup_database()