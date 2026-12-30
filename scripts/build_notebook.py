"""Build a portable analysis notebook without requiring a Jupyter installation.

Code cells run sequentially in one Python namespace. Outputs are captured in
notebook v4 format; native Jupyter-kernel execution is not performed here.
"""
from pathlib import Path
import base64, contextlib, html, io, json, re, uuid
ROOT = Path(__file__).resolve().parents[1]

def markdown(text):
    return {'cell_type':'markdown','id':uuid.uuid4().hex[:8],'metadata':{},'source':text}
def code(text):
    return {'cell_type':'code','id':uuid.uuid4().hex[:8],'metadata':{},'source':text,'execution_count':None,'outputs':[]}

cells=[markdown('''# Supplier Performance and Purchasing Optimisation
## Executive readout
A synthetic case study for Aditya Deshmukh: 1,200 purchase-order lines, eight suppliers and 24 products. The proposed same-SKU purchasing transfer costs **£20,311 more (+0.80%)** and reduces a **late-delivery risk proxy by 13.00%**. This is a reliability trade-off, not realised cost savings.

The fictional company, suppliers and records were generated with seed 42. The intentionally different supplier profiles make the exercise useful for learning; they do not establish real-world supplier behavior.

## Context and methods
Review a UK homeware distributor's supplier performance and assess a constrained reallocation. Historical cohort: promised delivery dates in 2025, receipts observed through 28 February 2026. Currency: GBP, excluding VAT. Grain: one purchase-order line; receipts may be split.

### Key assumptions
- OTIF requires the full ordered quantity by the promised date. It is not simply `on time AND in full eventually`.
- Rejection rate is rejected units / received units; service rates count PO lines equally.
- Rejected stock acquisition cost is already in historical purchasing cost; add £2 handling once. No supplier refunds are assumed.
- Scenario cost uses next-period quotes, freight and reject handling; it excludes inspection and inventory costs. Never subtract scenario spend directly from historical spend to claim savings.
- Scenario reliability assumes historical supplier-level rates persist. The late-risk proxy is expected accepted quantity × (1 − line OTIF), not observed late units.
- Capacity and approved product eligibility are enforced; multi-source share is capped at 70%. Single-source items are exempt and flagged.

## Reproduce
Run `python scripts/build_data.py` from the project root first. This notebook then uses the generated SQLite database and reviewed CSV/JSON files. Open it from the project root. The build script executes cells sequentially in Python and retains outputs; a native Jupyter-kernel run was not performed in the supplied environment.'''),
code('''from pathlib import Path
import sqlite3, json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
ROOT = Path.cwd()
if not (ROOT / "outputs" / "summary.json").exists():
    raise FileNotFoundError("Open/run this notebook from the supplier-performance project root.")
summary = json.loads((ROOT / "outputs/summary.json").read_text())
connection = sqlite3.connect(f"file:{ROOT / 'outputs/supplier_performance.sqlite'}?mode=ro", uri=True)
plt.rcParams.update({"figure.figsize": (10, 4.6), "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "figure.dpi": 130})
print("Source:", summary["metadata"]["classification"])
print("SQL definitions: sql/01_metrics.sql; business queries: sql/02_business_questions.sql")
'''),
markdown('''## 1. Establish the denominator
The SQL view first rolls receipts up to one row per PO line. This prevents a line with two receipt records from being counted twice. Open lines remain in the service denominator.'''),
code('''lines = pd.read_sql_query("SELECT * FROM line_metrics ORDER BY line_id", connection)
assert len(lines) == 1200 and lines.line_id.is_unique
assert (lines.otif <= lines.on_time).all() and (lines.otif <= lines.in_full).all()
assert np.allclose(lines.total_cost, lines.purchase_cost + lines.freight_cost + lines.inspection_cost + lines.defect_handling_cost)
metrics = pd.Series({
    "PO lines": len(lines), "Received units": lines.received_qty.sum(),
    "Open ordered units": lines.open_qty.sum(), "OTIF (%)": 100*lines.otif.mean(),
    "Rejected units (%)": 100*lines.rejected_qty.sum()/lines.received_qty.sum(),
    "Historical total cost (GBP)": lines.total_cost.sum()})
print(metrics.to_string(float_format=lambda x: f"{x:,.2f}"))
'''),
markdown('''## 2. Compare supplier reliability and quality
Use two separate scales for OTIF and rejection. They have different denominators; lower rejection and higher OTIF are desirable. Differences reflect the synthetic profiles. Per-unit costs across all products are not a fair supplier price ranking because product mix differs.'''),
code('''supplier_sql = """
SELECT supplier_id, supplier_name, COUNT(*) AS po_lines,
       AVG(otif) AS otif_rate,
       1.0 * SUM(rejected_qty) / NULLIF(SUM(received_qty),0) AS rejection_rate,
       SUM(total_cost) AS historical_cost
FROM line_metrics
GROUP BY supplier_id, supplier_name
ORDER BY otif_rate ASC;
"""
suppliers = pd.read_sql_query(supplier_sql, connection)
fig, axes = plt.subplots(1,2,figsize=(11,4.8),sharey=True)
axes[0].barh(suppliers.supplier_name, suppliers.otif_rate, color="#007D79")
axes[0].set_xlim(0,1); axes[0].xaxis.set_major_formatter(PercentFormatter(1))
axes[0].set_title("Full quantity by promised date")
axes[0].set_xlabel("OTIF: share of PO lines")
axes[1].barh(suppliers.supplier_name, suppliers.rejection_rate, color="#BF653D")
axes[1].set_xlim(0,.05); axes[1].xaxis.set_major_formatter(PercentFormatter(1))
axes[1].set_title("Rejected units / received units")
axes[1].set_xlabel("Unit rejection rate")
fig.suptitle("Synthetic supplier performance • 2025 promised-date cohort",y=1.02)
fig.tight_layout(); plt.show()
print(suppliers[["supplier_name","po_lines","otif_rate","rejection_rate"]].to_string(index=False, float_format=lambda x:f"{x:.3f}"))
'''),
markdown('''Reliable supplier profiles also have lower rejection in this generated example. That relationship was designed into the simulation; it is not a causal finding. Supplier-level rates include different SKU mixes and sample sizes.

## 3. Inspect monthly service
Month is the promised delivery month, preserving a stable cohort definition. Seasonal variation is part of the generator; this is a descriptive chart.'''),
code('''monthly_sql = """
SELECT month, COUNT(*) AS po_lines, AVG(otif) AS otif_rate
FROM line_metrics GROUP BY month ORDER BY month;
"""
monthly = pd.read_sql_query(monthly_sql, connection)
assert len(monthly)==12
fig, ax = plt.subplots(figsize=(10,4.2))
ax.plot(monthly.month.str[5:], monthly.otif_rate, marker="o", color="#007D79", linewidth=2)
ax.set_ylim(0,1); ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set_xlabel("Promised delivery month (2025)"); ax.set_ylabel("OTIF: share of PO lines")
ax.set_title("Monthly full-quantity delivery performance")
ax.grid(axis="y", alpha=.18); fig.tight_layout(); plt.show()
'''),
markdown('''## 4. Compare eligible suppliers for the same SKU
The scenario shifts up to 20 percentage points of expected accepted demand toward the higher-OTIF supplier, constrained by capacity and share limits. It is a transparent rule, not a mathematical optimum. Accepted demand is held constant, so poorer yield requires more purchased units.

The charts compare the same product before and after reallocation. Negative cost premiums indicate modeled cost reductions for that product only.'''),
code('''scenario = summary["scenario"]
allocations = pd.DataFrame(scenario["allocations"])
transfers = pd.DataFrame(scenario["transfers"])
assert np.allclose(allocations.groupby("product_id").baseline_accepted_qty.sum(),
                   allocations.groupby("product_id").proposed_accepted_qty.sum())
assert (allocations.proposed_ordered_qty <= allocations.annual_capacity + 1e-8).all()
assert (allocations.loc[~allocations.single_source,"proposed_share"] <= .7+1e-8).all()
transfers["premium_per_risk_proxy_unit"] = transfers.cost_premium / transfers.late_risk_units_reduced
view = transfers.sort_values("premium_per_risk_proxy_unit")
print(view[["product_id","product_name","cost_premium","late_risk_units_reduced","premium_per_risk_proxy_unit"]].to_string(index=False,float_format=lambda x:f"{x:,.2f}"))
fig, ax = plt.subplots(figsize=(10,5.2))
ax.scatter(transfers.late_risk_units_reduced, transfers.cost_premium, color="#007D79", s=50)
for row in transfers.itertuples():
    ax.annotate(row.product_id, (row.late_risk_units_reduced,row.cost_premium),xytext=(4,4),textcoords="offset points",fontsize=8)
ax.axhline(0,color="#536579",linewidth=.8)
ax.set_xlabel("Modeled reduction in late-risk proxy units")
ax.set_ylabel("Annual scenario cost premium (GBP)")
ax.yaxis.set_major_formatter(StrMethodFormatter("£{x:,.0f}"))
ax.set_title("Same-SKU transfer: cost premium versus reliability proxy")
ax.grid(alpha=.15); fig.tight_layout(); plt.show()
'''),
markdown('''## 5. Test the trade-off
A hypothetical cost per risk-proxy unit can test the decision, but it does not measure actual late-delivery losses. The full proposal's break-even value is the cost premium divided by the proxy reduction. Real approval would require a better unit-level lateness model and commercial evidence.'''),
code('''premium = scenario["proposed"]["cost"] - scenario["baseline"]["cost"]
proxy_reduction = scenario["baseline"]["late_risk_units"] - scenario["proposed"]["late_risk_units"]
print(f"Baseline scenario cost: £{scenario['baseline']['cost']:,.2f}")
print(f"Proposed scenario cost: £{scenario['proposed']['cost']:,.2f}")
print(f"Premium: £{premium:,.2f} ({premium/scenario['baseline']['cost']:.2%})")
print(f"Risk-proxy reduction: {proxy_reduction:,.2f} ({proxy_reduction/scenario['baseline']['late_risk_units']:.2%})")
print(f"Break-even hypothetical cost per risk-proxy unit: £{premium/proxy_reduction:.3f}")
print(pd.DataFrame(scenario["sensitivity"]).to_string(index=False,float_format=lambda x:f"{x:,.2f}"))
assert abs(premium - summary["scenario"]["cost_premium"]) < 1e-6
connection.close()
'''),
markdown('''## Takeaways and interview discussion
1. **Define OTIF correctly.** A split delivery can arrive partly on time and finish late. Averaging receipt-level flags gives the wrong answer.
2. **Protect the denominator.** Include open PO lines in service metrics and weight quality by received units.
3. **Compare like products.** Reallocation uses the same SKU and holds expected accepted demand constant; aggregate supplier unit prices are mix-sensitive.
4. **Show the trade-off honestly.** The modeled plan adds approximately £20.3k to purchasing cost. The 13% risk-proxy improvement is conditional on historical rates and the proxy definition.
5. **Act in stages.** Verify capacity, quotes, quality consistency, MOQ/carton rounding and delivery schedules, then pilot selected transfers. Qualify alternatives for the single-source tea pot and LED lantern.

Strict quality-adjusted OTIF requires the entire ordered quantity to be accepted by the due date. With no replacement/overdelivery in the generator, even one rejected unit can fail a line. The resulting low line success rate must not be confused with the much smaller unit rejection rate.

The package includes independent raw-record reconciliation in `tests/independent_audit.py`. This notebook is a readable companion, not a substitute for those tests or commercial validation.''')]


