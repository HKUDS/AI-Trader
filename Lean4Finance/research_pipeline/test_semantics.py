import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from .logical import build_logical, statements, roles
from .parse import parse_document
from .reconcile_sec import select_as_of
from .store import Store, write_json
from .validate_interpretation import validate_objects
from .freshness import reading_is_current


class SemanticsTests(unittest.TestCase):
    def test_source_segmentation_change_invalidates_old_reading(self):
        with tempfile.TemporaryDirectory() as temp:
            s=Store(temp)
            try:
                source=s.candidate('T','https://example.org/t','Test');snap=s.snapshot('T',b'<html>frozen</html>')
                canonical=s.root/'canonical.json';write_json(canonical,parse_document(s.root/snap['file'],source,snap))
                ch=hashlib.sha256(canonical.read_bytes()).hexdigest();source['canonical']={'file':'canonical.json','canonical_sha256':ch}
                logical=s.root/'logical.json';write_json(logical,{'version':1,'canonical_sha256':ch})
                lh=hashlib.sha256(logical.read_bytes()).hexdigest();source['logical']={'file':'logical.json','sha256':lh}
                reading=s.root/'reading.json';write_json(reading,{'source_id':'T','source_sha256':snap['sha256'],'logical_sha256':lh})
                index={'file':'reading.json','sha256':hashlib.sha256(reading.read_bytes()).hexdigest()}
                self.assertTrue(reading_is_current(s,index))
                write_json(logical,{'version':2,'canonical_sha256':ch});source['logical']['sha256']=hashlib.sha256(logical.read_bytes()).hexdigest()
                self.assertFalse(reading_is_current(s,index))
            finally:s.close()

    def test_inline_link_words_stay_in_the_sentence(self):
        payload=b'''<html><div id="report"><h1>NVIDIA Test March 21, 2023</h1><div class="content-reports"><p>Intel's recent <a href="https://example.org/deal">acquisition</a> of Mobileye changed expectations.</p><p>Buy at <a href="https://example.org/quote">100</a>, subject to the <b>same</b> conditions.</p><p><a href="/login">To download full PDF, please log in here.</a></p></div></div></html>'''
        with tempfile.TemporaryDirectory() as temp:
            s=Store(temp)
            try:
                source=s.candidate('T','https://www.stocksbnb.com/reports/t','Phillip');snap=s.snapshot('T',payload)
                c=parse_document(s.root/snap['file'],source,snap);path=s.root/'canonical.json';write_json(path,c)
                source['canonical']={'file':'canonical.json','canonical_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
                out=build_logical(s,'T');d=json.loads((s.root/out['file']).read_text())
                self.assertIn("Intel's recent acquisition of Mobileye changed expectations.",[b['text'] for b in d['blocks']])
                self.assertIn('Buy at 100, subject to the same conditions.',[b['text'] for b in d['blocks']])
                self.assertFalse(any(b['kind']=='control' and b['text'] in {'acquisition','100'} for b in d['blocks']))
                self.assertTrue(any(b['kind']=='control' and b['text'].startswith('To download') for b in d['blocks']))
                self.assertEqual(d['coverage']['selected_report_text_spans'],d['coverage']['assigned_text_spans'])
            finally:s.close()

    def test_frozen_interpretation_rejects_anchor_role_and_graph_tampering(self):
        root=Path(__file__).resolve().parent.parent/'corpus/nvidia'
        index=root/'interpretations/DBS26/index.json'
        if not index.exists():self.skipTest('Development source fixture not installed')
        d=json.loads((root/json.loads(index.read_text())['file']).read_text())
        registry=json.loads((root/'registry.json').read_text())
        logical=json.loads((root/registry['sources']['DBS26']['logical']['file']).read_text())
        validate_objects(d,logical)
        value=copy.deepcopy(d);value['cells'][0]['raw_value']='999'
        with self.assertRaisesRegex(ValueError,'Cell value'):validate_objects(value,logical)
        role=copy.deepcopy(d);next(c for c in role['cells'] if c['epistemic_role']=='forecast')['epistemic_role']='source_reported_historical'
        with self.assertRaisesRegex(ValueError,'Forecast upgraded'):validate_objects(role,logical)
        missing=copy.deepcopy(d);missing['block_dispositions'].pop()
        with self.assertRaisesRegex(ValueError,'Disposition coverage'):validate_objects(missing,logical)
        support=copy.deepcopy(d);next(e for e in support['edges'] if e['kind']=='supports_candidate')['is_deductive_entailment']=True
        with self.assertRaisesRegex(ValueError,'support upgraded'):validate_objects(support,logical)
        graph=copy.deepcopy(d);graph['edges']=[e for e in graph['edges'] if e['kind']!='derivation_input']
        with self.assertRaisesRegex(ValueError,'Decorative graph'):validate_objects(graph,logical)

    def test_publisher_body_coverage_and_disclosure_are_not_financial_claims(self):
        payload=b'''<html><body><nav>Unrelated 900</nav><div id="report"><h1>NVIDIA Corporation Test March 21, 2023</h1><div class="content-reports"><h2>Research</h2><p>Revenue <b>grew 10%</b>. We forecast 20% growth.</p><h2>Important Information</h2><p>Forecasts are uncertain. Historical returns were 30%.</p></div></div></body></html>'''
        with tempfile.TemporaryDirectory() as temp:
            s=Store(temp)
            try:
                source=s.candidate('T','https://www.stocksbnb.com/reports/t','Phillip');snap=s.snapshot('T',payload)
                canonical=parse_document(s.root/snap['file'],source,snap);path=s.root/'canonical.json';write_json(path,canonical)
                source['canonical']={'file':'canonical.json','canonical_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
                a=build_logical(s,'T');first=json.loads((s.root/a['file']).read_text());b=build_logical(s,'T')
                self.assertEqual(a['sha256'],b['sha256']);self.assertEqual(first['coverage']['selected_report_text_spans'],first['coverage']['assigned_text_spans'])
                self.assertFalse(any('900' in b['text'] for b in first['blocks']))
                disclosure=next(b for b in first['blocks'] if 'uncertain' in b['text'])
                self.assertEqual(disclosure['role_candidates'],['disclosure']);self.assertEqual(disclosure['statement_candidates'],[])
                research=next(b for b in first['blocks'] if 'grew' in b['text'])
                self.assertEqual(len(research['statement_candidates']),2)
                self.assertTrue(all(c['truth_status']=='not_asserted' for c in research['statement_candidates']))
            finally:s.close()

    def test_one_sentence_can_have_multiple_roles(self):
        result=roles('Revenue grew due to demand, and we expect growth to continue.')
        self.assertTrue({'historical_report','forecast','causal_hypothesis'}<=set(result))
        text='Growth was 3.5%. We expect 4.2%.'
        for a,b,value in statements(text):self.assertEqual(text[a:b],value)

    def test_sec_selection_cannot_use_future_filing_or_fy_as_period(self):
        values=[{'start':'2023-01-30','end':'2024-01-28','filed':'2024-02-21','fy':2024,'form':'10-K','accn':'a','val':100},
          {'start':'2023-01-30','end':'2024-01-28','filed':'2025-02-26','fy':2025,'form':'10-K','accn':'b','val':101},
          {'start':'2023-01-30','end':'2024-01-28','filed':'2026-02-25','fy':2026,'form':'10-K','accn':'c','val':102},
          {'start':'2024-01-29','end':'2025-01-26','filed':'2025-02-26','fy':2025,'form':'10-K','accn':'b','val':200}]
        data={'facts':{'us-gaap':{'Revenues':{'units':{'USD':values}}}}}
        r=select_as_of(data,'Revenues','USD','2023-01-30','2024-01-28','2025-09-04')
        self.assertEqual(r['record']['val'],101);self.assertEqual(r['record']['fy'],2025)
        with self.assertRaises(ValueError):select_as_of(data,'Revenues','SGD','2023-01-30','2024-01-28','2025-09-04')
        other=copy.deepcopy(data);conflict=copy.deepcopy(values[1]);conflict['val']=999
        other['facts']['us-gaap']['Revenues']['units']['USD'].append(conflict)
        with self.assertRaisesRegex(ValueError,'Conflicting'):select_as_of(other,'Revenues','USD','2023-01-30','2024-01-28','2025-09-04')


if __name__=='__main__':unittest.main()
