import base64
from fractions import Fraction as F
import json
import re
import unittest
from .store import Store
from .generate_company_revisions import generate
from .argument_graphs import build_graph

class RevisionCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store()
        cls.addClassCleanup(cls.s.close)
        cls.manifest,docs=generate(cls.s,True)
        cls.docs={d['slug']:d for d in docs}
        html=(cls.s.root/'source_lean.html').read_text()
        cls.bundle=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',html,re.S).group(1))

    def test_anchors_slice_the_correct_report(self):
        self.assertEqual(len({d['source_sha256'] for d in self.docs.values()}),5)
        self.assertEqual(set(self.docs),set(self.bundle['cases']))
        for slug,d in self.docs.items():
            view=self.bundle['cases'][slug]
            self.assertEqual(view['data']['source_sha256'],d['source_sha256'])
            if d['kind']=='html':
                self.assertNotIn('pdf',view)
                blocks={x['id']:x['text'] for x in view['data']['passages']}
                for x in d['inputs'].values():
                    a=x['anchor']
                    i,j=a['span']
                    self.assertEqual(blocks[a['block_id']][i:j],x['quote'])
            else:
                self.assertEqual(base64.b64decode(view['pdf']),(self.s.root/d['snapshot']).read_bytes())
                self.assertEqual(d['inputs']['salesBase']['fiscal_header'],'FY Apr')
                self.assertEqual(d['inputs']['large']['anchor']['page'],3)

    def test_signed_qualifiers_and_prior_values(self):
        jun=self.docs['inventory']['inputs']
        self.assertEqual((jun['profitDelta']['quote'],jun['profitDelta']['value']),('~3%','-3'))
        self.assertEqual(jun['salesDelta']['role'],'explicit_unchanged')
        self.assertEqual(jun['oldTarget']['quote'],'130')
        self.assertEqual(jun['target']['quote'],'145')
        mar=self.docs['blackwell']['inputs']
        self.assertEqual(mar['gameDrop']['value'],'-11')
        self.assertNotIn('growth',mar)
        self.assertNotIn('growth',jun)

    def test_reported_target_cannot_enter_book_valuation(self):
        d=self.docs['dbs-may']
        index=json.loads((self.s.root/'interpretations/DBS26/index.json').read_text())
        g=build_graph(self.s,index)
        pos={x['id']:i for i,x in enumerate(g['nodes'])}
        ancestors={g['nodes'][j]['id'] for j in g['closure_rows'][pos['DBS26:revision:pathLargeBuy']]}
        for k in ['src_target','impliedBook','src_netPlan','src_forwardPB','src_salesPlan']:
            self.assertNotIn('DBS26:revision:'+k,ancestors)
        for k in ['salesPath','incomePath','bookPath','pathTarget','pathReturn','src_large']:
            self.assertIn('DBS26:revision:'+k,ancestors)
        self.assertFalse(d['items']['sourceOnlyAvailable']['result'])
        self.assertTrue(d['items']['reportedLargeBuy']['result'])
        self.assertFalse(d['items']['reportedSmallBuy']['result'])

    def test_growth_scenarios_keep_original_estimate_separate(self):
        for slug in ['blackwell','inventory']:
            items=self.docs[slug]['items']
            self.assertFalse(items['sourceOnlyAvailable']['result'])
            for k in ['terminalCase0','terminalCase1']:
                self.assertIn('unknown',items[k]['assumptions'])
                self.assertNotIn('target',items[k]['sources'])
                self.assertEqual(items[k]['result']['numerator']>0,slug=='inventory')
        self.assertTrue(self.docs['roll-forward']['items']['roundingWitness']['result'])

    def test_every_instance_bound_to_the_correct_module_and_inputs(self):
        for slug,report in self.bundle['cases'].items():
            view=report['data']
            modules={m['id']:m['source'].splitlines() for m in view['modules']}
            for e in view['entries']:
                self.assertEqual('\n'.join(modules[e['module']][e['start_line']-1:e['end_line']]),e['code'])
                self.assertTrue(set(e['source_keys'])<=set(view['evidence']))
                self.assertTrue(set(e['assumption_ids'])<=set(view['assumptions']))
                if e['module'].startswith('ReportModels.'):
                    self.assertTrue(e['source_keys'],e['name'])
            self.assertEqual(len([e for e in view['entries'] if e['category']=='data']),len(self.docs[slug]['inputs']))

    def test_valuation_comparison_limits(self):
        for d in self.docs.values():
            self.assertFalse(d['full_source_valuation_reproduced'])
            self.assertFalse(d['heldout'])
            if d['kind']=='html':
                self.assertFalse(any(k.endswith('Buy') for k in d['items']))
                self.assertNotIn('rating',d['items']['targetChange']['sources'])
        self.assertEqual(self.docs['ai-guidance']['inputs']['priorRating']['quote'],'BUY')
        self.assertEqual(self.docs['ai-guidance']['inputs']['rating']['quote'],'ACCUMULATE')

if __name__=='__main__':unittest.main()
