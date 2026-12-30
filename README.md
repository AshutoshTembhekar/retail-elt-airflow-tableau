# 🛒 Retail ELT & Analytics Pipeline

[![Live Dashboard](https://img.shields.io/badge/📈_Live_Interactive_Dashboard-open-38bdf8?style=for-the-badge)](https://ashutoshtembhekar.github.io/retail-elt-airflow-tableau/dashboard.html)

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
![DuckDB](https://img.shields.io/badge/DuckDB-marts-FFF000?logo=duckdb&logoColor=black)
![Airflow](https://img.shields.io/badge/Apache_Airflow-2.10-017CEE?logo=apacheairflow&logoColor=white)
![Tableau](https://img.shields.io/badge/Tableau-ready_exports-E97627?logo=tableau&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/AshutoshTembhekar/retail-elt-airflow-tableau/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AshutoshTembhekar/retail-elt-airflow-tableau/actions/workflows/ci.yml)

## 👋 About

An end-to-end **ELT pipeline** on a 1,000-transaction retail sales dataset. Raw CSV is loaded into **DuckDB**, transformed with SQL into a staging table and a monthly category mart, scored with a leakage-safe baseline model, exported for **Tableau**, and rendered as an interactive **Plotly dashboard**. The whole flow is orchestrated by an **Apache Airflow** DAG running in Docker.

> [!IMPORTANT]
> **Headline finding:** a baseline model using only category, gender and age to predict *high-value baskets* scores a 5-fold ROC-AUC of **0.4974**, which is chance level. The customer attributes in this dataset carry essentially no signal about basket size, and the pipeline reports that honestly instead of chasing a better-looking number.

> 🖱️ **Try it:** open the [**interactive dashboard**](https://ashutoshtembhekar.github.io/retail-elt-airflow-tableau/dashboard.html). Filter by product category and compare monthly revenue and median order value. It is a single file, [`docs/dashboard.html`](docs/dashboard.html), so you can also open it locally in any browser.

> [!TIP]
> **Dashboard preview.** Click the screenshot to open the live, interactive version.
>
> [<img src="docs/elt_dashboard.png" alt="Retail ELT and Analytics dashboard showing KPI cards, monthly revenue by category and median order value by month" width="760">](https://ashutoshtembhekar.github.io/retail-elt-airflow-tableau/dashboard.html)
>
> *Total revenue $456,000 · 1,000 transactions · baseline ROC-AUC 0.4974. The spike at the far right of the median order value chart is a single transaction in January 2024, the only partial month in the data.*

> [!NOTE]
> **Added structure & governance files** (aligned with modern data engineering layout):
> - [`quality/contracts.yml`](quality/contracts.yml) — Source grain and required column contracts (`transaction_id`, `product_category`, `gender`, `age_band`, `age`, `high_value_basket`).
> - [`quality/checks.yml`](quality/checks.yml) — Leakage-free baseline check (`high_value_basket_q75_no_price_qty_leakage`) and required export assertions.
> - [`monitoring/alerts.yml`](monitoring/alerts.yml) — Row-count zero critical alert and baseline ROC-AUC anomaly warning (`> 0.95`).
> - [`monitoring/runbook.md`](monitoring/runbook.md) — Triage and re-run steps for DuckDB ingestion, scoring, exports, and dashboard generation.

```mermaid
mindmap
  root((Retail ELT))
    Extract
      Raw CSV
      read_csv_auto
    Load
      DuckDB file
      raw table
    Transform
      stg_sales
      mart_category_month
      Age bands
      High-value flag
    Serve
      Tableau CSVs
      Plotly dashboard
    Orchestrate
      Airflow DAG
      Docker
    Quality
      pytest data contract
      GitHub Actions CI
```

---

## 🧭 Architecture

```mermaid
flowchart LR
    A[(retail_sales_dataset.csv)] -->|read_csv_auto| B[(raw_retail_sales)]
    B -->|01_marts.sql| C[(stg_sales)]
    C --> D[(mart_category_month)]
    C --> M[train_auc.py]
    M --> J[/metrics.json/]
    C --> E[export_tableau.py]
    D --> E
    E --> T1[/tableau_transactions.csv/]
    E --> T2[/tableau_category_month.csv/]
    T2 --> H[build_dashboard.py]
    J --> H
    H --> DASH[/dashboard.html/]

    subgraph DuckDB["retail.duckdb"]
        B
        C
        D
    end

    style A fill:#fde68a,stroke:#b45309
    style DASH fill:#bfdbfe,stroke:#1d4ed8
    style T1 fill:#bbf7d0,stroke:#15803d
    style T2 fill:#bbf7d0,stroke:#15803d
    style J fill:#bbf7d0,stroke:#15803d
```

---

## 🗄️ Data Model

```mermaid
erDiagram
    raw_retail_sales ||--|| stg_sales : "typed and enriched"
    stg_sales ||--o{ mart_category_month : "aggregated by month and category"

    raw_retail_sales {
        string Transaction_ID
        string Date
        string Customer_ID
        string Gender
        string Age
        string Product_Category
        string Quantity
        string Price_per_Unit
        string Total_Amount
    }
    stg_sales {
        int transaction_id
        date tx_date
        string customer_id
        string gender
        int age
        string product_category
        int quantity
        double price_per_unit
        double total_amount
        date month_start
        string age_band
        int high_value_basket
    }
    mart_category_month {
        date month_start
        string product_category
        int transactions
        double revenue
        double median_order_value
        double avg_quantity
    }
```

### Staging logic (`sql/duckdb/01_marts.sql`)

```mermaid
flowchart TD
    R[(raw_retail_sales)] --> C1[Cast IDs, dates and numbers]
    C1 --> C2["month_start = DATE_TRUNC('month', date)"]
    C2 --> C3["age_band: under 30 → 18-29<br/>under 45 → 30-44<br/>else 45-64"]
    C3 --> C4["high_value_basket = 1<br/>if total_amount ≥ 75th percentile<br/>(window quantile_cont 0.75)"]
    C4 --> S[(stg_sales)]
    S --> G["GROUP BY month, category"]
    G --> A["COUNT · SUM revenue · MEDIAN order value · AVG quantity"]
    A --> M[(mart_category_month)]
```

The mart has **38 rows**: 13 months across 3 categories, with Jan 2024 containing only two transactions.

---

## 📊 Results

```mermaid
xychart-beta
    title "Monthly revenue, 2023 (USD)"
    x-axis [Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec]
    y-axis "Revenue ($)" 0 --> 60000
    line [35450, 44060, 28990, 33870, 53150, 36715, 35465, 36960, 23620, 46580, 34920, 44690]
```

```mermaid
xychart-beta
    title "Revenue by product category (USD)"
    x-axis [Electronics, Clothing, Beauty]
    y-axis "Revenue ($)" 0 --> 180000
    bar [156905, 155580, 143515]
```

| KPI | Value |
|---|---:|
| Total revenue | **$456,000** |
| Transactions | **1,000** |
| High-value baskets (≥ $900) | 264 (26.4%) |
| 5-fold ROC-AUC | **0.4974** |

---

## 🤖 Baseline Model (`src/train_auc.py`)

```mermaid
flowchart LR
    subgraph Used["Features"]
        F1[product_category]
        F2[gender]
        F3[age_band]
        F4[age]
    end
    subgraph Dropped["Excluded to prevent leakage"]
        X1[quantity]
        X2[price_per_unit]
    end
    F1 --> P["OneHotEncoder"]
    F2 --> P
    F3 --> P
    F4 --> S["StandardScaler"]
    P --> L["Logistic regression"]
    S --> L
    L --> CV["StratifiedKFold 5<br/>random_state 42<br/>out-of-fold predictions"]
    CV --> AUC["roc_auc_score = 0.4974"]
    AUC --> J[/metrics.json/]
    X1 -.->|"total = quantity x price"| L
    X2 -.->|"would reveal the target"| L
```

Because `total_amount = quantity × price_per_unit`, using either column would let the model rebuild the target. They are removed on purpose, and the target is labelled `high_value_basket_q75_no_price_qty_leakage` in `metrics.json`. An AUC just under 0.5 means the model does no better than random guessing.

---

## 📈 Interactive Dashboard (`src/build_dashboard.py`)

A self-contained HTML file with **Plotly** charts and a category filter.

```mermaid
flowchart LR
    M[(tableau_category_month.csv)] --> B[build_dashboard.py]
    J[/metrics.json/] --> B
    B --> H[/docs/dashboard.html/]
    H --> K[3 KPI cards<br/>revenue · transactions · ROC-AUC]
    H --> F[Category filter dropdown]
    H --> C1[Monthly revenue lines]
    H --> C2[Median order value bars]
```

```bash
python src/build_dashboard.py     # reads outputs/, writes docs/dashboard.html
```

**Live demo:** [ashutoshtembhekar.github.io/retail-elt-airflow-tableau/dashboard.html](https://ashutoshtembhekar.github.io/retail-elt-airflow-tableau/dashboard.html)

```mermaid
flowchart LR
    G[build_dashboard.py] --> D[docs/dashboard.html]
    D -->|GitHub Pages from /docs| L[🌐 Live dashboard]
    D --> LOC[Open locally in any browser]
```

The Plotly script loads from a CDN, so you need an internet connection to view it. `docs/dashboard.html` is the single source of truth: the script writes it there directly, so there is no copy step. To host your own copy, enable **Settings → Pages → Deploy from branch → `main` / `/docs`**.

## 📤 Tableau Exports (`src/export_tableau.py`)

| File | Source table | Rows | Grain |
|---|---|---:|---|
| `outputs/tableau_transactions.csv` | `stg_sales` | 1,000 | one row per transaction |
| `outputs/tableau_category_month.csv` | `mart_category_month` | 38 | one row per month and category |

---

## ⏱️ Orchestration (`dags/retail_elt_dag.py`)

```mermaid
flowchart LR
    S(["@daily · catchup off"]) --> A[load_duckdb]
    A --> B[train_auc]
    B --> C[export_tableau]
    C --> D[build_dashboard]
    A -.- n1["src/load_duckdb.py"]
    B -.- n2["src/train_auc.py"]
    C -.- n3["src/export_tableau.py"]
    D -.- n4["src/build_dashboard.py"]
```

DAG id: `retail_elt_pipeline`, four tasks in sequence (`load_duckdb` → `train_auc` → `export_tableau` → `build_dashboard`). Each task is a `BashOperator` that runs one script from the project root with `PYTHONPATH` set.

---

## ✅ Data Contract Tests (`tests/test_contract.py` & `tests/test_pipeline.py`)

```mermaid
flowchart LR
    T[pytest] --> A[retail.duckdb exists]
    T --> B["stg_sales has exactly 1,000 rows"]
    T --> C["quantity x price equals total_amount for every row"]
    T --> D["mart_category_month is not empty"]
    T --> E[Both Tableau CSVs exist]
    T --> F["Transactions CSV has 1,000 rows and zero nulls"]
    T --> G["docs/dashboard.html is built and contains Plotly charts"]
```

> [!NOTE]
> Added [`tests/test_pipeline.py`](tests/test_pipeline.py) alongside [`tests/test_contract.py`](tests/test_contract.py) to validate `outputs/metrics.json` schema (`cv_folds`, `roc_auc_5fold`, and leakage-free target label) and output artifacts.

---

## 🔁 Continuous Integration (`.github/workflows/ci.yml`)

Every push to `main` and every pull request runs linting/formatting checks, the full pipeline, and the contract tests on GitHub Actions, so a broken transform or a failed data check is caught before it merges.

```mermaid
flowchart LR
    TR["Push to main<br/>or pull request"] --> J["Job: pipeline-and-tests<br/>ubuntu-latest"]
    J --> S1[Checkout code]
    S1 --> S2[Set up Python 3.12]
    S2 --> S3["Install requirements.txt + pytest"]
    S3 --> S4["python src/load_duckdb.py"]
    S4 --> S5["python src/train_auc.py"]
    S5 --> S6["python src/export_tableau.py"]
    S6 --> S6b["python src/build_dashboard.py"]
    S6b --> S7["pytest -q"]
    S7 --> R{All checks pass?}
    R -- Yes --> OK[✅ Green build]
    R -- No --> FAIL[❌ Red build]
```

> [!TIP]
> **CI & Lint Callout:** `.github/workflows/ci.yml` pairs Ruff lint/format checks (`ruff check .`, `ruff format --check .`) with `PYTHONPATH=src` pipeline execution and `pytest -q`, and gates export deployment checks on `main` pushes.

| Step | Command | Purpose |
|---|---|---|
| Load and transform | `python src/load_duckdb.py` | Build `raw_retail_sales`, `stg_sales` and `mart_category_month` |
| Model | `python src/train_auc.py` | Write `outputs/metrics.json` |
| Export | `python src/export_tableau.py` | Write both Tableau CSVs |
| Dashboard | `python src/build_dashboard.py` | Build `docs/dashboard.html` from the exports and metrics |
| Test | `pytest -q` | Enforce the data contract |

> The workflow reads `data/raw/retail_sales_dataset.csv`, so that file must be committed to the repository for CI to pass.

---

## 🚀 Run It

### Option 1: Python

```mermaid
flowchart LR
    S1["1. load_duckdb.py"] --> S2["2. train_auc.py"]
    S2 --> S3["3. export_tableau.py"]
    S3 --> S4["4. build_dashboard.py"]
    S4 --> S5["5. pytest"]
```

Place the dataset at `data/raw/retail_sales_dataset.csv`, then from the project root:

```bash
pip install -r requirements.txt pytest   # or: pip install -e ".[dev]"
python src/load_duckdb.py
python src/train_auc.py
python src/export_tableau.py
python src/build_dashboard.py
pytest -v
```

> [!NOTE]
> **Project config lives in [`pyproject.toml`](pyproject.toml).** It declares the runtime dependencies (`duckdb`, `pandas`, `scikit-learn`, `pytest`, `ruff`), a `dev` extra for tooling, and the `pytest` and `ruff` settings, so one command sets up everything:
>
> ```bash
> pip install -e ".[dev]"
> ```
>
> The scripts under `src/` are run directly, so the project installs dependencies only and does not package any modules.

```mermaid
flowchart LR
    P[pyproject.toml] --> D["dependencies<br/>duckdb · pandas · scikit-learn"]
    P --> X["dev extra<br/>pytest · ruff"]
    P --> T1["tool.pytest<br/>testpaths = tests"]
    P --> T2["tool.ruff<br/>line length 100 · Python 3.12"]
    P --> M["metadata<br/>name · version · MIT license · author"]
```

### Option 2: Airflow in Docker

```bash
docker compose -f docker-compose-airflow.yml up --build
```

Open <http://localhost:8080>, find the Airflow login details in the container logs, and trigger the `retail_elt_pipeline` DAG.

```mermaid
flowchart LR
    D[Docker image<br/>apache/airflow 2.10.4 · Python 3.12] --> V["Project mounted at<br/>/opt/airflow/project"]
    V --> U[Airflow UI on port 8080]
    U --> G[retail_elt_pipeline DAG]
```

---

## 🗂️ Project Structure

```mermaid
flowchart TD
    root[retail-elt-pipeline/]
    root --> data[data/raw/<br/>retail_sales_dataset.csv]
    root --> src[src/]
    src --> s1[load_duckdb.py]
    src --> s2[train_auc.py]
    src --> s3[export_tableau.py]
    src --> s4[build_dashboard.py]
    root --> sql[sql/]
    sql --> q1[duckdb/01_marts.sql]
    sql --> q2[bigquery/01_marts.sql]
    root --> dags[dags/retail_elt_dag.py]
    root --> gh[.github/workflows/ci.yml]
    root --> quality[quality/<br/>contracts.yml · checks.yml]
    root --> mon[monitoring/<br/>alerts.yml · runbook.md]
    root --> tests[tests/<br/>test_contract.py · test_pipeline.py]
    root --> out[outputs/<br/>CSVs · metrics.json]
    root --> docs[docs/]
    docs --> d1[dashboard.html]
    docs --> d2[elt_dashboard.png<br/>README preview image]
    root --> f1[Dockerfile]
    root --> f2[docker-compose-airflow.yml]
    root --> f3[requirements.txt]
    root --> f5[pyproject.toml]
    root --> f4[LICENSE]
```

### BigQuery variant

`sql/bigquery/01_marts.sql` is a port of the same staging and mart logic to BigQuery SQL (replace `your_project` with your project id). It is not wired into the DAG.

---

## ⚠️ Limitations

```mermaid
flowchart TD
    L[Limitations] --> L1["Only 3 categories and 3 demographic fields"]
    L --> L2["Jan 2024 has just 2 transactions<br/>so it is a partial month"]
    L --> L3["One row per customer<br/>so no repeat-purchase analysis"]
    L --> L4["Logistic baseline only, no tuning"]
    L --> L5["BigQuery variant uses approximate median<br/>and omits the high-value flag"]
```

## 🔭 Next Steps

```mermaid
flowchart LR
    A[Today] --> B[Add features that carry signal]
    B --> C[Add a light and dark theme toggle to the dashboard]
    C --> D[Add a Tableau workbook alongside the CSV exports]
```

---

## 📄 License

This project is released under the [MIT License](LICENSE). You are free to use, modify and distribute it, provided the copyright notice is kept.

---

## 👤 Author

**Ashutosh Tembhekar**: Data Analytics Portfolio

[GitHub](https://github.com/AshutoshTembhekar) | [LinkedIn](https://www.linkedin.com/in/ashutoshtembhekar/)
````[cite: 4, 5, 6, 7, 8, 9, 10, 11]