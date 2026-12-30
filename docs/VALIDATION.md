# Delivery validation

- Data pipeline: 14 automated tests passed, including split receipts, same-day delivery, open lines, cutoff exclusion, rejected units, cost arithmetic and allocation feasibility.
- Independent audit: 31 checks passed, recomputing all 1,200 line metrics from source CSVs and independently checking scenario costs, demand, capacity, eligibility and concentration.
- Browser dashboard: Node syntax and execution checks passed; full-population KPI reconciliation, weighted rates, supplier/category/date intersection, no-data behavior and detail search passed. Chromium could not launch within the sandbox; browser rendering, mobile layout and actual download interaction remain unverified. The supplied Playwright QA script is ready to run locally.
- Workbook v2: 12 sheets, 10 tables and 2 charts preserved. All 20,006 formulas recalculated and reconciled. Nine scenario cases and a changed receipt passed. Eighteen independent saved-file checks passed with no formula errors. Purchasing Scenario is unfrozen. Native Microsoft Excel was unavailable; see WORKBOOK_REPAIR.md.
- Notebook: code cells executed sequentially in Python with saved tables and chart outputs. Native Jupyter-kernel execution was unavailable; this is explicitly stated in the notebook. A readable HTML companion is included.
- Report: five-page PDF generated from reviewed Markdown; rendered pages sampled for readability and tables. Figures retained in the notebook and dashboard.
- Power BI: M import queries, DAX and report-build guide supplied; not executed in Power BI Desktop. No native PBIX included.

All data are synthetic. Results describe this generated scenario, not actual commercial benefits. Re-run tests and update narrative claims if data or assumptions change.
