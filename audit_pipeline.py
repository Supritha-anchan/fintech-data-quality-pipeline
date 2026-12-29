import sqlite3

conn = sqlite3.connect(":memory:")
cur = conn.cursor()

# 1. Create schema
cur.executescript("""
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    signup_date TEXT,
    city TEXT
);

CREATE TABLE transactions (
    txn_id INTEGER PRIMARY KEY,
    user_id INTEGER,
    amount REAL,
    status TEXT,
    created_at TEXT
);

INSERT INTO users VALUES
    (101, '2026-10-01', 'Mumbai'),
    (102, '2026-10-05', 'Mumbai'),
    (103, '2026-10-10', 'Pune'); -- Zero transactions

INSERT INTO transactions VALUES
    (1, 101, 500.0, 'SUCCESS', '2026-11-01'),
    (2, 101, 800.0, 'FAILED',  '2026-11-05'),
    (3, 102, 1200.0,'SUCCESS', '2026-11-06'),
    (4, 999, 300.0, 'SUCCESS', '2026-11-07'); -- Orphaned user_id
""")

# 2. Drill 2: City revenue & failure rate (including zero-transaction Pune)
city_metrics = cur.execute("""
SELECT 
    u.city,
    SUM(CASE WHEN t.status = 'SUCCESS' THEN t.amount ELSE 0 END) AS successful_amount,
    COALESCE(
        100.0 * SUM(CASE WHEN t.status = 'FAILED' THEN 1 ELSE 0 END) / NULLIF(COUNT(t.txn_id), 0),
        0
    ) AS failure_rate_pct
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.city;
""").fetchall()

print("City Metrics:", city_metrics)

# 3. Drill 5: Data QA check for orphaned transactions
orphans = cur.execute("""
SELECT t.txn_id, t.user_id, t.amount
FROM transactions t
LEFT JOIN users u ON t.user_id = u.user_id
WHERE u.user_id IS NULL;
""").fetchall()

print("Orphaned Transactions:", orphans)
assert len(orphans) == 1 and orphans[0][0] == 4, "Unexpected orphan check result"
print("Data integrity check passed.")