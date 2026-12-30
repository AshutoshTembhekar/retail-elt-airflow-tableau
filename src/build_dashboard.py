from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def main(out_dir: str = "outputs", site_dir: str = "docs") -> None:
    out_path = Path(out_dir)
    mart = pd.read_csv(out_path / "tableau_category_month.csv")
    metrics = json.loads((out_path / "metrics.json").read_text(encoding="utf-8"))

    mart["month_start"] = mart["month_start"].astype(str)
    records_json = mart.to_json(orient="records")
    total_rev = float(mart["revenue"].sum())
    total_tx = int(mart["transactions"].sum())
    auc_score = metrics["roc_auc_5fold"]

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Retail ELT & Analytics Dashboard</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0f172a;
      color: #f8fafc;
      margin: 0;
      padding: 24px;
    }}
    .container {{ max-width: 1120px; margin: 0 auto; }}
    h1 {{ margin: 0 0 6px 0; font-size: 1.7rem; }}
    .subtitle {{ color: #94a3b8; margin-bottom: 20px; font-size: 0.95rem; }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .card {{
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 16px;
    }}
    .card .label {{ color: #94a3b8; font-size: 0.85rem; }}
    .card .value {{ font-size: 1.6rem; font-weight: 700; margin-top: 4px; color: #38bdf8; }}
    .controls {{ margin-bottom: 16px; display: flex; gap: 10px; align-items: center; }}
    select {{
      background: #1e293b;
      color: #f8fafc;
      border: 1px solid #475569;
      padding: 8px 12px;
      border-radius: 6px;
    }}
    .charts {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 20px;
    }}
    @media (min-width: 900px) {{
      .charts {{ grid-template-columns: 1fr 1fr; }}
    }}
    .chart-box {{
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 12px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <h1>Retail ELT &amp; Analytics Dashboard</h1>
    <div class="subtitle">DuckDB Marts • Leakage-Free 5-Fold ROC-AUC • Tableau-Ready Exports</div>

    <div class="kpis">
      <div class="card">
        <div class="label">Total Revenue</div>
        <div class="value">${total_rev:,.0f}</div>
      </div>
      <div class="card">
        <div class="label">Total Transactions</div>
        <div class="value">{total_tx:,}</div>
      </div>
      <div class="card">
        <div class="label">5-Fold ROC-AUC (Baseline)</div>
        <div class="value">{auc_score:.4f}</div>
      </div>
    </div>

    <div class="controls">
      <label for="categoryFilter">Filter Category:</label>
      <select id="categoryFilter">
        <option value="ALL">All Categories</option>
      </select>
    </div>

    <div class="charts">
      <div class="chart-box"><div id="revChart" style="height:360px;"></div></div>
      <div class="chart-box"><div id="movChart" style="height:360px;"></div></div>
    </div>
  </div>

  <script>
    const rawData = {records_json};
    const categories = [...new Set(rawData.map(d => d.product_category))].sort();
    const select = document.getElementById("categoryFilter");
    categories.forEach(c => {{
      const opt = document.createElement("option");
      opt.value = c;
      opt.textContent = c;
      select.appendChild(opt);
    }});

    function render(filterCat) {{
      const catsToShow = filterCat === "ALL" ? categories : [filterCat];
      const revTraces = catsToShow.map(cat => {{
        const rows = rawData.filter(r => r.product_category === cat);
        return {{
          x: rows.map(r => r.month_start),
          y: rows.map(r => r.revenue),
          name: cat,
          type: "scatter",
          mode: "lines+markers"
        }};
      }});
      const movTraces = catsToShow.map(cat => {{
        const rows = rawData.filter(r => r.product_category === cat);
        return {{
          x: rows.map(r => r.month_start),
          y: rows.map(r => r.median_order_value),
          name: cat,
          type: "bar"
        }};
      }});

      const layoutBase = {{
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        font: {{ color: "#f8fafc" }},
        xaxis: {{ gridcolor: "#334155" }},
        yaxis: {{ gridcolor: "#334155" }},
        margin: {{ t: 40, r: 20, b: 50, l: 60 }}
      }};

      Plotly.newPlot("revChart", revTraces, {{
        ...layoutBase,
        title: "Monthly Revenue by Category"
      }}, {{ responsive: true }});

      Plotly.newPlot("movChart", movTraces, {{
        ...layoutBase,
        title: "Median Order Value by Month",
        barmode: "group"
      }}, {{ responsive: true }});
    }}

    select.addEventListener("change", e => render(e.target.value));
    render("ALL");
  </script>
</body>
</html>
"""
    site_path = Path(site_dir)
    site_path.mkdir(parents=True, exist_ok=True)
    target = site_path / "dashboard.html"
    target.write_text(html, encoding="utf-8")
    print(f"Generated interactive dashboard at {target}")


if __name__ == "__main__":
    main()
