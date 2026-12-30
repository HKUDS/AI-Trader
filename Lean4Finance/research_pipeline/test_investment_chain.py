import copy,json,unittest
from .store import Store,PROJECT
from .investment_chain_reading import build
from .generate_investment_chain import generate,values,evaluate,frac,MP,PREFIX,SID
from .argument_graphs import build_graph
class InvestmentChainTests(unittest.TestCase):
 def setUp(self):
  self.s=Store();self.i,self.d=build(self.s,True);self.p=json.loads((PROJECT/'research_v2/investment_chain_protocol.json').read_text())
 def tearDown(self):self.s.close()
 def test_report_target_cannot_calibrate_forward_outputs(self):
  d=copy.deepcopy(self.d);x=next(x for x in d['inputs'] if x['key']=='reportedTarget');x['value']={'numerator':9999,'denominator':1};self.assertEqual(evaluate(values(d,self.p,{})),evaluate(values(self.d,self.p,{})))
 def test_units_rejected_before_valuation(self):
  d=copy.deepcopy(self.d);next(x for x in d['inputs'] if x['key']=='marketCap')['unit']='USD_million'
  with self.assertRaisesRegex(ValueError,'unit mismatch'):values(d,self.p,{})
 def test_capacity_and_margin_counterexamples(self):
  a=evaluate(values(self.d,self.p,{}));b=evaluate(values(self.d,self.p,{'opportunityMultiplier':'6/5'}));self.assertEqual(a['sales'],b['sales']);self.assertEqual(a['target'],b['target']);stress=evaluate(values(self.d,self.p,{'netMargin':'0'}));self.assertEqual(stress['earnings'],0);self.assertLess(stress['expectedReturn'],10)
 def test_future_calendar_and_source_margin_remain_distinct(self):
  m=values(self.d,self.p,{});x={x['key']:frac(x['value']) for x in self.d['inputs']};self.assertNotEqual(m['netMargin']*100,x['printedMargin28']);self.assertNotEqual(evaluate(m)['alignedEarnings'],x['profit28']);self.assertGreater(self.d['time']['quote_date'],self.d['time']['header_date']);self.assertFalse(self.d['source_target_reproduced'])
 def test_full_path_has_no_target_or_side_FCF_feedback(self):
  m,_=generate(self.s,True);parent=json.loads((self.s.root/'interpretations'/SID/'index.json').read_text());g=build_graph(self.s,parent);pos={x['id']:j for j,x in enumerate(g['nodes'])}
  for row in m['scenarios']:
   key=row['key'];anc={g['nodes'][j]['id'] for j in g['closure_rows'][pos[MP+key+'_buy']]};self.assertNotIn(PREFIX+'cell:reportedTarget',anc);self.assertNotIn(MP+key+'_fcf',anc);self.assertTrue({MP+key+'_'+x for x in ['sales','earnings','alignedEarnings','earningsPerShare','target','expectedReturn']}<=anc)
 def test_pressure_parameter_replaces_original_numeric_dependency(self):
  _,ext=generate(self.s,True);step=next(x for x in ext['steps'] if x['id']==MP+'executionStress_target');self.assertNotIn(PREFIX+'cell:multiple',step['input_ids']);step=next(x for x in ext['steps'] if x['id']==MP+'executionStress_earnings');self.assertNotIn(MP+'calibratedNetMargin',step['input_ids'])
if __name__=='__main__':unittest.main()
