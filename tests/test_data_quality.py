import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from pipeline import load_database, run_qa_audit, run_analytics


def test_qa_audit_catches_all_injected_anomalies():
    conn = load_database()
    audit = run_qa_audit(conn)

    assert audit["duplicate_txn_ids"] == [1002], f"Expected duplicate 1002, got {audit['duplicate_txn_ids']}"
    assert audit["orphaned_txn_ids"] == [1011], f"Expected orphan 1011, got {audit['orphaned_txn_ids']}"
    assert sorted(audit["invalid_txn_ids"]) == [1012, 1013], f"Unexpected invalid IDs: {audit['invalid_txn_ids']}"


def test_analytics_deduplicates_and_keeps_zero_txn_cities():
    conn = load_database()
    city_df, _ = run_analytics(conn)

    city_map = city_df.set_index("city").to_dict(orient="index")

    assert city_map["Pune"]["successful_revenue"] == 4700.0
    assert city_map["Pune"]["failure_rate_pct"] == 0.0

    assert city_map["Mumbai"]["successful_revenue"] == 3150.0
    assert city_map["Mumbai"]["failure_rate_pct"] == 40.0

    assert "Delhi" in city_map
    assert city_map["Delhi"]["successful_revenue"] == 0.0
    assert city_map["Delhi"]["failure_rate_pct"] == 0.0


def test_lag_deltas_computed_per_user():
    conn = load_database()
    _, deltas_df = run_analytics(conn)

    u101 = deltas_df[deltas_df["user_id"] == 101].sort_values("created_at")
    assert len(u101) == 2
    assert u101.iloc[1]["amount_diff"] == 300.0
