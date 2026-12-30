# Excel workbook repair — version 2

This repair addresses formula-reference errors in KPI Summary, Supplier Scorecard, Monthly Trend, Purchasing Scenario and PO Lines. It preserves the original synthetic records, metric definitions, purchasing scenario and sheet structure.

## What changed

- Table-based formula references were replaced with ordinary A1 cell references and bounded source ranges. Calculations remain editable Excel formulas.
- Summary rates now check their actual denominator before dividing. A missing denominator leaves the result blank; unexpected calculation errors are not converted into misleading zero totals with blanket `IFERROR(...,0)` wrappers.
- Mean completion lead time uses total lead-time days on completed lines divided by the number of completed lines (`SUMIFS` / `COUNTIFS`). This preserves the original completed-line definition.
- Purchasing Scenario no longer freezes its first 21 rows and three columns. Users can scroll through the entire sheet normally.
- KPI Summary's unnecessary freeze panes were removed. Currency and rejection-rate display formats were clarified.

The formulas cover the supplied 1,200 PO lines and 1,431 receipts. Editing existing records updates dependent formulas; adding records requires extending the relevant bounded ranges. The original synthetic scenario assumptions and commercial limitations still apply.

## Validation status

All 20,006 formula results matched the independently reviewed baseline after recalculation. Nine scenarios (implementation 0%, 50%, 100%; risk-proxy value £0, £2, £5) passed. A receipt rejection edit updated the KPI cost correctly and was then restored. The final formula scan found zero errors.

The saved XLSX passed 18 independent checks: source inputs and dates preserved; 12 sheets and 10 native tables retained; two native charts with 8 supplier observations and 12 monthly observations; no structured references or external links; and no frozen panes or protection on Purchasing Scenario. Currency formats and wrapped headers were reviewed in rendered previews.

Validation receipts are `outputs/workbook_verification.json` and `outputs/workbook_recalculation.json`. Microsoft Excel is not installed here: these are spreadsheet-engine recalculation and saved-file checks, not a native Microsoft Excel test.

## Rebuilding the project

The existing `scripts/build_workbook.py` is the original version-1 generator and still emits the table-reference formulas that prompted this repair. Its command-line entry point has been disabled to prevent overwriting the repaired workbook with the old formula form. Use the delivered version-2 workbook unless the generator has also been updated and validated. The data, SQL, dashboard, notebook and report workflows are separate from this Excel compatibility repair.
