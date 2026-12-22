# Metric dictionary

All metrics are computed in `sql/kpis.sql` from `fact_order_items`.
Data is synthetic, generated with a fixed seed (42); no employer data is used.

| Metric | Definition | Grain | Notes |
|---|---|---|---|
| Orders | `COUNT(DISTINCT order_id)` | Period | An order can have multiple lines |
| Units | `SUM(quantity)` | Period / category | |
| Net revenue | `SUM(quantity * list_price * (1 - discount_pct))`, rounded per line | Period | After discounts, before tax/shipping |
| Gross margin | `SUM(net_revenue - quantity * unit_cost)` | Period | Product cost only; excludes fulfillment/marketing |
| Margin % | `gross_margin / net_revenue` | Period | Watch this fall during deep promotions |
| Average order value | `net_revenue / orders` | Period | |
| Promoted revenue % | Net revenue on promoted lines / total net revenue | Period | Promo dependence indicator |
| Discount depth % | `discount_amount / gross_revenue` | Period / category | Actual discount, not planned |
| Units per line | `AVG(quantity)` | Promo flag | Basket-size proxy for promo lift |
| Promoted unit % | Promoted units / total units | Category | |

## Interpretation limits
- Promoted vs not-promoted comparisons are descriptive, not causal: promotions run in specific weeks and categories, so seasonality confounds lift. A causal read needs a holdout or matched-period design (planned extension).
- Margin % uses product cost only, so it overstates true contribution margin.
- Synthetic demand was generated with a promo lift and Q4 seasonality; findings demonstrate method, not market facts.