def build():
    import os
    os.chdir(ROOT)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    namespace={'__name__':'__main__'}
    figure_paths=[]
    execution=0
    for cell in cells:
        if cell['cell_type']!='code':continue
        execution+=1;cell['execution_count']=execution
        outputs=[]
        def capture_show(*args,**kwargs):
            for number in plt.get_fignums():
                fig=plt.figure(number); buffer=io.BytesIO();fig.savefig(buffer,format='png',bbox_inches='tight')
                png=buffer.getvalue(); figure_path=ROOT/'outputs'/f'notebook_figure_{len(figure_paths)+1}.png'
                figure_path.write_bytes(png);figure_paths.append(figure_path)
                outputs.append({'output_type':'display_data','data':{'image/png':base64.b64encode(png).decode(),'text/plain':'Matplotlib figure'},'metadata':{}})
                plt.close(fig)
        plt.show=capture_show
        stdout=io.StringIO()
        with contextlib.redirect_stdout(stdout):exec(compile(cell['source'],f'notebook_cell_{execution}','exec'),namespace)
        if stdout.getvalue():outputs.append({'output_type':'stream','name':'stdout','text':stdout.getvalue()})
        cell['outputs']=outputs
    notebook={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'},'execution_note':'Executed sequentially with Python; native Jupyter kernel unavailable.'},'nbformat':4,'nbformat_minor':5}
    # Structural validation for the emitted notebook format, without optional nbformat.
    assert all(c['cell_type'] in ['code','markdown'] and c['id'] for c in cells)
    assert all(c['execution_count'] is not None and isinstance(c['outputs'],list) for c in cells if c['cell_type']=='code')
    (ROOT/'analysis.ipynb').write_text(json.dumps(notebook,indent=1))
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Supplier performance analysis notebook</title><style>body{font:16px/1.6 system-ui;color:#123047;max-width:1050px;margin:40px auto;padding:0 24px}h1,h2,h3{line-height:1.25}h2{margin-top:36px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef4f6;padding:18px;border-radius:8px;font-size:12px}img{max-width:100%;height:auto}p{margin:14px 0}code{background:#eef4f6}details{margin:20px 0}summary{cursor:pointer;color:#007D79}</style>']
    for cell in cells:
        if cell['cell_type']=='markdown':
            for block in cell['source'].split('\n\n'):
                for line in block.split('\n'):
                    if line.startswith('#'):
                        level=len(line)-len(line.lstrip('#'));parts.append(f'<h{level}>{html.escape(line[level:].strip())}</h{level}>')
                    else:
                        text=html.escape(line);text=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',text);text=re.sub(r'`(.*?)`',r'<code>\1</code>',text);parts.append('<p>'+text+'</p>')
        else:
            parts.append('<details><summary>Inspect executed Python / SQL cell '+str(cell['execution_count'])+'</summary><pre>'+html.escape(cell['source'])+'</pre></details>')
            for o in cell['outputs']:
                if o['output_type']=='stream':parts.append('<pre>'+html.escape(o['text'])+'</pre>')
                else:parts.append('<img alt="Supplier analysis figure" src="data:image/png;base64,'+o['data']['image/png']+'">')
    parts.append('</html>');(ROOT/'outputs/notebook_preview.html').write_text(''.join(parts))
    print(f'Executed {execution} code cells; saved {len(figure_paths)} figures and notebook HTML preview.')

if __name__=='__main__':build()
