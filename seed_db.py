import sqlite3
import random
import uuid

def seed_database():
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()

    # Clear existing data so we start with a clean slate
    cursor.execute('DELETE FROM transactions')
    cursor.execute('DELETE FROM users')

    # Profiles to test our ranking algorithm: (user_id, total_transactions, avg_amount_per_tx)
    profiles = [
        ("whale_investor", 1, 5000),      # 1 massive transaction of $5000
        ("daily_shopper", 100, 45),       # 100 small transactions (~$4500 total)
        ("weekend_buyer", 5, 200),        # Average user (~$1000 total)
        ("spam_bot", 200, 1),             # High count, tiny amounts (~$200 total)
        ("normal_user_A", 12, 50),
        ("normal_user_B", 8, 120),
        ("premium_member", 25, 150)
    ]

    print("Generating mock transactions...")

    for user_id, num_transactions,amount in profiles:
        total_amount = 0
        
        # 1. Generate individual transactions for the log
        for _ in range(num_transactions):
            tx_id = str(uuid.uuid4()) # Generate a random Idempotency Key
            amount = amount
            total_amount += amount
            
            cursor.execute('''
                INSERT INTO transactions (id, user_id, amount) 
                VALUES (?, ?, ?)
            ''', (tx_id, user_id, amount))
            
        # 2. Insert the summarized user record
        cursor.execute('''
            INSERT INTO users (user_id, total_amount, transaction_count) 
            VALUES (?, ?, ?)
        ''', (user_id, round(total_amount, 2), num_transactions))

    conn.commit()
    conn.close()
    print("Database seeded successfully with 7 test users!")

if __name__ == '__main__':
    seed_database()