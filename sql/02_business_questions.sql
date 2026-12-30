-- Run against outputs/supplier_performance.sqlite (after python scripts/build_data.py).
-- 1. Reliability, quality and lead time. No composite score with arbitrary weights.
SELECT supplier_name,line_count,ROUND(100*otif_rate,1) AS otif_pct,
 ROUND(100*rejection_rate,2) AS rejection_pct,ROUND(mean_lead_time_days,1) AS lead_days,
 ROUND(total_cost,2) AS total_cost_gbp FROM supplier_scorecard ORDER BY otif_rate DESC;
-- 2. Monthly trend. Recompute rates from line numerators, never average supplier percentages.
SELECT month,COUNT(*) AS lines,ROUND(100.0*SUM(otif)/COUNT(*),1) AS otif_pct,
 ROUND(100.0*SUM(rejected_qty)/SUM(received_qty),2) AS rejected_pct
FROM line_metrics GROUP BY month ORDER BY month;
-- 3. Like-for-like SKU cost comparisons; mixed-product averages cannot establish supplier value.
SELECT product_id,product_name,supplier_name,SUM(accepted_qty) AS accepted_qty,
 ROUND(SUM(total_cost)/SUM(accepted_qty),3) AS cost_per_accepted_unit,
 ROUND(100.0*SUM(otif)/COUNT(*),1) AS otif_pct
FROM line_metrics GROUP BY product_id,product_name,supplier_id,supplier_name ORDER BY product_id,supplier_name;
-- 4. Single-source and concentration risk (purchase spend, excluding freight/inspection).
WITH spend AS (SELECT product_id,supplier_id,SUM(purchase_cost) AS spend FROM line_metrics GROUP BY product_id,supplier_id)
SELECT product_id,COUNT(*) AS supplier_count,ROUND(MAX(spend)/SUM(spend)*100,1) AS top_supplier_spend_pct
FROM spend GROUP BY product_id HAVING COUNT(*)=1 OR MAX(spend)/SUM(spend)>.7;
-- 5. Open/short PO lines at observation cutoff. Received does not mean accepted.
SELECT line_id,supplier_name,product_name,promised_date,ordered_qty,received_qty,accepted_qty,open_qty
FROM line_metrics WHERE open_qty>0 ORDER BY promised_date,line_id;
