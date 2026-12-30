import base64,hashlib,json,re,unittest
from .store import Store,PROJECT
from .build_source_lean_view import build_data

class SourceLeanViewTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  s=Store()
  try:cls.data,cls.pdf=build_data(s)
  finally:s.close()
  cls.by={e['name']:e for e in cls.data['entries']}
 def test_actual_code_slices_preserved(self):
  for e in self.data['entries']:
   lines=(PROJECT/e['file']).read_text().splitlines();self.assertEqual(e['code'],'\n'.join(lines[e['start_line']-1:e['end_line']]))
  for m in self.data['modules']:self.assertEqual(m['source'],(PROJECT/m['file']).read_text())
 def test_numeric_source_keeps_value_and_table_context(self):
  e=self.by['src_revenue28'];self.assertEqual(e['mapping'],'direct');self.assertEqual(e['source_pages'],[2]);s=self.data['evidence']['revenue28'];self.assertEqual(s['value']['numerator'],733933);self.assertEqual(s['period'],'FY2028(F)');self.assertGreaterEqual(len(s['locations']),4);self.assertTrue(any('FY2028(F)' in x['label'] for x in s['locations']))
 def test_target_inputs_do_not_include_reported_target(self):
  self.assertNotIn('reportedTarget',self.by['baseline_target']['source_keys']);self.assertIn('reportedTarget',self.by['inverseEPS']['source_keys']);self.assertEqual(set(self.by['calibratedNetMargin']['source_keys']),{'profit28','revenue28'});self.assertTrue(self.by['baseline_target']['assumption_ids'])
 def test_constructed_examples_have_no_invented_source(self):
  for name in ['capacityCounterexample','marginCounterexample','valuationCounterexample','cashCounterexample']:
   e=self.by[name];self.assertEqual(e['mapping'],'none');self.assertEqual(e['source_keys'],[])
  self.assertEqual(self.by['revenue']['mapping'],'context');self.assertTrue(all(k.startswith('claim:') for k in self.by['revenue']['source_keys']))
 def test_every_highlight_stays_on_its_source_page(self):
  pages={p['number']:p for p in self.data['pages']}
  for evidence in self.data['evidence'].values():
   for loc in evidence['locations']:
    p=pages[loc['page']]
    for x0,y0,x1,y1 in loc['rects']:self.assertTrue(0<=x0<x1<=p['width'] and 0<=y0<y1<=p['height'])
 def test_standalone_bundle_contains_original_pdf_and_renderer(self):
  text=(PROJECT/'corpus/nvidia/source_lean.html').read_text();payload=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',text,re.S).group(1));self.assertEqual(base64.b64decode(payload['pdf']),self.pdf.read_bytes());self.assertEqual(hashlib.sha256(base64.b64decode(payload['pdf'])).hexdigest(),self.data['pdf_sha256']);self.assertTrue(base64.b64decode(payload['pdfjs']).startswith(b'/**'));self.assertNotRegex(text,r'<script[^>]+src=');self.assertNotRegex(text,r'<link[^>]+rel=["\']stylesheet')
if __name__=='__main__':unittest.main()
