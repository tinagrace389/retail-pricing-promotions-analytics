-- KPI views. Definitions: docs/metric_dictionary.md
DROP VIEW IF EXISTS vw_weekly_kpis;
DROP VIEW IF EXISTS vw_category_kpis;
DROP VIEW IF EXISTS vw_promo_effectiveness;
DROP VIEW IF EXISTS vw_kpi_summary;

CREATE VIEW vw_kpi_summary AS
SELECT
  COUNT(DISTINCT order_id) AS orders,
  SUM(quantity) AS units,
  ROUND(SUM(net_revenue), 2) AS net_revenue,
  ROUND(SUM(gross_margin), 2) AS gross_margin,
  ROUND(100.0 * SUM(gross_margin) / NULLIF(SUM(net_revenue), 0), 2) AS margin_pct,
  ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
  ROUND(100.0 * SUM(CASE WHEN is_promoted = 1 THEN net_revenue ELSE 0 END)
        / NULLIF(SUM(net_revenue), 0), 2) AS promoted_revenue_pct,
  ROUND(100.0 * SUM(discount_amount) / NULLIF(SUM(gross_revenue), 0), 2) AS discount_depth_pct,
  COUNT(DISTINCT customer_id) AS customers
FROM fact_order_items;

CREATE VIEW vw_weekly_kpis AS
SELECT d.week_start,
  COUNT(DISTINCT f.order_id) AS orders,
  SUM(f.quantity) AS units,
  ROUND(SUM(f.net_revenue), 2) AS net_revenue,
  ROUND(100.0 * SUM(f.gross_margin) / NULLIF(SUM(f.net_revenue), 0), 2) AS margin_pct,
  ROUND(100.0 * SUM(CASE WHEN f.is_promoted = 1 THEN f.net_revenue ELSE 0 END)
        / NULLIF(SUM(f.net_revenue), 0), 2) AS promoted_revenue_pct
FROM fact_order_items f JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.week_start ORDER BY d.week_start;

CREATE VIEW vw_category_kpis AS
SELECT p.category,
  COUNT(DISTINCT f.order_id) AS orders,
  SUM(f.quantity) AS units,
  ROUND(SUM(f.net_revenue), 2) AS net_revenue,
  ROUND(100.0 * SUM(f.gross_margin) / NULLIF(SUM(f.net_revenue), 0), 2) AS margin_pct,
  ROUND(100.0 * SUM(f.discount_amount) / NULLIF(SUM(f.gross_revenue), 0), 2) AS discount_depth_pct,
  ROUND(100.0 * SUM(CASE WHEN f.is_promoted = 1 THEN f.quantity ELSE 0 END)
        / NULLIF(SUM(f.quantity), 0), 2) AS promoted_unit_pct
FROM fact_order_items f JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.category ORDER BY net_revenue DESC;

CREATE VIEW vw_promo_effectiveness AS
SELECT CASE WHEN is_promoted = 1 THEN 'Promoted' ELSE 'Not promoted' END AS promo_flag,
  COUNT(DISTINCT order_id) AS orders,
  SUM(quantity) AS units,
  ROUND(AVG(quantity), 3) AS units_per_line,
  ROUND(SUM(net_revenue), 2) AS net_revenue,
  ROUND(AVG(net_price), 2) AS avg_net_price,
  ROUND(100.0 * SUM(gross_margin) / NULLIF(SUM(net_revenue), 0), 2) AS margin_pct
FROM fact_order_items GROUP BY is_promoted ORDER BY is_promoted DESC;
