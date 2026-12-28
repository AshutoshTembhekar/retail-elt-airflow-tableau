from __future__ import annotations

from pathlib import Path

import duckdb


def main(db_path: str = "retail.duckdb", out_dir: str = "outputs") -> None:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db_path, read_only=True)

    con.execute("SELECT * FROM stg_sales").df().to_csv(
        f"{out_dir}/tableau_transactions.csv", index=False
    )
    con.execute("SELECT * FROM mart_category_month").df().to_csv(
        f"{out_dir}/tableau_category_month.csv", index=False
    )
    con.close()
    print(f"Exported Tableau CSVs to {out_dir}/")


if __name__ == "__main__":
    main()
