import os
import random
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt


def generate_scaled_dataset(num_users=120, num_txns=1500, seed=42):
    random.seed(seed)
    os.makedirs("data", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    cities = ["Mumbai", "Pune", "Bengaluru", "Hyderabad", "Delhi"]
    tiers = ["Pro", "Free"]
    months = ["2026-09", "2026-10", "2026-11"]

    users = []
    for uid in range(1001, 1001 + num_users):
        users.append({
            "user_id": uid,
            "signup_date": f"{random.choice(months)}-{random.randint(1, 28):02d}",
            "city": random.choices(cities, weights=[30, 22, 25, 13, 10])[0],
            "tier": random.choices(tiers, weights=[35, 65])[0],
        })
    users_df = pd.DataFrame(users)

    txns = []
    for tid in range(5001, 5001 + num_txns):
        uid = random.randint(1001, 1001 + num_users - 1)
        # Inject ~2% orphaned user_ids for Data QA realism
        if random.random() < 0.02:
            uid = random.randint(9000, 9050)

        month = random.choice(months)
        day = random.randint(1, 28)
        amount = round(random.uniform(250.0, 4500.0), 2)
        status = random.choices(["SUCCESS", "FAILED"], weights=[82, 18])[0]

        txns.append({
            "txn_id": tid,
            "user_id": uid,
            "amount": amount,
            "status": status,
            "created_at": f"{month}-{day:02d} {random.randint(0, 23):02d}:{random.randint(0, 59):02d}:00",
        })

    # Inject 15 duplicate rows
    txns.extend(random.sample(txns[:500], 15))
    txns_df = pd.DataFrame(txns)

    users_df.to_csv("data/users_large.csv", index=False)
    txns_df.to_csv("data/transactions_large.csv", index=False)
    return users_df, txns_df


def build_business_report(users_df, txns_df):
    conn = sqlite3.connect(":memory:")
    users_df.to_sql("users", conn, index=False, if_exists="replace")
    txns_df.to_sql("raw_transactions", conn, index=False, if_exists="replace")

    # 1. Deduplicated City Revenue & Failure Rate
    city_df = pd.read_sql_query("""
        WITH clean_txns AS (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY txn_id ORDER BY created_at) AS rn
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
        LEFT JOIN clean_txns t ON u.user_id = t.user_id AND t.rn = 1
        GROUP BY u.city
        ORDER BY successful_revenue DESC;
    """, conn)

    # 2. Monthly Revenue Trend by Subscription Tier
    monthly_df = pd.read_sql_query("""
        WITH clean_txns AS (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY txn_id ORDER BY created_at) AS rn
            FROM raw_transactions
            WHERE amount > 0 AND status = 'SUCCESS'
        )
        SELECT
            SUBSTR(t.created_at, 1, 7) AS txn_month,
            u.tier,
            ROUND(SUM(t.amount), 2) AS revenue,
            COUNT(t.txn_id) AS txn_count
        FROM clean_txns t
        JOIN users u ON t.user_id = u.user_id
        WHERE t.rn = 1
        GROUP BY txn_month, u.tier
        ORDER BY txn_month ASC, u.tier ASC;
    """, conn)

    # Chart 1: City Revenue Bar Chart
    plt.figure(figsize=(8, 4.5))
    plt.bar(city_df["city"], city_df["successful_revenue"], color="#2563eb")
    plt.title("Deduplicated Successful Revenue by City (INR)")
    plt.xlabel("City")
    plt.ylabel("Revenue (INR)")
    plt.tight_layout()
    plt.savefig("reports/city_revenue.png", dpi=150)
    plt.close()

    # Chart 2: City Payment Failure Rate (%)
    plt.figure(figsize=(8, 4.5))
    plt.bar(city_df["city"], city_df["failure_rate_pct"], color="#dc2626")
    plt.title("Payment Failure Rate by City (%)")
    plt.xlabel("City")
    plt.ylabel("Failure Rate (%)")
    plt.tight_layout()
    plt.savefig("reports/city_failure_rate.png", dpi=150)
    plt.close()

    # Chart 3: Monthly Revenue by User Tier (Pro vs Free)
    pivot_df = monthly_df.pivot(index="txn_month", columns="tier", values="revenue").fillna(0)
    pivot_df.plot(kind="bar", figsize=(8, 4.5), color=["#64748b", "#16a34a"])
    plt.title("Monthly Successful Revenue: Free vs. Pro Tier")
    plt.xlabel("Month")
    plt.ylabel("Revenue (INR)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig("reports/monthly_tier_revenue.png", dpi=150)
    plt.close()

    return city_df, monthly_df


if __name__ == "__main__":
    users_df, txns_df = generate_scaled_dataset()
    city_df, monthly_df = build_business_report(users_df, txns_df)
    print("=== SCALED CITY METRICS (1,500+ TXNS) ===")
    print(city_df.to_string(index=False))
    print("
=== MONTHLY REVENUE BY TIER ===")
    print(monthly_df.to_string(index=False))
    print("
Saved 3 charts to reports/: city_revenue.png, city_failure_rate.png, monthly_tier_revenue.png")
