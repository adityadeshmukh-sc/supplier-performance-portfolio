#!/usr/bin/env python3
"""Reproduce a wholly synthetic supplier purchasing case study (seed 42)."""
from pathlib import Path
import json, sqlite3, math
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
CUTOFF = '2026-02-28'

def records(df):
    return json.loads(df.to_json(orient='records', date_format='iso'))

def generate():
    rng = np.random.default_rng(SEED)
    suppliers = pd.DataFrame([
      ['S01','Aster Imports','China'],['S02','Oakbridge Ceramics','Portugal'],
      ['S03','Harbour Storage','Turkey'],['S04','Westfield Home','United Kingdom'],
      ['S05','Loom & Linen','India'],['S06','Nordweave Textiles','Poland'],
      ['S07','Meridian Lighting','China'],['S08','Beacon Electrical','Czechia']],columns=['supplier_id','supplier_name','country'])
    names = {'Kitchenware':['Dinner plate','Cereal bowl','Stoneware mug','Serving platter','Pasta bowl','Tea pot'],
      'Storage':['Woven basket','Stacking box','Drawer organiser','Laundry basket','Shoe rack','Lidded crate'],
      'Textiles':['Cotton towel','Linen cushion','Throw blanket','Table runner','Bath mat','Duvet cover'],
      'Lighting':['Desk lamp','Floor lamp','Pendant shade','Wall light','Bedside lamp','LED lantern']}
    base = [4.5,3.8,3.2,9.5,5.1,11.8,6.5,5.2,3.8,12.6,15.2,8.1,5.8,7.2,14.5,6.3,5.9,22.5,13.5,26.5,12.8,18.2,14.9,9.6]
    products=[]; eligibility=[]; profiles={}
    for k,(category,items) in enumerate(names.items()):
        for j,name in enumerate(items):
            n=k*6+j; pid=f'P{n+1:03d}'
            products.append([pid,name,category,'High' if j in [0,3] else 'Standard',base[n]])
            pair=[f'S{k*2+1:02d}',f'S{k*2+2:02d}']
            if pid in ['P006','P024']: pair=pair[:1]
            for sid in pair:
                premium=int(sid[1:])%2==0
                eligibility.append([sid,pid,round(base[n]*(1.075 if premium else 0.96),2),round((0.16 if premium else 0.38)+base[n]*0.012,2),0])
    products=pd.DataFrame(products,columns=['product_id','product_name','category','criticality','base_price'])
    sp=pd.DataFrame(eligibility,columns=['supplier_id','product_id','quote_unit_price','freight_per_unit','annual_capacity'])
    for sid in suppliers.supplier_id:
        premium=int(sid[1:])%2==0
        profiles[sid]={'lead': 15 if premium else 34,'late':0.055 if premium else 0.26,'reject':0.009 if premium else 0.042,'partial':0.10 if premium else 0.23,'short':0.025 if premium else 0.075}
    po=[]; receipts=[]
    for i in range(1200):
        product=products.iloc[i%24]; pid=product.product_id
        month=i//100+1
        due=pd.Timestamp(year=2025,month=month,day=int(rng.integers(2,26)))
        choices=sp[sp.product_id==pid]
        idx=0 if len(choices)==1 or rng.random()<0.72 else 1
        quote=choices.iloc[idx]; sid=quote.supplier_id; profile=profiles[sid]
        # Seasonal price drift is explicit; quotation table remains a fixed next-period planning input.
        order=due-pd.Timedelta(days=profile['lead']+int(rng.integers(-2,3)))
        qty=int(rng.choice([80,120,160,200,240,320]))
        if month in [10,11]:qty=int(qty*1.25)
        unit_price=round(quote.quote_unit_price*(1+0.012*(month-1)/11),2)
        lid=f'L{i+1:05d}'; poid=f'PO{i+1:05d}'
        po.append([lid,poid,sid,pid,order.date().isoformat(),due.date().isoformat(),qty,unit_price])
        missing=(rng.random()<0.012)
        if missing: continue
        delayed=rng.random()<profile['late']+(0.10 if month in [10,11] and idx==0 else 0)
        lag=int(rng.integers(2,16)) if delayed else int(rng.integers(-3,1))
        first=due+pd.Timedelta(days=lag)
        short=rng.random()<profile['short']
        received=qty-int(qty*rng.uniform(.08,.22)) if short else qty
        split=rng.random()<profile['partial']
        amounts=[int(received*rng.uniform(.45,.7))] if split else [received]
        if split:amounts.append(received-amounts[0])
        for z,amount in enumerate(amounts):
            date=first if z==0 else first+pd.Timedelta(days=int(rng.integers(2,11)))
            rejected=int(rng.binomial(amount,profile['reject']))
            freight=round(amount*quote.freight_per_unit,2)
            inspection=round(3.0+0.025*amount,2)
            receipts.append([f'R{len(receipts)+1:05d}',lid,date.date().isoformat(),amount,rejected,freight,inspection])
    po=pd.DataFrame(po,columns=['line_id','po_id','supplier_id','product_id','order_date','promised_date','ordered_qty','unit_price'])
    receipts=pd.DataFrame(receipts,columns=['receipt_id','line_id','receipt_date','received_qty','rejected_qty','freight_cost','inspection_cost'])
    # Capacity is a declared synthetic annual supplier-SKU limit. Reliable suppliers have spare
    # capacity for 45-60% of total ordered volume; low-price suppliers retain historical capacity.
    demand=po.groupby('product_id').ordered_qty.sum()
    actual=po.groupby(['supplier_id','product_id']).ordered_qty.sum()
    for idx,row in sp.iterrows():
        current=actual.get((row.supplier_id,row.product_id),0)
        total=demand[row.product_id]
        factor=0.45 if int(row.product_id[1:])%3==0 else 0.60
        cap=max(current*1.05,total*(factor if int(row.supplier_id[1:])%2==0 else 0.95))
        sp.at[idx,'annual_capacity']=int(math.ceil(cap/100)*100)
    return {'suppliers':suppliers,'products':products,'supplier_products':sp,'purchase_orders':po,'receipts':receipts}

