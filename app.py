from flask import Flask, request, jsonify
from flask_cors import CORS  
import sqlite3

app = Flask(__name__)
CORS(app)  

# Helper function to get DB access
def get_db_connection():
    conn = sqlite3.connect('app.db')
    conn.row_factory = sqlite3.Row # This lets us access columns by name
    return conn


@app.route('/', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"}), 200   


@app.route('/transaction', methods=['POST'])
def process_transaction():
    data = request.get_json()
    user_id = data.get('userid')
    
    # 1. Basic Validation
    if not data or 'user_id' not in data or 'amount' not in data:
        return jsonify({"error": "Missing user_id or amount"}), 400
        
    amount = float(data['amount'])
    if amount <= 0:
        return jsonify({"error": "Amount must be positive"}), 400

    # 2. Idempotency Check (Duplicate Request Prevention)
    # header extraction in js 
    idempotency_key = request.headers.get('Idempotency-Key')
    if not idempotency_key:
        return jsonify({"error": "Idempotency-Key header is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check if we already processed this exact request
        cursor.execute('SELECT id FROM transactions WHERE id = ?', (idempotency_key,))
        if cursor.fetchone():
            return jsonify({"status": "success", "message": "Already processed"}), 200

        # 3. Safe Data Updates (Atomic Transaction)
        cursor.execute('BEGIN')

        # Log the transaction
        cursor.execute('''
            INSERT INTO transactions (id, user_id, amount) 
            VALUES (?, ?, ?)
        ''', (idempotency_key, data['user_id'], amount))

        # Check if user exists to either update or create their record
        cursor.execute('SELECT user_id FROM users WHERE user_id = ?', (data['user_id'],))
        if cursor.fetchone():
            cursor.execute('''
                UPDATE users 
                SET total_amount = total_amount + ?, transaction_count = transaction_count + 1 
                WHERE user_id = ?
            ''', (amount, data['user_id']))
        else:
            cursor.execute('''
                INSERT INTO users (user_id, total_amount, transaction_count) 
                VALUES (?, ?, 1)
            ''', (data['user_id'], amount))

        # Save all changes together
        conn.commit()
        return jsonify({"status": "success"}), 200

    except sqlite3.IntegrityError:
        conn.rollback() # Undo everything if there's a conflict
        return jsonify({"error": "Concurrency conflict"}), 409
    except Exception as e:
        conn.rollback()
        print(f"Error occurred: {e}") # This will print to your terminal
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

@app.route('/summary/<user_id>', methods=['GET'])
def get_summary(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE user_id = ?', (user_id,)).fetchone()
    conn.close()

    if user is None:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "user_id": user['user_id'],
        "total_amount": user['total_amount'],
        "transaction_count": user['transaction_count']
    }), 200

@app.route('/ranking', methods=['GET'])
def get_ranking():
    conn = get_db_connection()
    # Fetch top 10 users ordered primarily by amount, secondarily by count
    users = conn.execute('''
        SELECT * FROM users 
        ORDER BY total_amount DESC, transaction_count DESC 
        LIMIT 10
    ''').fetchall()
    conn.close()

    ranking = []
    for rank, user in enumerate(users, start=1):
        # Multi-factor ranking: Prevents abuse by weighting both volume and frequency
        score = (user['total_amount'] * 0.8) + (user['transaction_count'] * 10)
        ranking.append({
            "rank": rank,
            "user_id": user['user_id'],
            "score": score,
            "total_amount": user['total_amount'],
            "tx_count": user['transaction_count']
        })

    return jsonify(ranking), 200

if __name__ == '__main__':
    # Runs the server on localhost:8000
    app.run(debug=True, port=8000)