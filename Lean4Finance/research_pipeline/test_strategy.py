import json,unittest
from fractions import Fraction
from .store import Store,PROJECT
from .generate_strategy import generate,load_batch
from .verify_strategy import compare
class CompanyNoteTests(unittest.TestCase):
 def test_company_inputs_and_missing_fill_preserved(self):
  s=Store()
  try:
   _,docs=load_batch(s);self.assertEqual({d['source_id'] for _,d in docs},{'psr-1c896873b1ab','psr-483a679045a0'});d=next(d for _,d in docs if d['source_id']=='psr-1c896873b1ab');self.assertFalse(d['image_table_readings'][0]['actual_fill_verified']);self.assertEqual(d['numeric_models'][0]['inputs']['entry']['source_anchor']['column_header'],'Entry')
  finally:s.close()
 def test_models_regenerate(self):
  s=Store()
  try:m=generate(s,True);self.assertEqual(m['source_count'],2);self.assertEqual(m['model_count'],9)
  finally:s.close()
 def test_reference_catches_wrong_return_sign(self):
  s=Store()
  try:_,docs=load_batch(s)
  finally:s.close()
  p=json.loads((PROJECT/'research_v2/strategy_protocol.json').read_text());models=[m for _,d in docs for m in d['numeric_models']];actual={m['id']:Fraction(m['value']['numerator'],m['value']['denominator']) for m in models};m=next(x for x in models if x['kind']=='return');actual[m['id']]=-actual[m['id']];r=compare(p,docs,actual);self.assertFalse(r['all_agree']);self.assertFalse(next(x for x in r['results'] if x['id']==m['id'])['agrees'])
if __name__=='__main__':unittest.main()
