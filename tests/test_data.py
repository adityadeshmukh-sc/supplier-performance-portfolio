"""Meaningful metric edge cases, raw-data reconciliation and scenario feasibility."""
from pathlib import Path
import unittest,sqlite3,json,importlib.util
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('build_data',ROOT/'scripts/build_data.py'); build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)

class MetricTests(unittest.TestCase):
 def fixture(self):
  c=sqlite3.connect(':memory:')
  suppliers=pd.DataFrame([['S01','Fixture supplier','UK']],columns=['supplier_id','supplier_name','country'])
  products=pd.DataFrame([['P001','Test product','Kitchenware','High',10]],columns=['product_id','product_name','category','criticality','base_price'])
  po=pd.DataFrame([[f'L{i}',f'PO{i}','S01','P001','2025-01-01','2025-01-10',100,10] for i in range(1,9)],columns=['line_id','po_id','supplier_id','product_id','order_date','promised_date','ordered_qty','unit_price'])
  rows=[['R1','L1','2025-01-08',60,0,6,2],['R2','L1','2025-01-12',40,0,4,2],
        ['R3','L2','2025-01-11',100,0,10,2],
        ['R4','L4','2025-01-09',100,5,10,2],
        ['R5','L5','2025-01-08',30,0,3,2],['R6','L5','2025-01-10',70,0,7,2],
        ['R7','L6','2026-03-01',100,0,10,2],
        ['R8','L7','2025-01-08',100,0,10,2],['R9','L7','2025-01-12',10,0,1,2],['R10','L8','2025-01-10',40,0,4,2],['R11','L8','2025-01-10',60,0,6,2]]
  receipt=pd.DataFrame(rows,columns=['receipt_id','line_id','receipt_date','received_qty','rejected_qty','freight_cost','inspection_cost'])
  for name,df in [('suppliers',suppliers),('products',products),('purchase_orders',po),('receipts',receipt)]:df.to_sql(name,c,index=False)
  c.executescript((ROOT/'sql/01_metrics.sql').read_text());d=pd.read_sql('SELECT * FROM line_metrics',c).set_index('line_id');c.close();return d
 def test_split_delivery_not_double_counted(self):
  x=self.fixture().loc['L1'];self.assertEqual(x.ordered_qty,100);self.assertEqual(x.on_time,1);self.assertEqual(x.in_full,1);self.assertEqual(x.otif,0);self.assertEqual(x.lead_time_days,11)
 def test_full_late_receipt(self):
  x=self.fixture().loc['L2'];self.assertEqual(x.on_time,0);self.assertEqual(x.in_full,1);self.assertEqual(x.otif,0)
 def test_open_line_remains_in_denominator(self):
  d=self.fixture();x=d.loc['L3'];self.assertEqual(len(d),8);self.assertEqual(x.received_qty,0);self.assertEqual(x.open_qty,100);self.assertTrue(pd.isna(x.lead_time_days))
 def test_quality_is_distinct_from_physical_delivery(self):
  x=self.fixture().loc['L4'];self.assertEqual(x.otif,1);self.assertEqual(x.quality_otif,0);self.assertEqual(x.accepted_qty,95);self.assertEqual(x.purchase_cost,1000);self.assertEqual(x.total_cost,1022)
 def test_split_full_by_due(self):
  x=self.fixture().loc['L5'];self.assertEqual(x.otif,1);self.assertEqual(x.quality_otif,1);self.assertEqual(x.lead_time_days,9)
 def test_cutoff_excludes_future_receipts(self):
  x=self.fixture().loc['L6'];self.assertEqual(x.received_qty,0);self.assertEqual(x.in_full,0)
 def test_same_date_split_receipts(self):
  x=self.fixture().loc['L8'];self.assertEqual(x.otif,1);self.assertEqual(x.lead_time_days,9);self.assertEqual(x.received_qty,100)
 def test_completion_is_first_full_receipt_not_last_receipt(self):
  x=self.fixture().loc['L7'];self.assertEqual(x.lead_time_days,7)

class ReconciliationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.lines=pd.read_csv(ROOT/'outputs/line_metrics.csv');cls.po=pd.read_csv(ROOT/'data/purchase_orders.csv');cls.receipts=pd.read_csv(ROOT/'data/receipts.csv');cls.summary=json.loads((ROOT/'outputs/summary.json').read_text())
 def test_independent_raw_receipt_calculation(self):
  # Recompute each line directly from raw records in Python, independently of SQL views.
  rows=self.lines.set_index('line_id')
  for p in self.po.itertuples():
   receipts=self.receipts[(self.receipts.line_id==p.line_id)&(self.receipts.receipt_date<='2026-02-28')].sort_values(['receipt_date','receipt_id'])
   received=int(receipts.received_qty.sum());rejected=int(receipts.rejected_qty.sum());due=receipts[receipts.receipt_date<=p.promised_date]
   x=rows.loc[p.line_id]
   self.assertEqual(x.received_qty,received);self.assertEqual(x.accepted_qty,received-rejected)
   self.assertEqual(x.on_time,int(len(due)>0));self.assertEqual(x.in_full,int(received>=p.ordered_qty));self.assertEqual(x.otif,int(due.received_qty.sum()>=p.ordered_qty));self.assertEqual(x.quality_otif,int((due.received_qty-due.rejected_qty).sum()>=p.ordered_qty))
   total=round(received*p.unit_price,2)+receipts.freight_cost.sum()+receipts.inspection_cost.sum()+2*rejected
   self.assertAlmostEqual(x.total_cost,total,places=6)
   completions=receipts[receipts.received_qty.cumsum()>=p.ordered_qty]
   if len(completions):self.assertEqual(x.lead_time_days,(pd.Timestamp(completions.iloc[0].receipt_date)-pd.Timestamp(p.order_date)).days)
   else:self.assertTrue(pd.isna(x.lead_time_days))
 def test_reproducible_generation(self):
  generated=build.generate()
  for key,frame in generated.items():
   saved=pd.read_csv(ROOT/f'data/{key}.csv');pd.testing.assert_frame_equal(saved,frame,check_dtype=False)
 def test_scenario_preserves_demand_and_capacity(self):
  a=pd.read_csv(ROOT/'outputs/scenario_allocations.csv')
  np.testing.assert_allclose(a.groupby('product_id').baseline_accepted_qty.sum(),a.groupby('product_id').proposed_accepted_qty.sum())
  self.assertTrue((a.proposed_ordered_qty<=a.annual_capacity+1e-8).all())
  self.assertTrue((a.loc[~a.single_source,'proposed_share']<=.7+1e-8).all())
  self.assertAlmostEqual(a.baseline_cost.sum(),self.summary['scenario']['baseline']['cost'])
  self.assertAlmostEqual(a.proposed_cost.sum(),self.summary['scenario']['proposed']['cost'])
 def test_scenario_cost_not_double_counting_reject_purchase_cost(self):
  a=pd.read_csv(ROOT/'outputs/scenario_allocations.csv')
  np.testing.assert_allclose(a.cost_per_accepted_unit,(a.quote_unit_price+a.freight_per_unit+2*a.rejection_rate)/(1-a.rejection_rate))
 def test_rate_denominator_and_row_counts(self):
  summary=self.summary['overall'];self.assertEqual(summary['line_count'],1200)
  self.assertAlmostEqual(summary['rejection_rate'],self.receipts.rejected_qty.sum()/self.receipts.received_qty.sum())
  self.assertEqual(self.lines.line_id.nunique(),1200)
 def test_all_validation_flags_true(self):
  self.assertTrue(all(self.summary['validation'].values()));self.assertTrue(all(self.summary['scenario']['validation'].values()))

if __name__=='__main__':unittest.main(verbosity=2)
