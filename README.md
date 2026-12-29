# Fintech Data Quality & Analytics Pipeline

An end-to-end SQL + procedural Python (`sqlite3`, `pandas`, `pytest`, `requests`, `matplotlib`) project demonstrating **Data Quality Assurance (ETL & REST API Auditing)** alongside **Product/Business Analytics** across 1,500+ fintech transaction logs.

## Key Capabilities
- **Automated Data Quality Auditing (`src/pipeline.py` & `tests/test_data_quality.py`)**:
  - Catches duplicate transaction IDs using `ROW_NUMBER() OVER (PARTITION BY txn_id ORDER BY created_at) > 1`.
  - Flags orphaned foreign keys (`user_id` missing from `users`) via `LEFT JOIN ... IS NULL` anti-joins.
  - Quarantines negative amounts and `NULL` statuses before revenue aggregation.
- **Deduplicated Product & Cohort Analytics (`src/analytics_report.py`)**:
  - Computes city-level revenue (?2.87M+ across 5 metros) and payment failure rates while preserving zero-transaction segments (`LEFT JOIN` + `CASE WHEN`).
  - Tracks user-level spend deltas (`LAG()`) and monthly Free vs. Pro tier revenue trends.
- **REST API Validation Suite (`tests/test_api_validation.py`)**:
  - Automated `pytest` + `requests` checks verifying HTTP status codes (`200`, `201`, `404`), JSON payload schemas, field data types, and query-parameter filtering.

## Visual Analytics Output
![City Revenue](reports/city_revenue.png)
![City Failure Rate](reports/city_failure_rate.png)
![Monthly Tier Revenue](reports/monthly_tier_revenue.png)

## Quickstart
```bash
pip install -r requirements.txt
python generate_data.py
python src/pipeline.py
python src/analytics_report.py
pytest -v