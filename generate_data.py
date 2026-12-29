import os
import pandas as pd

os.makedirs("data", exist_ok=True)

users_df = pd.DataFrame([
    {"user_id": 101, "signup_date": "2026-09-01", "city": "Mumbai", "tier": "Pro"},
    {"user_id": 102, "signup_date": "2026-09-03", "city": "Mumbai", "tier": "Free"},
    {"user_id": 103, "signup_date": "2026-09-10", "city": "Pune", "tier": "Pro"},
    {"user_id": 104, "signup_date": "2026-09-12", "city": "Bengaluru", "tier": "Pro"},
    {"user_id": 105, "signup_date": "2026-09-15", "city": "Bengaluru", "tier": "Free"},
    {"user_id": 106, "signup_date": "2026-09-20", "city": "Delhi", "tier": "Free"},
])

txns_df = pd.DataFrame([
    {"txn_id": 1001, "user_id": 101, "amount": 1200.0, "status": "SUCCESS", "created_at": "2026-10-01 10:00:00"},
    {"txn_id": 1002, "user_id": 101, "amount": 1500.0, "status": "SUCCESS", "created_at": "2026-10-05 14:20:00"},
    {"txn_id": 1003, "user_id": 101, "amount": 900.0,  "status": "FAILED",  "created_at": "2026-10-08 09:15:00"},
    {"txn_id": 1004, "user_id": 102, "amount": 450.0,  "status": "SUCCESS", "created_at": "2026-10-02 11:30:00"},
    {"txn_id": 1005, "user_id": 102, "amount": 600.0,  "status": "FAILED",  "created_at": "2026-10-09 16:45:00"},
    {"txn_id": 1006, "user_id": 103, "amount": 2200.0, "status": "SUCCESS", "created_at": "2026-10-03 12:00:00"},
    {"txn_id": 1007, "user_id": 103, "amount": 2500.0, "status": "SUCCESS", "created_at": "2026-10-11 18:10:00"},
    {"txn_id": 1008, "user_id": 104, "amount": 3100.0, "status": "SUCCESS", "created_at": "2026-10-04 08:50:00"},
    {"txn_id": 1009, "user_id": 104, "amount": 1800.0, "status": "FAILED",  "created_at": "2026-10-12 20:05:00"},
    {"txn_id": 1010, "user_id": 105, "amount": 750.0,  "status": "FAILED",  "created_at": "2026-10-06 13:40:00"},
    {"txn_id": 1002, "user_id": 101, "amount": 1500.0, "status": "SUCCESS", "created_at": "2026-10-05 14:20:00"},
    {"txn_id": 1011, "user_id": 999, "amount": 500.0,  "status": "SUCCESS", "created_at": "2026-10-13 10:00:00"},
    {"txn_id": 1012, "user_id": 102, "amount": -100.0, "status": "SUCCESS", "created_at": "2026-10-14 11:00:00"},
    {"txn_id": 1013, "user_id": 103, "amount": 400.0,  "status": None,      "created_at": "2026-10-15 12:00:00"},
])

users_df.to_csv("data/users.csv", index=False)
txns_df.to_csv("data/raw_transactions.csv", index=False)
print("Generated data/users.csv and data/raw_transactions.csv")
