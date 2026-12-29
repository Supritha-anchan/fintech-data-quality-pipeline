import sqlite3
import pandas as pd


def load_database(users_path="data/users.csv", txns_path="data/raw_transactions.csv"):
    conn = sqlite3.connect(":memory:")
    users_df = pd.read_csv(users_path)
    txns_df = pd.read_csv(txns_path)

    users_df.to_sql("users", conn, index=False, if_exists="replace")
    txns_df.to_sql("raw_transactions", conn, index=False, if_exists="replace")
    return conn


def run_qa_audit(conn):
    duplicates = pd.read_sql_query("""
        WITH numbered AS (
            SELECT txn_id, ROW_NUMBER() OVER (PARTITION BY txn_id ORDER BY created_at) AS rn
            FROM raw_transactions
        )
        SELECT txn_id FROM numbered WHERE rn > 1;
    """, conn)

    orphans = pd.read_sql_query("""
        SELECT t.txn_id, t.user_id, t.amount
        FROM raw_transactions t
        LEFT JOIN users u ON t.user_id = u.user_id
        WHERE u.user_id IS NULL;
    """, conn)

    invalid_records = pd.read_sql_query("""
        SELECT txn_id, amount, status
        FROM raw_transactions
        WHERE amount <= 0 OR status IS NULL;
    """, conn)

    return {
        "duplicate_txn_ids": duplicates["txn_id"].tolist(),
        "orphaned_txn_ids": orphans["txn_id"].tolist(),
        "invalid_txn_ids": invalid_records["txn_id"].tolist(),
    }


def run_analytics(conn):
    city_summary = pd.read_sql_query("""
        WITH clean_txns AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY txn_id ORDER BY created_at) AS rn
            FROM raw_transactions
            WHERE amount > 0 AND status IS NOT NULL
        )
        SELECT
            u.city,
            ROUND(SUM(CASE WHEN t.status = 'SUCCESS' THEN t.amount ELSE 0 END), 2) AS successful_revenue,
            ROUND(COALESCE(
                100.0 * SUM(CASE WHEN t.status = 'FAILED' THEN 1 ELSE 0 END) / NULLIF(COUNT(t.txn_id), 0),
                0
            ), 2) AS failure_rate_pct
        FROM users u
        LEFT JOIN clean_txns t
            ON u.user_id = t.user_id AND t.rn = 1
        GROUP BY u.city
        ORDER BY successful_revenue DESC;
    """, conn)

    user_deltas = pd.read_sql_query("""
        WITH clean_txns AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY txn_id ORDER BY created_at) AS rn
            FROM raw_transactions
            WHERE amount > 0 AND status = 'SUCCESS'
        )
        SELECT
            user_id,
            created_at,
            amount,
            amount - LAG(amount) OVER (PARTITION BY user_id ORDER BY created_at ASC) AS amount_diff
        FROM clean_txns
        WHERE rn = 1;
    """, conn)

    return city_summary, user_deltas


if __name__ == "__main__":
    conn = load_database()
    audit_report = run_qa_audit(conn)
    city_df, deltas_df = run_analytics(conn)

    print("=== DATA QA AUDIT REPORT ===")
    print(audit_report)
    print("\n=== CITY METRICS (DEDUPLICATED) ===")
    print(city_df.to_string(index=False))
    print("\n=== USER SPEND DELTAS (LAG) ===")
    print(deltas_df.to_string(index=False))
