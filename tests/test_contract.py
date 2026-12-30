from pathlib import Path

import duckdb
import pandas as pd


def test_duckdb_marts_contract() -> None:
    db_path = Path("retail.duckdb")
    assert db_path.exists(), "retail.duckdb not found; run src/load_duckdb.py first."

    con = duckdb.connect(str(db_path), read_only=True)
    stg_count = con.execute("SELECT COUNT(*) FROM stg_sales").fetchone()[0]
    assert stg_count == 1000

    bad_totals = con.execute(
        "SELECT COUNT(*) FROM stg_sales WHERE quantity * price_per_unit != total_amount"
    ).fetchone()[0]
    assert bad_totals == 0

    mart_count = con.execute("SELECT COUNT(*) FROM mart_category_month").fetchone()[0]
    assert mart_count > 0
    con.close()


def test_tableau_exports_exist() -> None:
    tx_path = Path("outputs/tableau_transactions.csv")
    mart_path = Path("outputs/tableau_category_month.csv")
    assert tx_path.exists()
    assert mart_path.exists()

    tx = pd.read_csv(tx_path)
    assert len(tx) == 1000
    assert tx.isna().sum().sum() == 0


def test_dashboard_built() -> None:
    page = Path("docs/dashboard.html")
    assert page.exists(), "docs/dashboard.html not found; run src/build_dashboard.py."
    assert "Plotly.newPlot" in page.read_text(encoding="utf-8")