def aggregate(df):
    total=lambda c:float(df[c].sum())
    n=len(df); accepted=total('accepted_qty'); received=total('received_qty')
    result={'line_count':n}
    for c in ['ordered_qty','received_qty','accepted_qty','rejected_qty','open_qty','purchase_cost','freight_cost','inspection_cost','landed_cost','defect_handling_cost','total_cost']:
        result[c]=total(c)
    for c in ['on_time','in_full','otif','quality_otif']:
        result[c+'_rate']=float(df[c].mean()) if n else None
    result['rejection_rate']=total('rejected_qty')/received if received else None
    lead=df.lead_time_days.dropna()
    result['mean_lead_time_days']=float(lead.mean()) if len(lead) else None
    result['lead_time_std_days']=float(lead.std(ddof=0)) if len(lead) else None
    result['effective_cost_per_accepted_unit']=total('total_cost')/accepted if accepted else None
    return result

def scenario(tables,lines,score):
    sp=tables['supplier_products']; po=tables['purchase_orders']; products=tables['products']
    rates=score.set_index('supplier_id'); actual=po.groupby(['supplier_id','product_id']).ordered_qty.sum()
    allocations=[]; transfers=[]
    for pid,quotes in sp.groupby('product_id',sort=True):
        q=[]
        for row in quotes.itertuples():
            rate=float(rates.loc[row.supplier_id,'rejection_rate']); y=1-rate
            ordered=float(actual.get((row.supplier_id,pid),0)); accepted=ordered*y
            q.append({'product_id':pid,'product_name':products.set_index('product_id').loc[pid,'product_name'],'supplier_id':row.supplier_id,'supplier_name':rates.loc[row.supplier_id,'supplier_name'], 'quote_unit_price':row.quote_unit_price,'freight_per_unit':row.freight_per_unit,'annual_capacity':int(row.annual_capacity),'rejection_rate':rate,'yield_rate':y,'otif_rate':float(rates.loc[row.supplier_id,'otif_rate']),'baseline_ordered_qty':ordered,'baseline_accepted_qty':accepted,'proposed_accepted_qty':accepted,'cost_per_accepted_unit':(row.quote_unit_price+row.freight_per_unit+2*rate)/y,'single_source':len(quotes)==1})
        demand=sum(x['baseline_accepted_qty'] for x in q)
        if len(q)==2:
            low,high=sorted(q,key=lambda x:x['otif_rate'])
            # Move up to 20 percentage points; simultaneously enforce concentration bounds.
            target=min(high['baseline_accepted_qty']+.20*demand,.70*demand,high['annual_capacity']*high['yield_rate'])
            target=max(target,.30*demand) # capacity construction guarantees this feasibility
            high['proposed_accepted_qty']=target
            low['proposed_accepted_qty']=demand-target
            transferred=target-high['baseline_accepted_qty']
            transfers.append({'product_id':pid,'product_name':low['product_name'],'from_supplier':low['supplier_id'],'to_supplier':high['supplier_id'],'accepted_units_transferred':transferred,'cost_premium':transferred*(high['cost_per_accepted_unit']-low['cost_per_accepted_unit']),'late_risk_units_reduced':transferred*(high['otif_rate']-low['otif_rate']),'capacity_limited':abs(target-high['annual_capacity']*high['yield_rate'])<1e-5, 'from_supplier_name':low['supplier_name'],'to_supplier_name':high['supplier_name'],'baseline_from_ordered_qty':low['baseline_ordered_qty'],'baseline_to_ordered_qty':high['baseline_ordered_qty'],'baseline_sku_expected_accepted':demand,'moved_expected_accepted':transferred,'max_feasible_transfer':min(.70*demand-high['baseline_accepted_qty'],high['annual_capacity']*high['yield_rate']-high['baseline_accepted_qty'],low['baseline_accepted_qty']),'from_rejection_rate':low['rejection_rate'],'to_rejection_rate':high['rejection_rate'],'from_otif_rate':low['otif_rate'],'to_otif_rate':high['otif_rate'],'from_quote_unit_price':low['quote_unit_price'],'to_quote_unit_price':high['quote_unit_price'],'from_freight_per_unit':low['freight_per_unit'],'to_freight_per_unit':high['freight_per_unit'],'from_annual_capacity':low['annual_capacity'],'to_annual_capacity':high['annual_capacity'],'from_cost_per_accepted_unit':low['cost_per_accepted_unit'],'to_cost_per_accepted_unit':high['cost_per_accepted_unit']})
        for x in q:
            x['demand_accepted_qty']=demand
            x['proposed_ordered_qty']=x['proposed_accepted_qty']/x['yield_rate']
            x['baseline_share']=x['baseline_accepted_qty']/demand
            x['proposed_share']=x['proposed_accepted_qty']/demand
            x['capacity_utilisation']=x['proposed_ordered_qty']/x['annual_capacity']
            x['baseline_cost']=x['baseline_accepted_qty']*x['cost_per_accepted_unit']
            x['proposed_cost']=x['proposed_accepted_qty']*x['cost_per_accepted_unit']
            x['baseline_late_risk_units']=x['baseline_accepted_qty']*(1-x['otif_rate'])
            x['proposed_late_risk_units']=x['proposed_accepted_qty']*(1-x['otif_rate'])
            allocations.append(x)
    a=pd.DataFrame(allocations)
    baseline={'cost':float(a.baseline_cost.sum()),'expected_accepted_qty':float(a.baseline_accepted_qty.sum()),'ordered_qty':float(a.baseline_ordered_qty.sum()),'late_risk_units':float(a.baseline_late_risk_units.sum())}
    proposed={'cost':float(a.proposed_cost.sum()),'expected_accepted_qty':float(a.proposed_accepted_qty.sum()),'ordered_qty':float(a.proposed_ordered_qty.sum()),'late_risk_units':float(a.proposed_late_risk_units.sum())}
    premium=proposed['cost']-baseline['cost']; reduction=baseline['late_risk_units']-proposed['late_risk_units']
    sensitivity=[{'assumed_cost_per_late_risk_unit':p,'modeled_risk_benefit':p*reduction,'net_benefit_after_premium':p*reduction-premium} for p in [0,1,2,5,10]]
    checks={'demand_preserved_per_sku':bool(np.allclose(a.groupby('product_id').baseline_accepted_qty.sum(),a.groupby('product_id').proposed_accepted_qty.sum())), 'capacity_respected':bool((a.proposed_ordered_qty<=a.annual_capacity+1e-8).all()),'baseline_capacity_respected':bool((a.baseline_ordered_qty<=a.annual_capacity+1e-8).all()),'eligibility_respected':bool(set(zip(a.supplier_id,a.product_id)).issubset(set(zip(sp.supplier_id,sp.product_id)))),'multi_source_share_at_most_70pct':bool((a.loc[~a.single_source,'proposed_share']<=.7+1e-8).all()),'nonnegative_allocations':bool((a.proposed_ordered_qty>=0).all()),'transfer_no_more_than_20_percentage_points':bool(all(t['moved_expected_accepted']<=.20*t['baseline_sku_expected_accepted']+1e-8 for t in transfers))}
    assert all(checks.values()),checks
    result={'name':'Capacity-constrained 20 percentage point transfer toward higher-OTIF suppliers','baseline':baseline,'proposed':proposed,'cost_premium':premium,'cost_premium_pct':premium/baseline['cost'],'late_risk_units_reduced':reduction,'late_risk_reduction_pct':reduction/baseline['late_risk_units'],'break_even_cost_per_late_risk_unit':premium/reduction,'allocations':records(a),'transfers':transfers,'sensitivity':sensitivity,'validation':checks,'assumptions':['Fictional annual planning scenario; no realised savings are claimed.','Baseline equals historical ordered units times supplier-level accepted yield; not a forecast of future demand.','Supplier-level rejection and line OTIF rates are assumed stable and transferable across eligible SKUs.','Late-risk units = expected accepted units times (1 - line OTIF); a decision proxy, not observed unit lateness.','Planning cost = (quote price + freight + GBP 2 times rejection rate) / accepted yield; excludes inspection, inventory holding, tariffs, lost sales and financing.','Up to 20 percentage points of each SKU accepted demand shift to the higher-OTIF supplier, constrained by annual supplier-SKU capacity and 70% maximum share.','Single-source P006 and P024 are exempt from concentration caps and flagged for qualification work.','Quantities are continuous planning estimates; operational orders require MOQ, carton rounding and schedule validation.','Sensitivity prices late-risk exposure hypothetically; it does not estimate actual disruption losses.']}
    a.to_csv(ROOT/'outputs/scenario_allocations.csv',index=False)
    pd.DataFrame(transfers).to_csv(ROOT/'outputs/scenario_transfers.csv',index=False)
    pd.DataFrame(sensitivity).to_csv(ROOT/'outputs/scenario_sensitivity.csv',index=False)
    return result

