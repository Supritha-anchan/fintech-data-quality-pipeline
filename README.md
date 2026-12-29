# Fintech Data Quality & Analytics Pipeline

An end-to-end SQL + procedural Python (`sqlite3`, `pandas`, `pytest`) pipeline demonstrating both **Data Quality Assurance (ETL Auditing)** and **Product/Business Analytics** on raw fintech transaction logs.

## Architecture
- `generate_data.py`: Generates realistic user and transaction datasets containing deliberate data anomalies (duplicate transaction IDs, orphaned foreign keys, negative amounts, null statuses, and zero-transaction cities).
- `src/pipeline.py`: Ingests CSVs into SQLite and executes:
  - **Data QA Audit**: Detects duplicate records (`ROW_NUMBER() > 1`), orphaned foreign keys (`LEFT JOIN ... IS NULL`), and invalid values (`amount <= 0` or `status IS NULL`).
  - **Deduplicated Analytics**: Computes city-level revenue and failure rates (`LEFT JOIN` + `CASE WHEN` conditional aggregation) and user-level spend deltas (`LAG()` window function).
- `tests/test_data_quality.py`: Automated `pytest` regression suite verifying anomaly detection, deduplication accuracy, and zero-transaction city retention.

## Quickstart
```bash
pip install -r requirements.txt
python generate_data.py
python src/pipeline.py
pytest -v

