# Build the Power BI report

This is a **Power BI-ready kit**, not a native `.pbix` report. Power BI Desktop is not available in the build environment, so no Desktop report has been created or validated. The offline HTML dashboard and Excel workbook can be used immediately.

## 1. Import the reviewed analytical fact

1. Install/open Power BI Desktop on Windows.
2. Extract the project ZIP into a persistent folder.
3. Choose **Get data → Text/CSV** and load `outputs/line_metrics.csv`; name the query **Lines**.
4. Load `data/suppliers.csv` as **Suppliers** and `data/products.csv` as **Products**.
5. Choose **Transform data** and set IDs to text, dates to Date, quantities/flags to Whole Number, costs and lead time to Decimal Number. Treat blank `lead_time_days` as null, never zero.
6. Alternatively create a text parameter named `ProjectRoot` containing the extracted project folder and use the supplied `queries.pq` query blocks. Each block is a separate query in Advanced Editor.

The Lines table is already at one row per PO line with receipts aggregated. Do not merge raw Receipts directly into Lines or add the resulting rows to this fact. Raw receipts are available for audit; they are unnecessary for this report's measures.

## 2. Create the model

Use these active, **single-direction one-to-many** relationships:

- `Suppliers[supplier_id]` → `Lines[supplier_id]`
- `Products[product_id]` → `Lines[product_id]`
- `Calendar[Date]` → `Lines[promised_date]`

Create the Calendar calculated table from `measures.dax`, mark it as a date table on Date, and sort MonthLabel by MonthNumber. It deliberately spans the promised-date cohort, calendar 2025.

Use supplier and product fields from their dimension tables in slicers; use Calendar for dates. Hide duplicated supplier/product labels in Lines to avoid ambiguous filtering conventions. Hide numeric flags from report view after creating the measures. Keep `line_id`, `po_id` and raw audit fields available in a drill-through/details page.

There is no active order-date or receipt-date relationship in this report. The month is always the promised month. The observation cutoff remains 28 February 2026 even when a slicer restricts promised months.

## 3. Add measures and formatting

Copy each measure from `measures.dax` separately using **New measure**. Copy Calendar separately using **New table**. The file is a collection of DAX definitions, not a script that Power BI runs in one paste.

- Rates: percentage, one decimal place.
- Costs: GBP currency, two decimals in detail; compact units on cards.
- Counts/units: whole numbers.
- Lead time: one decimal place, calendar days.
- Cost per accepted unit: £0.00.

Keep rates blank when their denominator is zero. Add sample size next to supplier rates. Never average the rate columns in `supplier_scorecard.csv`; that file is a static reconciliation output, not the interactive fact.

## 4. Build the report

### Page 1 — Supplier overview

Top slicers: supplier, product category, promised month. Top cards: PO Lines, OTIF %, Rejection %, Total Modelled Cost. Add an explicit **Synthetic portfolio data · promised dates Jan–Dec 2025 · receipts through 28 Feb 2026** note.

- Horizontal bars: Suppliers[supplier_name] by OTIF %, with PO Lines and Quality OTIF % in tooltips.
- Line chart: Calendar[MonthLabel] by OTIF % and Quality OTIF %. Keep all 12 months on the axis; blank remains blank when a filter has no lines.
- Matrix: supplier, PO Lines, OTIF %, First Receipt On Time %, Rejection %, Completed Lines, Mean Lead Time Days, Total Modelled Cost.

### Page 2 — Purchasing and dependency

- Category and product slicers.
- Bar chart: supplier by Total Modelled Cost for the selected product/category.
- Product-level matrix: product, supplier, Ordered Units, Supplier Share of Product Units %.
- Flag products with a high single-supplier share for investigation; a 70% display threshold is an assumed planning rule, not an external benchmark.
- Add supplier-country details from the Suppliers dimension if useful.
- Display the fixed annual scenario as a clearly labelled separate page or text/table imported from `outputs/scenario_allocations.csv`, `outputs/scenario_transfers.csv` and `outputs/scenario_sensitivity.csv`. It is not affected by historical report slicers unless you implement and test a dynamic model. Do not label it as realized savings.

### Page 3 — Line audit

Table: line_id, po_id, supplier, product, promised date, ordered, received, rejected, received_by_due, accepted_by_due, OTIF, quality_otif, open units, lead_time_days, total_cost.

Add drill-through by supplier or product and a back button. This makes the aggregate measures traceable to their records.

## 5. Conditional formatting

Use one consistent delivery colour scale, with a labelled reference threshold only if you deliberately set one. For rejection rate, lower is better. Avoid colouring the most expensive supplier red without controlling for product mix. Tables should show actual percentages and numbers alongside colour so the report is accessible without colour interpretation.

## 6. Reconcile before publishing

With no filters, compare card totals against `outputs/summary.json` and `outputs/supplier_scorecard.csv`. Check one supplier, one category and one month against an independent CSV/Excel filter. Verify that OTIF uses the whole order quantity delivered by the promised date; it must not equal a simple AND of first-receipt-on-time and eventual in-full.

For a split receipt, confirm one PO line is counted once. A rejected unit changes quality-adjusted OTIF and rejection rate, not physical OTIF. Open lines remain in the service denominator but do not get a fabricated zero lead time.

Save as `Supplier_Performance.pbix` only after these checks pass. Then export screenshots/PDF for your portfolio. Publishing to Power BI Service and its sharing permissions remain separate actions for your own account.
