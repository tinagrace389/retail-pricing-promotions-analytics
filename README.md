# Retail pricing and promotions analytics

A small warehouse and KPI layer for retail orders and promotions. I built it to answer one question: do promotions make money, or do they just sell more units at a worse margin?

The data is synthetic. I generated it with a fixed seed so the numbers below can be reproduced. Nothing here uses data from my job, and the results say something about the method, not about any real market.

![Net revenue by month](charts/revenue_by_month.svg)
![Net revenue by category](charts/revenue_by_category.svg)

## What I found

38,944 orders, 85,950 units, $7.20M net revenue, 42.4% gross margin, $184.94 average order value.

Promoted items average 1.86 units per line, compared with 1.43 for items that were not promoted. So promotions do increase basket size. The margin tells the other half of the story: 29.8% on promoted items, 45.0% on everything else. That is about 15 points of margin given up.

Promoted revenue is 17.2% of the total, and the average discount is 4.6%. Promotions matter here, but they are not most of the business.

By category, Electronics brings in the most revenue ($2.53M) at 35.0% margin. Beauty is much smaller ($1.07M) but earns 55.9%. I would not apply the same discount rules to both.

December revenue is $756K against $541K in February, so there is clear Q4 seasonality. That is also why I would not call the promotion result causal. Promotions run in specific weeks, and the season is mixed into the comparison. A holdout test would be the next step.

## How it works

1. `src/pipeline.py` generates the synthetic data and loads a raw table.
2. SQL builds a star schema: `fact_order_items` (one row per order and product) plus date, product, customer, and promotion dimensions.
3. KPI views in `sql/kpis.sql` produce the summary, weekly, category, and promotion tables in `outputs/`.
4. Ten checks in `sql/quality_checks.sql` run before anything is published. They cover null keys, duplicates, orphan dimension keys, discount range, and a reconciliation of net revenue between the raw and fact tables. If a check fails, the pipeline exits with an error.
5. The script also writes the two charts above as SVG files.

Metric definitions are in [docs/metric_dictionary.md](docs/metric_dictionary.md). Notes on the design choices are in [docs/architecture.md](docs/architecture.md).

## Running it

```bash
python3 src/pipeline.py
python3 tests/test_pipeline.py
```

Python 3.10 or newer. No packages to install, it only uses the standard library and SQLite. It takes a few seconds.

## What I would do next

- A Tableau and Power BI dashboard on the KPI tables, with a weekly business review view.
- Rebuild the models in dbt, with tests and generated docs.
- Incremental loads instead of rebuilding everything, plus a check on data freshness.
- A promotion holdout design, so the lift number means something causal.
