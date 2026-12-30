#!/usr/bin/env python3
"""Independent raw-record audit: standard library only, no pipeline imports or SQL."""
import csv,json,math
from pathlib import Path
from collections import defaultdict
from datetime import date
from decimal import Decimal

ROOT=Path(__file__).resolve().parents[1]
def read(name):
    with (ROOT/name).open(newline='') as f:return list(csv.DictReader(f))
def close(a,b,tol=1e-6):return math.isclose(float(a),float(b),rel_tol=1e-8,abs_tol=tol)
def main():
    checks={}
    def verify(name,value):
        checks[name]=bool(value)
        if not value:raise AssertionError(name)
    summary=json.loads((ROOT/'outputs/summary.json').read_text())
    orders=read('data/purchase_orders.csv'); receipts=read('data/receipts.csv')
    output={r['line_id']:r for r in read('outputs/line_metrics.csv')}
    scoped=[p for p in orders if '2025-01-01'<=p['promised_date']<='2025-12-31']
    rr=defaultdict(list)
    for r in receipts:
        if r['receipt_date']<='2026-02-28':rr[r['line_id']].append(r)
    recalc=[]
    for p in scoped:
        rows=sorted(rr[p['line_id']],key=lambda r:(r['receipt_date'],r['receipt_id']))
        qty=int(p['ordered_qty']); recv=sum(int(r['received_qty']) for r in rows)
        reject=sum(int(r['rejected_qty']) for r in rows)
        due=sum(int(r['received_qty']) for r in rows if r['receipt_date']<=p['promised_date'])
        accepted_due=sum(int(r['received_qty'])-int(r['rejected_qty']) for r in rows if r['receipt_date']<=p['promised_date'])
        cost=Decimal(p['unit_price'])*recv
        freight=sum((Decimal(r['freight_cost']) for r in rows),Decimal(0))
        inspection=sum((Decimal(r['inspection_cost']) for r in rows),Decimal(0))
        lead=None;cumulative=0
        for r in rows:
            cumulative+=int(r['received_qty'])
            if cumulative>=qty:
                lead=(date.fromisoformat(r['receipt_date'])-date.fromisoformat(p['order_date'])).days
                break
        result={'received_qty':recv,'rejected_qty':reject,'accepted_qty':recv-reject,
            'received_by_due':due,'accepted_by_due':accepted_due,
            'on_time':int(any(r['receipt_date']<=p['promised_date'] for r in rows)),
            'in_full':int(recv>=qty),'otif':int(due>=qty),'quality_otif':int(accepted_due>=qty),
            'purchase_cost':float(cost),'freight_cost':float(freight),'inspection_cost':float(inspection),
            'landed_cost':float(cost+freight+inspection),'defect_handling_cost':2*reject,
            'total_cost':float(cost+freight+inspection+2*reject),'open_qty':max(0,qty-recv),
            'ordered_qty':qty,'lead_time_days':lead,'supplier_id':p['supplier_id'],'product_id':p['product_id']}
        out=output[p['line_id']]
        for k,v in result.items():
            if k in ['supplier_id','product_id']:assert out[k]==v,(p['line_id'],k)
            elif v is None:assert out[k]=='',(p['line_id'],k)
            else:assert close(out[k],v),(p['line_id'],k,out[k],v)
        recalc.append(result)
    verify('every_line_reconciles_to_raw_receipts',len(recalc)==len(output)==1200)
    verify('all_receipts_in_observation_cutoff',all(r['receipt_date']<='2026-02-28' for r in receipts))
    verify('receipt_order_temporal_validity',all(r['receipt_date']>=next(p['order_date'] for p in orders if p['line_id']==r['line_id']) for r in receipts))
    total=lambda k:sum(r[k] for r in recalc)
    overall=summary['overall']
    for k in ['ordered_qty','received_qty','accepted_qty','rejected_qty','purchase_cost','freight_cost','inspection_cost','landed_cost','defect_handling_cost','total_cost','open_qty']:
        verify('overall_'+k,close(total(k),overall[k]))
    for metric in ['on_time','in_full','otif','quality_otif']:
        verify('overall_'+metric,close(total(metric)/len(recalc),overall[metric+'_rate']))
    verify('weighted_rejection_rate',close(total('rejected_qty')/total('received_qty'),overall['rejection_rate']))
    leads=[r['lead_time_days'] for r in recalc if r['lead_time_days'] is not None]
    verify('completed_only_lead_time',close(sum(leads)/len(leads),overall['mean_lead_time_days']))
    rates={}
    for sid in {r['supplier_id'] for r in recalc}:
        group=[r for r in recalc if r['supplier_id']==sid]
        rates[sid]={'reject':sum(r['rejected_qty'] for r in group)/sum(r['received_qty'] for r in group),'otif':sum(r['otif'] for r in group)/len(group)}
    quotes={(q['supplier_id'],q['product_id']):q for q in read('data/supplier_products.csv')}
    historical_qty=defaultdict(int)
    for p in scoped:historical_qty[p['supplier_id'],p['product_id']]+=int(p['ordered_qty'])
    sc=summary['scenario'];alloc=sc['allocations']; bysku=defaultdict(list)
    bc=pc=br=pr=ba=pa=bo=po=0.
    for a in alloc:
        key=(a['supplier_id'],a['product_id']);q=quotes[key];rate=rates[a['supplier_id']];yield_=1-rate['reject']
        b_ord=historical_qty[key]; b_acc=b_ord*yield_;p_acc=a['proposed_accepted_qty'];p_ord=p_acc/yield_
        cpa=(float(q['quote_unit_price'])+float(q['freight_per_unit'])+2*rate['reject'])/yield_
        assert close(b_ord,a['baseline_ordered_qty']) and close(b_acc,a['baseline_accepted_qty'])
        assert close(p_ord,a['proposed_ordered_qty']) and close(cpa,a['cost_per_accepted_unit'])
        assert p_ord<=float(q['annual_capacity'])+1e-6 and p_ord>=0
        assert close(b_acc*cpa,a['baseline_cost']) and close(p_acc*cpa,a['proposed_cost'])
        bc+=b_acc*cpa;pc+=p_acc*cpa;br+=b_acc*(1-rate['otif']);pr+=p_acc*(1-rate['otif'])
        ba+=b_acc;pa+=p_acc;bo+=b_ord;po+=p_ord;bysku[a['product_id']].append(a)
    for pid,group in bysku.items():
        b=sum(a['baseline_accepted_qty'] for a in group);p=sum(a['proposed_accepted_qty'] for a in group)
        assert close(b,p),(pid,'demand not preserved')
        if len(group)>1:assert max(a['proposed_accepted_qty']/p for a in group)<=.7+1e-8
    verify('scenario_same_sku_yields_quotes_capacity_concentration',True)
    verify('scenario_raw_baseline_cost',close(bc,sc['baseline']['cost']))
    verify('scenario_raw_proposed_cost',close(pc,sc['proposed']['cost']))
    verify('scenario_raw_baseline_risk_proxy',close(br,sc['baseline']['late_risk_units']))
    verify('scenario_raw_proposed_risk_proxy',close(pr,sc['proposed']['late_risk_units']))
    verify('scenario_demand_preserved',close(ba,pa))
    verify('scenario_premium',close(pc-bc,sc['cost_premium']))
    verify('scenario_risk_reduction',close(br-pr,sc['late_risk_units_reduced']))
    verify('scenario_break_even',close((pc-bc)/(br-pr),sc['break_even_cost_per_late_risk_unit']))
    for s in sc['sensitivity']:
        assert close(s['net_benefit_after_premium'],s['assumed_cost_per_late_risk_unit']*(br-pr)-(pc-bc))
    verify('sensitivity_arithmetic',True)
    for t in sc['transfers']:
        demand=sum(a['baseline_accepted_qty'] for a in bysku[t['product_id']])
        assert -1e-6<=t['accepted_units_transferred']<=.2*demand+1e-6
    verify('transfers_at_most_20_percentage_points',True)
    payload={'status':'passed','scope':'Independent standard-library recalculation of every line from raw receipts and scenario from raw quotes/quantities; no pipeline imports or SQL reuse.','checks':checks,
       'important_limitations':['Synthetic supplier profiles are generator assumptions, not empirical evidence about countries or real suppliers.','The projected late-risk proxy uses line OTIF on expected accepted units; it is not observed late units or guaranteed avoided cost.','Scenario cost basis differs from historical received-unit spend; compare the scenario baseline only to the scenario proposal.','Strict quality OTIF requires every ordered unit accepted by due date and is not interchangeable with the unit rejection rate.','Partial implementation may retain baseline concentration breaches; validate concentration before placing orders.'],
       'recomputed':{'historical_total_cost':total('total_cost'),'otif':total('otif')/len(recalc),'scenario_cost_premium':pc-bc,'scenario_risk_proxy_reduction':br-pr}}
    (ROOT/'outputs/independent_audit.json').write_text(json.dumps(payload,indent=2))
    print(json.dumps({'status':'passed','checks':len(checks),'recomputed':payload['recomputed']},indent=2))
if __name__=='__main__':main()
