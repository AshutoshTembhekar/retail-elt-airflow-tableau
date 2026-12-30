from __future__ import annotations

import json
from pathlib import Path


def test_outputs_and_honest_baseline() -> None:
    out = Path("outputs")
    assert (out / "tableau_transactions.csv").exists()
    assert (out / "tableau_category_month.csv").exists()
    assert Path("docs/dashboard.html").exists()

    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["cv_folds"] == 5
    assert 0.0 <= metrics["roc_auc_5fold"] <= 1.0
    assert metrics["target"] == "high_value_basket_q75_no_price_qty_leakage"
