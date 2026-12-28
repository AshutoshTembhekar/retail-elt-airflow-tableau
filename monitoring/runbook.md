# Retail ELT Runbook

1. Check `git status` and verify `data/raw/retail_sales_dataset.csv` exists.
2. Re-run ingestion (`src/load_duckdb.py`), modeling (`src/train_auc.py`), Tableau export (`src/export_tableau.py`), and dashboard build (`src/build_dashboard.py`).
3. Confirm `outputs/metrics.json` still uses leakage-free features (`high_value_basket_q75_no_price_qty_leakage`).
4. Run `pytest -q` and `ruff check . && ruff format --check .` before pushing.

## When an alert fires

| Alert | Severity | First response |
| :--- | :--- | :--- |
| `duckdb_mart_row_count_zero` | critical | The staging table is empty. Check that `data/raw/retail_sales_dataset.csv` exists and is not empty, then re-run `src/load_duckdb.py`. |
| `baseline_auc_anomaly` | warning | ROC-AUC above 0.95 on this data is suspicious and usually means target leakage. Confirm `quantity` and `price_per_unit` are not features in `src/train_auc.py`. |