import json,tempfile,unittest
from .store import Store
from .cli import parse_source
class EnglishScopeTests(unittest.TestCase):
 def test_non_english_registration_rejected(self):
  with tempfile.TemporaryDirectory() as tmp:
   s=Store(tmp)
   try:
    s.registry['scope']['language']='en'
    with self.assertRaisesRegex(ValueError,'English-language'):s.candidate('T','https://example.org/r','Test',language='zh-CN')
    self.assertNotIn('T',s.registry['sources'])
   finally:s.close()
 def test_unknown_language_requires_review(self):
  with tempfile.TemporaryDirectory() as tmp:
   s=Store(tmp)
   try:
    s.registry['scope']['language']='en';s.candidate('T','https://example.org/r','Test')
    with self.assertRaisesRegex(ValueError,'Confirm the English'):parse_source(s,'T')
   finally:s.close()
 def test_company_subject_gate(self):
  with tempfile.TemporaryDirectory() as tmp:
   s=Store(tmp)
   try:
    s.registry['scope'].update(language='en',subject='nvidia_company')
    with self.assertRaisesRegex(ValueError,'NVIDIA company'):s.candidate('S','https://example.org/sector','Test',language='en',subject_scope='sector')
    s.candidate('T','https://example.org/nvidia-mention','Test',language='en')
    with self.assertRaisesRegex(ValueError,'Confirm the NVIDIA'):parse_source(s,'T')
   finally:s.close()
 def test_active_population_is_english_company_research(self):
  s=Store()
  try:
   reports=[v for v in s.registry['sources'].values() if v.get('kind')=='report'];self.assertEqual(len(reports),24);self.assertTrue(all((not x.get('canonical') or x.get('language')=='en') and x.get('subject_scope')=='nvidia_company' for x in reports));m=json.loads((s.root/'argument_graph_manifest.json').read_text());self.assertEqual({x['source_id'] for x in m['records']},{x['id'] for x in reports if x.get('canonical')})
  finally:s.close()
if __name__=='__main__':unittest.main()
