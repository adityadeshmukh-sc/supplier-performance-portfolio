# Supplier Performance and Purchasing Optimisation

Portfolio case study for Aditya Deshmukh. Fictional UK distributor Northstar Homeware; no employer data. All suppliers, records, costs and modeled benefits synthetic. Historical cohort: promised dates 2025-01-01 through 2025-12-31, observed through 2026-02-28. GBP excluding VAT. Reproducible seed 42.

## Shared contract
Root /workspace/supplier-performance. Python pipeline writes CSVs and SQLite. Primary fact grain is one purchase order line (line_id); receipts can be multiple per line. 8 suppliers, 24 SKUs across Kitchenware, Storage, Textiles, Lighting; ~1,200 PO lines. Supplier/product eligibility and annual capacity explicit. No claim of actual realised business impact.

Raw CSV columns:
- suppliers: supplier_id,supplier_name,country
- products: product_id,product_name,category,criticality,base_price
- supplier_products: supplier_id,product_id,quote_unit_price,freight_per_unit,annual_capacity
- purchase_orders: line_id,po_id,supplier_id,product_id,order_date,promised_date,ordered_qty,unit_price
- receipts: receipt_id,line_id,receipt_date,received_qty,rejected_qty,freight_cost,inspection_cost

Pipeline outputs outputs/line_metrics.csv/json and supplier_scorecard.csv and monthly_metrics.csv and concentration.csv; outputs/summary.json with all findings and scenario. line_metrics fields: line_id,po_id,supplier_id,supplier_name,product_id,product_name,category,criticality,order_date,promised_date,month,ordered_qty,received_qty,accepted_qty,rejected_qty,received_by_due,accepted_by_due,on_time,in_full,otif,quality_otif,lead_time_days,purchase_cost,freight_cost,inspection_cost,landed_cost,defect_handling_cost,total_cost,open_qty. on_time=any receipt by promised date; in_full=received_qty>=ordered_qty by observation cutoff; otif=received_by_due>=ordered_qty; quality_otif=accepted_by_due>=ordered_qty. Rates line-weighted except rejection rate (rejected/received), lead time only fully received lines and from order to completion. on_time explicitly first-receipt metric, not full-order delivery.

Price incurred on received units (no supplier refunds assumed). Landed cost=purchase cost+freight+inspection. Total cost adds GBP 2 handling per rejected unit; cost of rejected purchased units already in purchase cost. Effective cost per accepted unit=total_cost/accepted_qty. Do not average per-unit cost across product mix to rank suppliers. No monetised late cost in historic spend.

Scenario: annual same-SKU purchasing allocation (continuous planning quantities OK, operational rounding caveat) comparing actual ordered quantities with constrained proposed allocation. Use supplier-SKU quoted purchase+freight cost / modeled acceptable yield plus GBP2 rejection handling / yield for cost per accepted unit; handling formula (price+freight+2*reject_rate)/(1-reject_rate), no historical inspection charge in scenario (call it excluded). Rates estimated from historical supplier-level history, not causal proof. Capacity applies ordered units; demand baseline expected accepted units. Proposed demand must equal baseline for every SKU; only eligible suppliers; per supplier-SKU capacity; concentration limit 70% of expected accepted demand per supplier per SKU, exempt single-source products and flag. Optimize explicit cost/service tradeoff with documented service penalty sensitivity, OR compare a transparent feasible transfer between same-SKU suppliers and show cost premium/service benefit. Use a simple transparent transfer if optimizer would obscure learning. Report expected late units proxy based on line OTIF, explicitly not real unit-level lateness. All scenario numbers modeled, no guaranteed savings. Include capacity and product eligibility verification.

Dashboard consumes generated line_metrics.json (embedded for offline use), recomputes metrics from filtered rows, supports supplier/category/month filters, supplier comparison, trend, detailed records/export, metric definitions, clearly separate fixed annual scenario. No invented live data or savings. Source files downloadable from zip.

Workbook: README, KPI Summary, Supplier Scorecard, Monthly Trend, PO Lines, Receipts, Suppliers, Products, Supplier Products, Data Dictionary, Purchasing Scenario. Raw tables and usable Excel formulas with cached values where possible. Scenario editable controls should calculate outputs, not static illustration. Python is authoritative reproducible pipeline; SQL metrics must reconcile.

Report: evidence-led PDF/Markdown after actual outputs available. Include recommendation, trade-offs, limitations, assumptions and 30/60/90-day proposed action plan. Docs: README run instructions; data dictionary; metric definitions; learning/interview guide; CV/project description accurately says synthetic simulation. Power BI: import guide, relationships, DAX measures, report layout; no fake PBIX file.
