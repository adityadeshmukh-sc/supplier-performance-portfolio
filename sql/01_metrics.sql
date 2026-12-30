-- SQLite 3. Synthetic Northstar Homeware case. Promised-date cohort, observed to 2026-02-28.
-- Aggregate receipts BEFORE joins so split deliveries do not duplicate PO lines or ordered quantities.
DROP VIEW IF EXISTS supplier_scorecard;
DROP VIEW IF EXISTS line_metrics;
CREATE VIEW line_metrics AS
WITH receipts_scoped AS (
 SELECT r.*, p.promised_date,
 SUM(r.received_qty) OVER (PARTITION BY r.line_id ORDER BY r.receipt_date,r.receipt_id ROWS UNBOUNDED PRECEDING) AS cumulative_received
 FROM receipts r JOIN purchase_orders p ON p.line_id=r.line_id
 WHERE r.receipt_date <= '2026-02-28'
), receipt_rollup AS (
 SELECT r.line_id, SUM(r.received_qty) AS received_qty,
 SUM(r.received_qty-r.rejected_qty) AS accepted_qty,SUM(r.rejected_qty) AS rejected_qty,
 SUM(CASE WHEN r.receipt_date<=r.promised_date THEN r.received_qty ELSE 0 END) AS received_by_due,
 SUM(CASE WHEN r.receipt_date<=r.promised_date THEN r.received_qty-r.rejected_qty ELSE 0 END) AS accepted_by_due,
 MIN(r.receipt_date) AS first_receipt,
 MIN(CASE WHEN r.cumulative_received>=p.ordered_qty THEN r.receipt_date END) AS completion_date,
 SUM(r.freight_cost) AS freight_cost,SUM(r.inspection_cost) AS inspection_cost
 FROM receipts_scoped r JOIN purchase_orders p ON p.line_id=r.line_id GROUP BY r.line_id
), base AS (
 SELECT p.line_id,p.po_id,p.supplier_id,s.supplier_name,p.product_id,d.product_name,d.category,d.criticality,
 p.order_date,p.promised_date,SUBSTR(p.promised_date,1,7) AS month,p.ordered_qty,
 COALESCE(r.received_qty,0) AS received_qty, COALESCE(r.accepted_qty,0) AS accepted_qty,
 COALESCE(r.rejected_qty,0) AS rejected_qty,COALESCE(r.received_by_due,0) AS received_by_due,
 COALESCE(r.accepted_by_due,0) AS accepted_by_due,
 CASE WHEN r.first_receipt<=p.promised_date THEN 1 ELSE 0 END AS on_time,
 CASE WHEN r.received_qty>=p.ordered_qty THEN 1 ELSE 0 END AS in_full,
 CASE WHEN r.received_by_due>=p.ordered_qty THEN 1 ELSE 0 END AS otif,
 CASE WHEN r.accepted_by_due>=p.ordered_qty THEN 1 ELSE 0 END AS quality_otif,
 CASE WHEN r.received_qty>=p.ordered_qty THEN JULIANDAY(r.completion_date)-JULIANDAY(p.order_date) END AS lead_time_days,
 ROUND(COALESCE(r.received_qty,0)*p.unit_price,2) AS purchase_cost,
 ROUND(COALESCE(r.freight_cost,0),2) AS freight_cost,ROUND(COALESCE(r.inspection_cost,0),2) AS inspection_cost,
 ROUND(2*COALESCE(r.rejected_qty,0),2) AS defect_handling_cost,
 MAX(0,p.ordered_qty-COALESCE(r.received_qty,0)) AS open_qty
 FROM purchase_orders p JOIN suppliers s ON s.supplier_id=p.supplier_id
 JOIN products d ON d.product_id=p.product_id LEFT JOIN receipt_rollup r ON r.line_id=p.line_id
 WHERE p.promised_date BETWEEN '2025-01-01' AND '2025-12-31'
)
SELECT line_id,po_id,supplier_id,supplier_name,product_id,product_name,category,criticality,order_date,promised_date,month,
ordered_qty,received_qty,accepted_qty,rejected_qty,received_by_due,accepted_by_due,on_time,in_full,otif,quality_otif,lead_time_days,
purchase_cost,freight_cost,inspection_cost,ROUND(purchase_cost+freight_cost+inspection_cost,2) AS landed_cost,
defect_handling_cost,ROUND(purchase_cost+freight_cost+inspection_cost+defect_handling_cost,2) AS total_cost,open_qty
FROM base;
CREATE VIEW supplier_scorecard AS
SELECT supplier_id,supplier_name,COUNT(*) AS line_count,SUM(ordered_qty) AS ordered_qty,SUM(received_qty) AS received_qty,
SUM(accepted_qty) AS accepted_qty,SUM(rejected_qty) AS rejected_qty,SUM(open_qty) AS open_qty,
AVG(on_time) AS on_time_rate,AVG(in_full) AS in_full_rate,AVG(otif) AS otif_rate,AVG(quality_otif) AS quality_otif_rate,
1.0*SUM(rejected_qty)/NULLIF(SUM(received_qty),0) AS rejection_rate,
AVG(lead_time_days) AS mean_lead_time_days,SUM(purchase_cost) AS purchase_cost,SUM(freight_cost) AS freight_cost,
SUM(inspection_cost) AS inspection_cost,SUM(landed_cost) AS landed_cost,SUM(defect_handling_cost) AS defect_handling_cost,
SUM(total_cost) AS total_cost,1.0*SUM(total_cost)/NULLIF(SUM(accepted_qty),0) AS effective_cost_per_accepted_unit
FROM line_metrics GROUP BY supplier_id,supplier_name;
