# Transaction Processing & Ranking System

**Author:** Prince Lohia

This project is a lightweight backend service and live frontend demonstrating API design, data consistency, idempotency, and fair ranking logic.

## How to Run the Project

This project uses Python, Flask, SQLite, and Vanilla JavaScript. There are no heavy frameworks or complex node modules required.

**1. Set up the Backend:**

- Install Flask: `pip install Flask`
- Initialize the database: `python init_db.py`
- (Optional) Seed the database with test users: `python seed_db.py`
- Start the server: `python app.py` (Runs on `http://127.0.0.1:8000`)

**2. Run the Frontend:**

- Simply double-click the `index.html` file to open it in any modern web browser. It will automatically connect to the local Flask server.

## How Each API Works

- **`POST /transaction`**: Accepts a JSON payload with `user_id` and `amount`. It requires an `Idempotency-Key` header. It logs the transaction and updates the user's running totals.
- **`GET /summary/<user_id>`**: Looks up a specific user and returns their total transaction volume and total number of transactions.
- **`GET /ranking`**: Returns a leaderboard of the top 10 users, sorted by a composite score that ensures fair ranking.

## How Duplicate Requests are Prevented

The system requires the frontend to generate and send a unique `Idempotency-Key` (UUID) in the request headers.
Before making any database changes, the backend checks the `transactions` table for this exact key. If the key already exists, the server safely aborts the operation and returns a success response without duplicating the data. If it is a new key, it processes the request and saves the key to prevent future duplicates.

## How Ranking is Calculated

To prevent ranking manipulation (e.g., a user making a single massive, potentially fraudulent transaction to jump to the top), the leaderboard uses a multi-factor formula.

**Score = (Total Amount _ 0.8) + (Transaction Count _ 10)**

This formula rewards both **volume** and **consistency**. A user with many medium-sized transactions will correctly outrank a user with one single massive transaction.

## Concurrency & Data Consistency

The `POST /transaction` route utilizes an **Atomic Transaction** (`BEGIN` and `COMMIT`). The transaction log insertion and the user balance update are bundled together. If the server crashes mid-request, or if there is a concurrency conflict, the `try...except` block catches it and triggers a `ROLLBACK`, ensuring the database is never left in a corrupted or partially updated state.
