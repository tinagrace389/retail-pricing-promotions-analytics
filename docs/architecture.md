# Architecture notes

The flow is simple on purpose:

1. Python generates synthetic products, customers, promotions, and order lines.
2. Order lines land in `raw_order_items` as they are.
3. One SQL step builds `fact_order_items` and the dimension tables.
4. KPI views read from the fact table and write CSV and JSON files to `outputs/`.
5. Quality checks run against the fact table. The pipeline stops if any of them fail.
6. Charts are written as SVG files from the monthly and category KPIs.

## Choices I made

The fact table has one row per order and product. That grain is enforced with a primary key, and there is a check for duplicates on top of it.

Raw data is never edited. Net price, revenue, margin, and the promotion flag are all calculated in the SQL that builds the fact table, so there is one place to look if a number seems off.

KPI definitions live in `sql/kpis.sql`, not in a dashboard. The dashboard, when I build it, should only display numbers that are defined here.

I used SQLite and the Python standard library so anyone can clone this and run it without installing anything. The SQL is plain enough to move to DuckDB, Postgres, or Snowflake with small changes.

## Known limits

Full rebuild every run. That is fine at this size, but a real version would load incrementally and check that data arrived on time.

The promotion comparison is descriptive. Promotions run in certain weeks, so seasonality affects the result. The metric dictionary explains this in more detail.
