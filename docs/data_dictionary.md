# Data dictionary

All records are synthetic. Dates are ISO YYYY-MM-DD, currency GBP excluding VAT, quantities units. Observation cutoff is 2026-02-28; the cohort is promised dates in 2025. CSVs use UTF-8. Empty completion lead times mean incomplete, not zero.

## Relationships

`Suppliers 1 → many Purchase orders; Products 1 → many Purchase orders; Purchase orders (line_id) 1 → many Receipts.` Supplier Products is the eligible supplier–SKU bridge with a unique composite key. The analytical line_metrics fact aggregates receipts first and has one row per line_id.

## data/suppliers.csv — 8 rows

| Field | Meaning |
|---|---|
| `supplier_id` | Text primary key; fictional supplier identifier. |
| `supplier_name` | Fictional display name. |
| `country` | Fictional supplier country; not a risk or quality ranking. |

## data/products.csv — 24 rows

| Field | Meaning |
|---|---|
| `product_id` | Text primary key / SKU. |
| `product_name` | Fictional homeware description. |
| `category` | Kitchenware, Storage, Textiles or Lighting. |
| `criticality` | High or Standard; illustrative master-data classification. |
| `base_price` | GBP synthetic reference price used to generate quotes; not a transaction price. |

## data/supplier_products.csv — 46 rows

| Field | Meaning |
|---|---|
| `supplier_id` | Supplier foreign key; part of composite key. |
| `product_id` | Product foreign key; part of composite key. |
| `quote_unit_price` | GBP quoted purchase price per ordered unit for planning. |
| `freight_per_unit` | GBP quoted freight per ordered unit for planning. |
| `annual_capacity` | Annual maximum ordered units for this supplier–SKU; synthetic planning constraint. |

## data/purchase_orders.csv — 1,200 rows

| Field | Meaning |
|---|---|
| `line_id` | Text primary key; one purchase-order line. |
| `po_id` | Purchase-order identifier; not the analytical grain. |
| `supplier_id` | Supplier foreign key. |
| `product_id` | Product foreign key; pair must be eligible. |
| `order_date` | ISO calendar date order placed; can precede the promised-date cohort. |
| `promised_date` | ISO contractual delivery date; determines 2025 cohort and month. |
| `ordered_qty` | Positive integer ordered units. |
| `unit_price` | GBP PO price per received unit invoiced in the historical model. |

## data/receipts.csv — 1,431 rows

| Field | Meaning |
|---|---|
| `receipt_id` | Text primary key; one receipt event. |
| `line_id` | PO-line foreign key; multiple receipts may reference one line. |
| `receipt_date` | ISO actual physical receipt date. |
| `received_qty` | Positive integer physically received units. |
| `rejected_qty` | Integer rejected units within this receipt; 0 ≤ rejected ≤ received. |
| `freight_cost` | GBP cost assigned to this receipt event. |
| `inspection_cost` | GBP inspection cost assigned to this receipt event. |

## outputs/line_metrics.csv — 1,200 rows

The same records are supplied as line_metrics.json for the dashboard.

| Field | Meaning |
|---|---|
| `line_id` | PO-line primary key, unique across the fact. |
| `po_id` | Parent purchase-order identifier. |
| `supplier_id` | Supplier foreign key. |
| `supplier_name` | Denormalised fictional supplier name. |
| `product_id` | Product/SKU foreign key. |
| `product_name` | Denormalised product description. |
| `category` | Product category. |
| `criticality` | Illustrative High/Standard classification. |
| `order_date` | Calendar order date. |
| `promised_date` | Calendar promise date and report cohort date. |
| `month` | YYYY-MM promised month. |
| `ordered_qty` | PO ordered units. |
| `received_qty` | Physical units received by cutoff. |
| `accepted_qty` | Received minus rejected units by cutoff. |
| `rejected_qty` | Rejected units by cutoff. |
| `received_by_due` | Physical units received on/before promised date. |
| `accepted_by_due` | Accepted units received on/before promised date. |
| `on_time` | 0/1 flag: a positive first receipt was on/before promise. |
| `in_full` | 0/1 flag: total received by cutoff ≥ ordered. |
| `otif` | 0/1 flag: received_by_due ≥ ordered. |
| `quality_otif` | 0/1 flag: accepted_by_due ≥ ordered. |
| `lead_time_days` | Calendar days order-to-completion; null if incomplete. |
| `purchase_cost` | GBP received_qty × PO unit_price. |
| `freight_cost` | GBP sum of receipt freight. |
| `inspection_cost` | GBP sum of receipt inspection. |
| `landed_cost` | GBP purchase + freight + inspection. |
| `defect_handling_cost` | GBP rejected_qty × £2 assumed handling. |
| `total_cost` | GBP landed + defect handling. |
| `open_qty` | max(ordered_qty − received_qty, 0). |

## Aggregated and scenario outputs

| File | Grain | Meaning |
|---|---|
| `supplier_scorecard.csv` | One supplier (8 rows) | Sums, line-weighted delivery rates, unit-weighted rejection rate and completed-line lead-time statistics. |
| `monthly_metrics.csv` | One promised month (12 rows) | Same measures by promised month. |
| `concentration.csv` | One SKU (24 rows) | Supplier count, largest supplier by purchase-spend share, total purchase cost and single-source flag. This spend denominator differs from the scenario accepted-unit share. |
| `scenario_allocations.csv` | Eligible supplier–SKU pair (46 rows) | Quote, freight, capacity, historical supplier rejection/yield/OTIF assumptions, baseline/proposed ordered and expected accepted units, shares, cost and late-risk proxy. |
| `scenario_transfers.csv` | One proposed SKU transfer (22 rows) | Source/target suppliers, moved expected accepted units, cost premium, proxy reduction, capacity limitation and the quote/rate/capacity inputs needed for the Excel scenario. |
| `scenario_sensitivity.csv` | One assumed disruption value (5 rows) | Hypothetical £0/£1/£2/£5/£10 per proxy unit, gross modeled benefit and net benefit after premium. |
| `summary.json` | Structured project snapshot | Metadata, totals, supplier/monthly/product findings, scenario allocations/transfers, assumptions and check results. |
| `supplier_performance.sqlite` | Relational database | Raw tables and analytical SQL views. |
| `validation.json` | Check name | Boolean checks for historical data and scenario feasibility. |

## Scenario field interpretation

- `yield_rate = 1 − rejection_rate`; these rates are historical supplier-wide assumptions, not SKU forecasts.
- `baseline_accepted_qty` and `proposed_accepted_qty` are expected accepted units; `demand_accepted_qty` is total expected accepted demand for the SKU.
- `baseline_share` / `proposed_share` use expected accepted units within the SKU. `capacity_utilisation` uses proposed ordered units divided by annual capacity.
- `cost_per_accepted_unit = (quote_unit_price + freight_per_unit + 2 × rejection_rate) / yield_rate`; inspection is excluded.
- `baseline_late_risk_units` / `proposed_late_risk_units` use expected accepted units × (1 − line OTIF rate). These are proxies, not observed late units.
- `single_source` exempts P006/P024 from the 70% concentration cap; it does not remove their supply risk.
- Continuous scenario quantities require operational rounding and a new constraint check before execution.

See metric_definitions.md for denominator rules and management_report.md for the decision implications.
