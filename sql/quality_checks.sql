-- Each check returns check_name, failures. Pipeline fails if any failures > 0.
SELECT 'fact_not_empty' AS check_name,
  CASE WHEN COUNT(*) = 0 THEN 1 ELSE 0 END AS failures FROM fact_order_items
UNION ALL SELECT 'no_null_keys', COUNT(*) FROM fact_order_items
  WHERE order_id IS NULL OR date_key IS NULL OR product_id IS NULL OR customer_id IS NULL
UNION ALL SELECT 'no_duplicate_order_product', COUNT(*) FROM (
  SELECT order_id, product_id FROM fact_order_items
  GROUP BY order_id, product_id HAVING COUNT(*) > 1)
UNION ALL SELECT 'positive_quantity_and_price', COUNT(*) FROM fact_order_items
  WHERE quantity <= 0 OR list_price <= 0 OR net_price < 0
UNION ALL SELECT 'discount_pct_in_range', COUNT(*) FROM fact_order_items
  WHERE discount_pct < 0 OR discount_pct > 0.60
UNION ALL SELECT 'orphan_product', COUNT(*) FROM fact_order_items f
  LEFT JOIN dim_product p ON p.product_id = f.product_id WHERE p.product_id IS NULL
UNION ALL SELECT 'orphan_customer', COUNT(*) FROM fact_order_items f
  LEFT JOIN dim_customer c ON c.customer_id = f.customer_id WHERE c.customer_id IS NULL
UNION ALL SELECT 'orphan_date', COUNT(*) FROM fact_order_items f
  LEFT JOIN dim_date d ON d.date_key = f.date_key WHERE d.date_key IS NULL
UNION ALL SELECT 'promoted_rows_have_promotion', COUNT(*) FROM fact_order_items
  WHERE is_promoted = 1 AND (promotion_id IS NULL OR promotion_id = '')
UNION ALL SELECT 'revenue_reconciles', CASE WHEN ABS(
    (SELECT SUM(net_revenue) FROM fact_order_items) -
    (SELECT SUM(ROUND(quantity * list_price * (1 - discount_pct), 2)) FROM raw_order_items)
  ) > 0.01 THEN 1 ELSE 0 END;
