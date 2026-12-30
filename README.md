# Supplier Performance and Purchasing Optimisation

**Aditya Deshmukh · Portfolio case study · SQL / Excel / Python / Power BI-ready**

A fictional UK homeware distributor must decide whether better supplier reliability justifies higher purchasing costs. This project evaluates delivery, quality, cost and supplier dependency, then compares a feasible same-SKU purchasing allocation with its baseline.

**All suppliers, transactions, capacity assumptions and benefits are synthetic. No real employer records or realised savings are represented.** The case covers purchase-order lines promised during 2025, observed through 28 February 2026, in GBP excluding VAT. The seed is 42.

## Open the finished work

- [Portfolio overview](index.html): recruiter-facing summary and links to the deliverables.

- [Excel workbook — repaired version 2](outputs/Supplier_Performance_Portfolio.xlsx): supplier scorecards, line/receipt audit data, trends and editable purchasing scenario controls.
- [Interactive dashboard](dashboard/index.html): open the HTML file in a browser; it works offline without a server, login or external data connection.
- [Management report — PDF](outputs/Management_Report.pdf): five pages of findings, recommendations, sensitivity and limitations; [Markdown source](docs/management_report.md) is also included.
- [Power BI build kit](powerbi/BUILD_GUIDE.md): import queries, relationships, DAX measures and report layout. **No native PBIX is included or claimed as validated.**
- [Analysis notebook](analysis.ipynb): SQL and Python walkthrough with saved tables and charts; [readable HTML copy](outputs/notebook_preview.html). Cells executed sequentially in Python; not validated in a native Jupyter kernel.

## What the analysis finds

The generated history contains **1,200 PO lines, 1,431 receipts, 8 suppliers and 24 SKUs**. Physical OTIF is 60.3%, while first-receipt-on-time is 76.9%; partial deliveries explain why those definitions differ. Rejected units represent 3.38% of receipts.

The proposed annual allocation costs **£20.3k more (+0.80%)** and reduces a modeled late-risk exposure proxy by **13.0%**, preserving expected accepted demand per SKU and respecting modeled capacity. This is a cost–service trade-off, not an achieved saving. The full plan breaks even at a hypothetical **£1.73 per avoided proxy unit**. The management report recommends validating targeted transfers rather than approving the whole change automatically.

The strict quality-adjusted OTIF rate is 5.7% because even one rejected unit causes a line to fail and the generator does not supply replacement over-deliveries. It is not a 94.3% product defect rate.

## Project contents

| Folder | Purpose |
|---|---|
| `data/` | Five raw CSV tables: suppliers, products, eligible supplier quotes/capacity, PO lines and receipts |
| `sql/` | Metric views and decision queries |
| `scripts/` | Reproducible data, workbook and dashboard builders |
| `outputs/` | SQLite database, reviewed CSV/JSON outputs, Excel workbook and validation results |
| `dashboard/` | Self-contained browser dashboard, source template and QA scripts/results |
| `powerbi/` | Desktop import instructions, Power Query and DAX |
| `docs/` | Management report, definitions and dictionary |
| `tests/` | Metric edge-case tests and independent audit |

## Live dashboard hosting

This repository is ready for GitHub Pages using the main branch and root folder. Once Pages is enabled in repository settings, the root page links to the self-contained dashboard and work products.

## Reproduce the analytical outputs

Use Python 3.10+ with the packages in `requirements.txt`. From the extracted project root:

```bash
python -m pip install -r requirements.txt
python scripts/build_data.py
python -m unittest discover -s tests -p 'test_*.py'
python tests/independent_audit.py
python scripts/build_dashboard.py
python scripts/build_notebook.py
python scripts/build_report.py
```

The pipeline overwrites generated files in `data/` and `outputs/`; retain a copy before making manual edits. Builds use the project directory derived from each script, so they do not depend on a particular absolute path. Opening the completed workbook or dashboard needs no Python installation.

The report and portfolio prose describe the included seed-42 snapshot. If you change the generator, cohort or definitions, rebuild the outputs and then review/update the report and README findings; narrative text is not automatically guaranteed to match new data. The prebuilt report is part of the reviewed deliverable.

### Query SQLite

Open `outputs/supplier_performance.sqlite` in DB Browser for SQLite or another SQLite client. The `line_metrics` view is the authoritative analytical grain. Run queries from `sql/02_business_questions.sql` to inspect service, cost and dependency. Rebuilding the pipeline runs `sql/01_metrics.sql` against fresh source tables.

### Use the workbook

The included workbook is repaired version 2. See [repair details](docs/WORKBOOK_REPAIR.md). The original workbook generator is retained for reference with its entry point disabled; it must not overwrite this version. Other analytical outputs remain reproducible with the commands above.

Start with its START HERE and KPI Summary sheets. Filter PO Lines to trace aggregates to individual lines and Receipts to see split deliveries. On Purchasing Scenario, edit the highlighted implementation control and review cost, risk, capacity and concentration checks together. Partial implementation may retain baseline concentration breaches even when the full proposal passes. Scenario costs use a different basis from historical cost; the definitions explain why.

### Use Power BI

Follow `powerbi/BUILD_GUIDE.md` on a machine with Power BI Desktop. Use the line-level CSV as the fact table and Suppliers/Products as dimensions. Add the provided Calendar and measures. Reconcile the unfiltered totals and selected slices before saving a PBIX or publishing screenshots.

## Analytical design

- Aggregate receipts to PO line before calculating delivery metrics; partial receipts must not double-count an order line.
- OTIF requires all physical units by the promised date. First-receipt-on-time and eventual in-full are separate measures.
- Calculate rejection rates from total rejected / total received units, and service rates from qualifying / total lines.
- Keep incomplete lead times null; report completion lead time on completed lines.
- Compare cost across suppliers for the same SKU, not through product-mix-biased supplier averages.
- Preserve expected accepted demand per SKU; enforce supplier eligibility, annual ordered-unit capacity and an assumed 70% concentration cap on multi-source items.
- Label the service proxy, scenario cost exclusions and hypothetical disruption valuations explicitly.

See [metric definitions](docs/metric_definitions.md) and the [data dictionary](docs/data_dictionary.md) for the precise contracts.

## Validation and limits

`outputs/validation.json` records historical and scenario checks. `tests/test_data.py` tests meaningful delivery/cost edge cases. `outputs/independent_audit.json` records a separate reconciliation against raw data. Dashboard JavaScript calculations, filters, empty states and exports' source selection passed non-browser checks. Full browser rendering/download/mobile checks were blocked by Chromium's sandbox launch failure and remain unverified. Run `python dashboard/qa_dashboard.py` with Playwright and Chromium available to perform them. All 20,006 workbook formulas were recalculated and reconciled; nine scenario cases and a raw receipt change passed, followed by 18 saved-file checks. Native Microsoft Excel and Power BI rendering were not executed. The PDF was rendered and sampled for readability. See `docs/VALIDATION.md`.

Supplier histories, cost assumptions and capacities are fabricated for learning; there is no causal or statistical claim about real suppliers. Commercial terms, MOQ/carton rounding, capacity confirmation, credits, working-day calendars, inventory holding, tariffs, FX and disruption costs would need validation before a real sourcing decision. Fractional scenario units are annual planning quantities, not executable purchase orders.

## Present it honestly

Use “synthetic procurement case study” and “modeled cost–service trade-off” in applications. Explain your contribution, assumptions and validation. Only claim a completed Power BI dashboard after you have built and checked it in Desktop. 
