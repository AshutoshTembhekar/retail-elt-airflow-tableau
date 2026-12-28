# Retail ELT Runbook

1. Check `git status` and verify `data/raw/retail_sales_dataset.csv` exists.
2. Re-run ingestion (`src/ingestion/retail_loader.py`), modeling (`src/transform/train_auc.py`), Tableau export (`src/transform/export_tableau.py`), and dashboard build (`src/transform/build_dashboard.py`).
3. Confirm `outputs/metrics.json` still uses leakage-free features (`high_value_basket_q75_no_price_qty_leakage`).