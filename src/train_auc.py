from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def main(db_path: str = "retail.duckdb", out_dir: str = "outputs") -> None:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db_path, read_only=True)
    df = con.execute(
        """
        SELECT product_category, gender, age_band, age, high_value_basket
        FROM stg_sales
        """
    ).df()
    con.close()

    cat_cols = ["product_category", "gender", "age_band"]
    num_cols = ["age"]
    X = df[cat_cols + num_cols]
    y = df["high_value_basket"].astype(int).to_numpy()

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
            ("num", StandardScaler(), num_cols),
        ]
    )
    pipe = Pipeline(
        steps=[
            ("prep", preprocessor),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = np.zeros(len(df))
    for train_idx, val_idx in cv.split(X, y):
        pipe.fit(X.iloc[train_idx], y[train_idx])
        oof[val_idx] = pipe.predict_proba(X.iloc[val_idx])[:, 1]

    auc = float(roc_auc_score(y, oof))
    metrics = {
        "n_rows": int(len(df)),
        "target": "high_value_basket_q75_no_price_qty_leakage",
        "positive_rate": round(float(y.mean()), 4),
        "cv_folds": 5,
        "roc_auc_5fold": round(auc, 4),
    }

    out_path = Path(out_dir) / "metrics.json"
    out_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
