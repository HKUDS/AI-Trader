import json,unittest
from unittest.mock import patch
from .store import Store
from .remaining_dbs_specs import NOV
from .interpret_remaining_dbs import build
from .argument_graphs import build_graph,EDGE_MAP,generate
from .freshness import reading_is_current
class ArgumentReadingTests(unittest.TestCase):
 def setUp(self):self.s=Store()
 def tearDown(self):self.s.close()
 def index(self,sid):return json.loads((self.s.root/'interpretations'/sid/'index.json').read_text())
 def test_native_value_preserved(self):
  i=self.index(NOV);d=json.loads((self.s.root/i['file']).read_text());c=next(x for x in d['cells'] if x['metric']=='ebitda_margin' and x['period']=='FY2026(A)');self.assertEqual(c['raw_value'],'61.9');calc=next(x for x in d['computations'] if x['id'].endswith(':ebitda_margin_2026'));self.assertFalse(calc['nominal_match']);self.assertEqual(d['timing'][1]['available_on_header_date'],'not_established')
 def test_support_is_not_derivation(self):
  with patch.dict(EDGE_MAP,{'supports_candidate':'derives'}):
   with self.assertRaisesRegex(ValueError,'promote a reported fact'):build_graph(self.s,self.index(NOV))
 def test_revision_invalidates_reading(self):
  i=self.index(NOV);s=self.s.registry['sources'][NOV];old=s['canonical']['canonical_sha256'];self.assertTrue(reading_is_current(self.s,i))
  try:s['canonical']['canonical_sha256']='0'*64;self.assertFalse(reading_is_current(self.s,i))
  finally:s['canonical']['canonical_sha256']=old
 def test_current_company_population(self):
  m=generate(self.s,True);parsed={k for k,v in self.s.registry['sources'].items() if v.get('kind')=='report' and v.get('canonical')};self.assertEqual({x['source_id'] for x in m['records']},parsed);self.assertEqual(len(parsed),22);self.assertEqual(m['acquired_without_first_reading'],[]);self.assertGreater(sum(x['unlinked_blocks'] for x in m['records']),0);self.assertEqual(build(self.s,NOV,True),self.index(NOV))
if __name__=='__main__':unittest.main()
