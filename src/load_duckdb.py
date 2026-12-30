from __future__ import annotations

from pathlib import Path

import duckdb


def main(
    csv_path: str = "data/raw/retail_sales_dataset.csv",
    db_path: str = "retail.duckdb",
    sql_path: str = "sql/duckdb/01_marts.sql",
) -> None:
    con = duckdb.connect(db_path)
    con.execute(
        """
        CREATE OR REPLACE TABLE raw_retail_sales AS
        SELECT * FROM read_csv_auto(?, header = true);
        """,
        [csv_path],
    )
    sql = Path(sql_path).read_text(encoding="utf-8")
    con.execute(sql)
    row_count = con.execute("SELECT COUNT(*) FROM stg_sales").fetchone()[0]
    con.close()
    print(f"Loaded {row_count} rows into {db_path} and built marts.")


if __name__ == "__main__":
    main()
