"""Build an offline dashboard from reviewed, generated case-study outputs."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main():
    lines = json.loads((ROOT / 'outputs/line_metrics.json').read_text())
    if isinstance(lines, dict):
        lines = lines.get('rows', lines.get('lines', lines.get('data')))
    if not isinstance(lines, list):
        raise ValueError('line_metrics.json must contain an array of line metric records')
    summary = json.loads((ROOT / 'outputs/summary.json').read_text())
    data = {'lines': lines, 'summary': summary}
    s = summary.get('scenario')
    if s:
        names = {r['supplier_id']: r['supplier_name'] for r in lines}
        rows = []
        for t in sorted(s['transfers'], key=lambda t: -t['late_risk_units_reduced']):
            rows.append({'Product': t['product_name'], 'From': names[t['from_supplier']], 'To': names[t['to_supplier']], 'Accepted units shifted': f"{t['accepted_units_transferred']:,.0f}", 'Cost change': f"£{t['cost_premium']:,.0f}", 'Proxy risk reduction': f"{t['late_risk_units_reduced']:,.0f}", 'Capacity constrained': 'Yes' if t['capacity_limited'] else 'No'})
        data['scenario_display'] = {
            'title': 'A service improvement comes with a purchasing premium.',
            'description': 'Compare the current annual allocation with a feasible shift toward higher-OTIF suppliers for the same products. Expected accepted demand is preserved for each SKU.',
            'cards': [
                {'label': 'Modeled annual cost premium', 'value': f"£{s['cost_premium']:,.0f}", 'note': f"+{s['cost_premium_pct']*100:.2f}% against the scenario baseline"},
                {'label': 'Modeled late-risk exposure reduction', 'value': f"{s['late_risk_reduction_pct']*100:.1f}%", 'note': f"{s['late_risk_units_reduced']:,.0f} fewer proxy risk units"},
                {'label': 'Break-even loss assumption', 'value': f"£{s['break_even_cost_per_late_risk_unit']:.2f}", 'note': 'Per proxy risk unit avoided; not measured savings'}
            ],
            'notes': [
                f"Annual scenario cost: £{s['baseline']['cost']:,.0f} baseline → £{s['proposed']['cost']:,.0f} proposed. These are forward planning costs, not the historical acquisition cost above.",
                f"The same {s['baseline']['expected_accepted_qty']:,.0f} expected accepted units are retained. Shift up to 20 percentage points of each SKU’s demand; eligible suppliers and annual supplier–SKU capacities apply.",
                'Late-risk exposure is expected accepted units × (1 − supplier line OTIF). It is a planning proxy, not observed unit lateness, and assumes historical supplier rates remain stable.',
                'Planning cost includes quotes, freight and £2 defect handling; it excludes inspection, holding, tariffs, financing and disruption losses. No realised savings are claimed.',
                'Each multi-source SKU stays within a 70% supplier share cap. Tea pot (P006) and LED lantern (P024) remain single-source and need supplier qualification work.',
                'Pilot targeted transfers, confirm capacity and measure actual disruption cost before scaling. Continuous planning quantities need carton/MOQ rounding and delivery-schedule checks.'
            ],
            'rows': rows,
            'sensitivity': s['sensitivity'],
            'allocations': s['allocations']
        }
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False).replace('</', '<\\/')
    template = (ROOT / 'dashboard/template.html').read_text()
    assert template.count('__CASE_DATA__') == 1
    target = ROOT / 'dashboard/index.html'
    target.write_text(template.replace('__CASE_DATA__', payload))
    print(f'Built {target}: {len(lines):,} PO lines, {target.stat().st_size:,} bytes')

if __name__ == '__main__':
    main()