def main():
    for folder in ['data','outputs']: (ROOT/folder).mkdir(exist_ok=True)
    tables=generate()
    db=ROOT/'outputs/supplier_performance.sqlite'
    with sqlite3.connect(db) as conn:
        for name,df in tables.items():
            df.to_csv(ROOT/f'data/{name}.csv',index=False)
            df.to_sql(name,conn,index=False,if_exists='replace')
        conn.executescript((ROOT/'sql/01_metrics.sql').read_text())
        lines=pd.read_sql_query('SELECT * FROM line_metrics ORDER BY line_id',conn)
        sql_score=pd.read_sql_query('SELECT * FROM supplier_scorecard ORDER BY supplier_id',conn)
    lines.to_csv(ROOT/'outputs/line_metrics.csv',index=False)
    (ROOT/'outputs/line_metrics.json').write_text(json.dumps(records(lines),indent=2))
    overall=aggregate(lines)
    score=pd.DataFrame([{'supplier_id':sid,'supplier_name':g.iloc[0].supplier_name,**aggregate(g)} for sid,g in lines.groupby('supplier_id')])
    monthly=pd.DataFrame([{'month':m,**aggregate(g)} for m,g in lines.groupby('month')])
    score.to_csv(ROOT/'outputs/supplier_scorecard.csv',index=False)
    monthly.to_csv(ROOT/'outputs/monthly_metrics.csv',index=False)
    conc=[]
    for pid,g in lines.groupby('product_id'):
        spend=g.groupby('supplier_id').purchase_cost.sum()
        top=spend.idxmax()
        conc.append({'product_id':pid,'product_name':g.iloc[0].product_name,'category':g.iloc[0].category,'criticality':g.iloc[0].criticality,'supplier_count':int(g.supplier_id.nunique()),'largest_supplier_id':top,'largest_spend_share':float(spend.max()/spend.sum()),'total_purchase_cost':float(spend.sum()),'single_source':bool(len(spend)==1)})
    pd.DataFrame(conc).to_csv(ROOT/'outputs/concentration.csv',index=False)
    scenario_result=scenario(tables,lines,score)
    checks={'1200_unique_po_lines':len(lines)==1200 and lines.line_id.is_unique,'receipt_ids_unique':tables['receipts'].receipt_id.is_unique,'receipt_foreign_keys':tables['receipts'].line_id.isin(tables['purchase_orders'].line_id).all(),'receipts_not_over_ordered':(lines.received_qty<=lines.ordered_qty).all(),'rejections_valid':((tables['receipts'].rejected_qty>=0)&(tables['receipts'].rejected_qty<=tables['receipts'].received_qty)).all(),'cohort_12_months':len(monthly)==12,'all_generated_receipts_within_cutoff':bool((tables['receipts'].receipt_date<=CUTOFF).all()),'receipt_dates_after_order':bool((tables['receipts'].merge(tables['purchase_orders'][['line_id','order_date']],on='line_id').eval('receipt_date >= order_date')).all()),'cost_identity':np.allclose(lines.total_cost,lines.purchase_cost+lines.freight_cost+lines.inspection_cost+lines.defect_handling_cost),'otif_implies_on_time_and_in_full':((lines.otif<=lines.on_time)&(lines.otif<=lines.in_full)).all(),'quality_otif_implies_otif':(lines.quality_otif<=lines.otif).all(),'sql_python_supplier_reconciliation':True}
    for col in ['line_count','received_qty','rejected_qty','total_cost','otif_rate','on_time_rate','in_full_rate','quality_otif_rate','rejection_rate']:
        assert np.allclose(score[col],sql_score[col]),col
    checks={k:bool(v) for k,v in checks.items()};assert all(checks.values()),checks
    summary={'metadata':{'title':'Supplier Performance and Purchasing Optimisation','company':'Northstar Homeware (fictional)','classification':'Wholly synthetic portfolio simulation','seed':SEED,'period_start':'2025-01-01','period_end':'2025-12-31','observation_cutoff':CUTOFF,'quality_otif_note':'Strict quality OTIF requires all ordered units accepted by due date. Any rejection fails a line when no overdelivery or replacement exists. This is not the percentage of defective units.','currency':'GBP','tax_basis':'excluding VAT','grain':'purchase order line','supplier_count':8,'product_count':24,'receipt_count':len(tables['receipts'])},'overall':overall,'suppliers':records(score),'monthly':records(monthly),'concentration':conc,'scenario':scenario_result,'validation':checks}
    (ROOT/'outputs/summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    (ROOT/'outputs/validation.json').write_text(json.dumps({'historical':checks,'scenario':scenario_result['validation']},indent=2))
    print(json.dumps({'rows':len(lines),'receipts':len(tables['receipts']),'overall':overall,'scenario':{k:v for k,v in scenario_result.items() if k not in ['allocations','transfers','sensitivity','assumptions']}},indent=2))

if __name__=='__main__':main()
