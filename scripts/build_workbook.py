"""Create a portable Excel workbook with cached formulas and editable scenario controls."""
from pathlib import Path
import json, math
import pandas as pd
import xlsxwriter
from xlsxwriter.utility import xl_col_to_name
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'


def build():
    summary=json.loads((OUT/'summary.json').read_text())
    frames={name:pd.read_csv(ROOT/'data'/f'{name}.csv').fillna('') for name in ['suppliers','products','supplier_products','purchase_orders','receipts']}
    lines=pd.read_csv(OUT/'line_metrics.csv').fillna('')
    suppliers=pd.read_csv(OUT/'supplier_scorecard.csv').fillna('')
    monthly=pd.read_csv(OUT/'monthly_metrics.csv').fillna('')
    wb=xlsxwriter.Workbook(OUT/'Supplier_Performance_Portfolio.xlsx')
    wb.set_properties({'title':'Supplier Performance and Purchasing Optimisation','author':'Aditya Deshmukh','comments':'Synthetic portfolio case study; no real employer records.'})
    fmt={
        'title':wb.add_format({'font_size':23,'bold':True,'font_color':'#123047'}),
        'note':wb.add_format({'font_color':'#536579','text_wrap':True,'valign':'top'}),
        'header':wb.add_format({'bold':True,'bg_color':'#123047','font_color':'white','text_wrap':True}),
        'money':wb.add_format({'num_format':'£#,##0.00;[Red](£#,##0.00)'}),
        'int':wb.add_format({'num_format':'#,##0'}),
        'decimal':wb.add_format({'num_format':'0.00'}),
        'percent':wb.add_format({'num_format':'0.0%'}),
        'input':wb.add_format({'num_format':'0%','bg_color':'#FFF0B3','font_color':'#123047','border':1}),
        'big':wb.add_format({'font_size':22,'bold':True,'font_color':'#007D79','num_format':'#,##0'}),
        'wrap':wb.add_format({'text_wrap':True,'valign':'top'}),
    }
    def page(name,title,note):
        ws=wb.add_worksheet(name); ws.hide_gridlines(2); ws.set_tab_color('#007D79')
        ws.merge_range('A1:J2',title,fmt['title']); ws.merge_range('A3:J3',note,fmt['note']); ws.set_row(2,34)
        ws.freeze_panes(5,2); ws.set_landscape(); ws.fit_to_pages(1,0); ws.repeat_rows(4); ws.set_paper(9)
        ws.set_column('A:AZ',16)
        return ws
    def ftype(c):
        if c.endswith('_rate') or c.endswith('_share'): return fmt['percent']
        if any(k in c for k in ['cost','price','freight_per']): return fmt['money']
        if 'days' in c: return fmt['decimal']
        return fmt['int']
    def table(ws,df,name):
        values=df.values.tolist()
        values=[[None if isinstance(x,float) and not math.isfinite(x) else x for x in row] for row in values]
        ws.add_table(4,0,4+len(df),len(df.columns)-1,{'name':name,'style':'Table Style Medium 2','columns':[{'header':c,'format':ftype(c)} for c in df.columns],'data':values})
        ws.set_row(4,36)
        for i,c in enumerate(df.columns): ws.set_column(i,i,min(30,max(15,len(c)+2)),ftype(c))
    readme=page('START HERE','Supplier performance | portfolio','Northstar Homeware • fictional UK distributor • synthetic 2025 purchasing cohort')
    content=[
        ('Purpose','Compare supplier reliability, quality, cost and dependence, then evaluate a feasible same-product purchasing transfer.'),
        ('Start here','Read KPI Summary, compare suppliers in Supplier Scorecard, then change the yellow control in Purchasing Scenario.'),
        ('Synthetic data','Every supplier, order, receipt and cost is generated. Results are demonstrations, not employer achievements or real savings.'),
        ('Population','Promised dates Jan–Dec 2025; receipts observed through 28 Feb 2026. GBP excluding VAT.'),
        ('Key definition','OTIF is the share of PO lines whose full ordered quantity arrived by the promised date. First receipt on time is a separate metric.'),
        ('Cost interpretation','Historical spend uses received quantity. Rejected-unit acquisition costs are already included; add £2 handling per rejected unit once. No refunds assumed.'),
        ('Compare like products','Supplier unit costs reflect different product mixes. Use the same-SKU purchasing scenario for supplier cost comparisons.'),
        ('Workbook calculation','Raw data tables feed cached Excel formulas in PO Lines and summary sheets. Excel recalculates on opening. Fixed-size tables can expand, but charts and scenario are this supplied cohort; rebuild Python for a new snapshot.'),
        ('Scenario boundary','The yellow input scales the proposed transfers from 0% to 100%; it does not optimize new allocations. Historic quality and line OTIF are assumed to persist. Values are expectations, not guarantees.'),
        ('Source of truth','Python builds the synthetic records; SQLite views calculate the metrics. The bundled SQL, code and validation results make the analysis reproducible.'),
        ('Power BI','The powerbi folder contains measures and import instructions. No native PBIX is included; this workbook and the HTML dashboard work independently.'),
        ('Next steps','Review docs/interview_guide.md and the management report. Reproduce calculations and explain assumptions before using CV bullets.'),
    ]
    for r,(k,v) in enumerate(content,5):
        readme.write(r,0,k,fmt['header']); readme.merge_range(r,1,r,9,v,fmt['wrap']);readme.set_row(r,50)
    # Add summary sheets first in workbook order.
    kpi=page('KPI Summary','Purchasing performance','All 2025 due-date PO lines • fixed annual snapshot • synthetic case study')
    score=page('Supplier Scorecard','Supplier comparison','Line-weighted service rates; unit-weighted rejection. Per-unit cost is product-mix sensitive.')
    trend=page('Monthly Trend','Monthly performance','Cohort month is the promised delivery month, not receipt month.')
    scen=page('Purchasing Scenario','Purchasing transfer scenario','Modeled annual allocation • change the yellow input • separate from historical performance')
    raw_names={'suppliers':('Suppliers','Suppliers'),'products':('Products','Products'),'supplier_products':('Supplier Products','SupplierProducts'),'purchase_orders':('Purchase Orders','Orders'),'receipts':('Receipts','Receipts')}
    for key,(sheet,tname) in raw_names.items():
        ws=page(sheet,sheet,'Synthetic source data • see Data Dictionary and docs/metric_definitions.md')
        table(ws,frames[key],tname)
    linews=page('PO Lines','Purchase-order line metrics','One row per PO line. Receipt aggregation prevents double counting split deliveries; formula results have cached values.')
    table(linews,lines,'Lines')
    formulas={
        'received_qty':'SUMIF(Receipts[line_id],[@line_id],Receipts[received_qty])',
        'rejected_qty':'SUMIF(Receipts[line_id],[@line_id],Receipts[rejected_qty])',
        'accepted_qty':'[@received_qty]-[@rejected_qty]',
        'received_by_due':'SUMIFS(Receipts[received_qty],Receipts[line_id],[@line_id],Receipts[receipt_date],"<="&[@promised_date])',
        'accepted_by_due':'[@received_by_due]-SUMIFS(Receipts[rejected_qty],Receipts[line_id],[@line_id],Receipts[receipt_date],"<="&[@promised_date])',
        'on_time':'--(COUNTIFS(Receipts[line_id],[@line_id],Receipts[receipt_date],"<="&[@promised_date])>0)',
        'in_full':'--([@received_qty]>=[@ordered_qty])','otif':'--([@received_by_due]>=[@ordered_qty])',
        'quality_otif':'--([@accepted_by_due]>=[@ordered_qty])',
        'purchase_cost':'[@received_qty]*SUMIF(Orders[line_id],[@line_id],Orders[unit_price])',
        'freight_cost':'SUMIF(Receipts[line_id],[@line_id],Receipts[freight_cost])',
        'inspection_cost':'SUMIF(Receipts[line_id],[@line_id],Receipts[inspection_cost])',
        'landed_cost':'[@purchase_cost]+[@freight_cost]+[@inspection_cost]',
        'defect_handling_cost':'[@rejected_qty]*2','total_cost':'[@landed_cost]+[@defect_handling_cost]',
        'open_qty':'MAX(0,[@ordered_qty]-[@received_qty])',
    }
    # Convert ISO dates to native Excel dates in all source/metric date columns.
    from datetime import datetime
    datefmt=wb.add_format({'num_format':'dd mmm yyyy'})
    for df,ws in [(frames[k],wb.get_worksheet_by_name(v[0])) for k,v in raw_names.items()]+[(lines,linews)]:
        for c in df.columns:
            if c.endswith('_date'):
                for i,val in enumerate(df[c]):
                    if val: ws.write_datetime(i+5,df.columns.get_loc(c),datetime.fromisoformat(val),datefmt)
    for c,formula in formulas.items():
        for i,val in enumerate(lines[c]): linews.write_formula(i+5,lines.columns.get_loc(c),'='+formula,ftype(c),val)
    def metric_formulas(ws,df,tname,dimension):
        table(ws,df,tname)
        criterion=f'[@{dimension}]'; scope=f'Lines[{dimension}]'
        for c in df.columns:
            formula=None
            if c=='line_count': formula=f'COUNTIF({scope},{criterion})'
            elif c.endswith('_rate'):
                base=c[:-5]
                if c=='rejection_rate': formula=f'IFERROR([@rejected_qty]/[@received_qty],0)'
                elif base in lines: formula=f'IFERROR(SUMIF({scope},{criterion},Lines[{base}])/[@line_count],0)'
            elif c=='mean_lead_time_days': formula=f'IFERROR(AVERAGEIFS(Lines[lead_time_days],{scope},{criterion},Lines[in_full],1),0)'
            elif c=='effective_cost_per_accepted_unit': formula='IFERROR([@total_cost]/[@accepted_qty],0)'
            elif c in lines and pd.api.types.is_numeric_dtype(lines[c]) and c not in ['on_time','in_full','otif','quality_otif','lead_time_days']:
                formula=f'SUMIF({scope},{criterion},Lines[{c}])'
            if formula:
                for i,val in enumerate(df[c]): ws.write_formula(i+5,df.columns.get_loc(c),'='+formula,ftype(c),val)
    metric_formulas(score,suppliers,'Scorecard','supplier_id')
    metric_formulas(trend,monthly,'Monthly','month')
    for col in ['otif_rate','quality_otif_rate']:
        i=suppliers.columns.get_loc(col);score.conditional_format(5,i,4+len(suppliers),i,{'type':'3_color_scale','min_color':'#F6C4BA','mid_color':'#FFF0B3','max_color':'#A7DCCB'})
    vals=[('Purchase-order lines','=COUNTA(Lines[line_id])',len(lines),fmt['int']),
        ('Historical total cost','=SUM(Lines[total_cost])',float(lines.total_cost.sum()),fmt['money']),
        ('OTIF','=AVERAGE(Lines[otif])',float(lines.otif.mean()),fmt['percent']),
        ('Quality-adjusted OTIF','=AVERAGE(Lines[quality_otif])',float(lines.quality_otif.mean()),fmt['percent']),
        ('Rejected units / received','=SUM(Lines[rejected_qty])/SUM(Lines[received_qty])',float(lines.rejected_qty.sum()/lines.received_qty.sum()),fmt['percent']),
        ('Open ordered units','=SUM(Lines[open_qty])',float(lines.open_qty.sum()),fmt['int'])]
    for i,(label,formula,val,form) in enumerate(vals,5):
        kpi.merge_range(i,0,i,3,label,fmt['header']); kpi.write_formula(i,4,formula,form,val);kpi.set_row(i,29)
    chart=wb.add_chart({'type':'bar'})
    ci=suppliers.columns.get_loc('supplier_name');vi=suppliers.columns.get_loc('otif_rate')
    chart.add_series({'name':'OTIF','categories':['Supplier Scorecard',5,ci,4+len(suppliers),ci],'values':['Supplier Scorecard',5,vi,4+len(suppliers),vi],'fill':{'color':'#007D79'},'data_labels':{'value':True,'num_format':'0%'}})
    chart.set_title({'name':'Full quantity received by promised date'});chart.set_x_axis({'min':0,'max':1,'num_format':'0%'});chart.set_legend({'none':True});chart.set_size({'width':830,'height':360});kpi.insert_chart('A14',chart)
    chart2=wb.add_chart({'type':'line'})
    mi=monthly.columns.get_loc('month');vi=monthly.columns.get_loc('otif_rate')
    chart2.add_series({'name':'OTIF','categories':['Monthly Trend',5,mi,4+len(monthly),mi],'values':['Monthly Trend',5,vi,4+len(monthly),vi],'line':{'color':'#007D79','width':2.5}})
    chart2.set_y_axis({'min':0,'max':1,'num_format':'0%'});chart2.set_title({'name':'Monthly OTIF by promised month'});chart2.set_legend({'none':True});trend.insert_chart('A20',chart2)
    build_scenario(wb,scen,summary,fmt)
    dictionary=page('Data Dictionary','Data dictionary','Fields, data types and source grain. Detailed business definitions are included in docs/.')
    d=[]
    for name,df in {**frames,'line_metrics':lines}.items():
        for c in df.columns: d.append([name,c,str(df[c].dtype), 'GBP excluding VAT' if any(k in c for k in ['cost','price']) else 'See metric definitions' if c in formulas else 'Synthetic source field'])
    table(dictionary,pd.DataFrame(d,columns=['dataset','field','type','notes']),'Dictionary')
    dictionary.set_column('D:D',40)
    wb.close()
    print(OUT/'Supplier_Performance_Portfolio.xlsx')


def build_scenario(wb,ws,summary,fmt):
    sc=summary['scenario']; allocations=sc['allocations']
    ws.merge_range('A5:C5','Transfer implementation',fmt['header']);ws.write_number('D5',1,fmt['input'])
    ws.data_validation('D5',{'validate':'decimal','criteria':'between','minimum':0,'maximum':1,'input_title':'Transfer implementation','input_message':'Enter 0% to 100% of the recommended transfer.','error_title':'Use 0%–100%','error_message':'Enter a decimal between zero and one.'})
    ws.merge_range('A6:C6','Cost per risk-proxy unit (£)',fmt['header']);ws.write_number('D6',2,wb.add_format({'bg_color':'#FFF0B3','num_format':'£0.00','border':1}))
    ws.data_validation('D6',{'validate':'decimal','criteria':'between','minimum':0,'maximum':100,'input_message':'Hypothetical sensitivity assumption, not measured loss.'})
    ws.merge_range('A8:M9','0% keeps the baseline; 100% applies the proposed transfer. Partial implementation may exceed the 70% supplier concentration limit: see the check column. This is a scenario, not an optimized or approved purchase plan. Fractional units need rounding.',fmt['wrap'])
    ws.merge_range('A10:M11','Cost uses next-period quotes + freight + £2 reject handling divided by accepted yield. Inspection and inventory costs are excluded. Risk-proxy units = expected accepted units × (1 − historical line OTIF); they are not observed late units.',fmt['wrap'])
    cols=['product_id','supplier_id','supplier_name','single_source','yield_rate','otif_rate','annual_capacity','demand_accepted_qty','baseline_accepted_qty','full_proposal_accepted_qty','cost_per_accepted_unit','selected_accepted_qty','selected_ordered_qty','selected_share','baseline_cost','selected_cost','baseline_risk_proxy','selected_risk_proxy','capacity_check','concentration_check']
    data=[]
    for a in allocations:
        data.append([a['product_id'],a['supplier_id'],a['supplier_name'],int(a['single_source']),a['yield_rate'],a['otif_rate'],a['annual_capacity'],a['demand_accepted_qty'],a['baseline_accepted_qty'],a['proposed_accepted_qty'],a['cost_per_accepted_unit'],a['proposed_accepted_qty'],a['proposed_ordered_qty'],a['proposed_share'],a['baseline_cost'],a['proposed_cost'],a['baseline_late_risk_units'],a['proposed_late_risk_units'],'OK','Exempt' if a['single_source'] else 'OK'])
    start=20;end=start+len(data)
    ws.add_table(start,0,end,len(cols)-1,{'name':'Scenario','style':'Table Style Medium 2','columns':[{'header':c} for c in cols],'data':data})
    ws.set_row(start,52);ws.set_column('A:B',14);ws.set_column('C:C',24);ws.set_column('D:T',19);ws.freeze_panes(21,3)
    formula_map={
        'selected_accepted_qty':'[@baseline_accepted_qty]+$D$5*([@full_proposal_accepted_qty]-[@baseline_accepted_qty])',
        'selected_ordered_qty':'[@selected_accepted_qty]/[@yield_rate]',
        'selected_share':'[@selected_accepted_qty]/[@demand_accepted_qty]',
        'baseline_cost':'[@baseline_accepted_qty]*[@cost_per_accepted_unit]',
        'selected_cost':'[@selected_accepted_qty]*[@cost_per_accepted_unit]',
        'baseline_risk_proxy':'[@baseline_accepted_qty]*(1-[@otif_rate])',
        'selected_risk_proxy':'[@selected_accepted_qty]*(1-[@otif_rate])',
        'capacity_check':'IF([@selected_ordered_qty]<=[@annual_capacity]+0.000001,"OK","EXCEEDS")',
        'concentration_check':'IF([@single_source]=1,"Exempt",IF([@selected_share]<=0.700001,"OK","EXCEEDS"))'}
    for j,c in enumerate(cols):
        form=fmt['percent'] if c in ['yield_rate','otif_rate','selected_share'] else fmt['money'] if 'cost' in c else fmt['decimal']
        if c in formula_map:
            for i,row in enumerate(data):ws.write_formula(start+1+i,j,'='+formula_map[c],form,row[j])
        elif j>=4:
            for i,row in enumerate(data):ws.write(start+1+i,j,row[j],form)
    for col in [18,19]: ws.conditional_format(start+1,col,end,col,{'type':'text','criteria':'containing','value':'EXCEEDS','format':wb.add_format({'bg_color':'#F6C4BA','font_color':'#8B2A1B'})})
    stats=[
        ('Baseline modeled cost','=SUM(Scenario[baseline_cost])',sc['baseline']['cost'],fmt['money']),
        ('Selected modeled cost','=SUM(Scenario[selected_cost])',sc['proposed']['cost'],fmt['money']),
        ('Cost premium','=D14-D13',sc['cost_premium'],fmt['money']),
        ('Risk-proxy reduction','=SUM(Scenario[baseline_risk_proxy])-SUM(Scenario[selected_risk_proxy])',sc['late_risk_units_reduced'],fmt['decimal']),
        ('Hypothetical net benefit','=D16*$D$6-D15',2*sc['late_risk_units_reduced']-sc['cost_premium'],fmt['money']),
        ('Capacity / concentration breaches','=COUNTIF(Scenario[capacity_check],"EXCEEDS")+COUNTIF(Scenario[concentration_check],"EXCEEDS")',0,fmt['int']),
    ]
    for i,(label,formula,value,form) in enumerate(stats,12):
        ws.merge_range(i,0,i,2,label,fmt['header']);ws.write_formula(i,3,formula,form,value);ws.set_row(i,27)
    ws.merge_range('F13:M15',f"At full implementation, the premium is £{sc['cost_premium']:,.0f}, with a modeled {sc['late_risk_reduction_pct']:.1%} risk-proxy reduction. The implied break-even value is £{sc['break_even_cost_per_late_risk_unit']:.2f} per proxy unit. Validate the real business cost before approving.",fmt['wrap'])
    ws.merge_range('F17:M18','Yellow cells are editable. Share constraint: at most 70% of same-SKU expected accepted demand per supplier. Single-source items are exempt and require alternative supplier qualification.',fmt['wrap'])

if __name__=='__main__':
    raise SystemExit('This is the original v1 workbook generator, retained for reference. The delivered workbook is repaired v2; this entry point is disabled to prevent restoring incompatible table-reference formulas. See docs/WORKBOOK_REPAIR.md.')
