import json,re,unittest
from copy import deepcopy
from fractions import Fraction as F
from .store import Store,PROJECT
from .source_audit import generate,validate,solve,CORE
from .verify_source_audit import current,cross_check,theorem_names
from .verification_helpers import ALLOWED_AXIOMS

def node(d,key):
    return next(n for n in d['nodes'] if n['id']==key)

class SourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        cls.doc=generate(cls.s)
        cls.docs={d['slug']:d for d in cls.doc['reports']}
        cls.cert=current(cls.s,cls.doc)

    def test_complete_build_and_no_unapproved_axioms(self):
        self.assertEqual(len(self.docs),6)
        self.assertEqual(len({d['source_sha256'] for d in self.docs.values()}),6)
        self.assertEqual(self.cert['nodes'],106)
        self.assertEqual(theorem_names(self.doc),list(self.cert['proof_axioms']))
        self.assertTrue(all(set(v)<=ALLOWED_AXIOMS for v in self.cert['proof_axioms'].values()))
        self.assertEqual(len(self.cert['rejected_controls']),3)
        self.assertFalse(self.cert['complete_source_conclusion_verified'])

    def test_no_stress_parameters_or_synthetic_shares(self):
        d=deepcopy(self.docs['dbs-nov'])
        n=node(d,'valueGap')
        self.assertEqual(set(n['footprint']),{'price','largeThreshold','multiple','claim:total_return'})
        self.assertEqual(d['claims']['multiple']['value'],'13')
        d['claims']['multiple'].update(source='S6',value='9')
        with self.assertRaisesRegex(ValueError,'synthetic'):validate(d)
        d=deepcopy(self.docs['dbs-nov'])
        node(d,'valueGap')['inputs'].append('shareShock')
        with self.assertRaisesRegex(ValueError,'synthetic'):validate(d)

    def test_goal_leakage_including_transitive_edges(self):
        d=deepcopy(self.docs['dbs-nov'])
        node(d,'valuationGap')['inputs'].append('reportedTarget')
        with self.assertRaisesRegex(ValueError,'Circular'):validate(d)
        d=deepcopy(self.docs['dbs-may'])
        node(d,'valueCut')['uses'].append('largeBuy')
        with self.assertRaisesRegex(ValueError,'leakage'):validate(d)
        d=deepcopy(self.docs['dbs-nov'])
        node(d,'valueCut')['uses'].append('valueCut')
        with self.assertRaisesRegex(ValueError,'Cycle'):validate(d)

    def test_conflict_and_model_never_become_sources(self):
        for key in ('yoySales2027','deliveryBridge'):
            d=deepcopy(self.docs['dbs-may'])
            node(d,'largeBuy')['uses'].append(key)
            with self.assertRaisesRegex(ValueError,'upstream'):validate(d)

    def test_may_conflict_and_minimal_repair(self):
        d=self.docs['dbs-may'];n=node(d,'yoySales2027')
        self.assertEqual([d['claims'][k]['quote'] for k in n['inputs']],['215,938','392,144','81.2'])
        self.assertTrue(all('FY Apr' in d['claims'][k]['period'] for k in n['inputs']))
        self.assertEqual(n['status'],'conflict')
        self.assertEqual(F(n['data']['gap']),F('754.96875'))
        self.assertEqual(F(n['data']['restored']),F(392144,215938))
        self.assertEqual(len(n['proofs']),2)
        self.assertEqual(self.cert['checks']['minimal_conflicts'],24)
        self.assertEqual(self.cert['checks']['boxes'],61)

    def test_rounding_touch_and_intersection(self):
        self.assertTrue(solve(*map(F,(2,5,2,0,1,0)))['touch'])
        self.assertIn('gap',solve(*map(F,(2,6,2,0,1,0))))
        self.assertIn('gap',solve(*map(F,(2,2,2,0,1,0))))
        with self.assertRaises(ValueError):solve(*map(F,(0,2,2,0,0,0)))
        # Point values imply 14.2857%, yet integer-rounded P/E multiples admit 13%.
        self.assertEqual(node(self.docs['roll-forward'],'peerDiscount')['status'],'compatible')

    def test_positive_and_negative_witnesses_recomputed(self):
        self.assertEqual(self.cert['checks']['witnesses'],14)
        for d in self.docs.values():
            for n in d['nodes']:
                if n['status']!='open':continue
                altered=deepcopy(d);z=node(altered,n['id'])['data'];z['yes']=z['no']
                with self.assertRaisesRegex(ValueError,'mismatch'):cross_check({'reports':[altered]})

    def test_disclosure_boundaries_and_rounded_buy(self):
        for d in self.docs.values():
            self.assertEqual(node(d,'mandate')['status'],'missing')
            if d['publisher']=='Phillip':
                self.assertNotIn('largeThreshold',d['claims'])
                self.assertFalse(node(d,'mandate')['proofs'])
                self.assertEqual(node(d,'upsideGap')['status'],'open')
                continue
            self.assertEqual(node(d,'valuationGap')['status'],'missing')
            self.assertGreater(F(node(d,'largeBuy')['data']['buffer']),0)
            self.assertIn('largeBuyMinimal',node(d,'largeBuy')['proofs'])
        self.assertEqual(node(self.docs['dbs-may'],'smallBuy')['status'],'open')
        self.assertEqual(node(self.docs['dbs-nov'],'smallBuy')['status'],'forced')
        self.assertEqual(F(node(self.docs['dbs-nov'],'valueCut')['data']['cut']),F('138.083'))
        self.assertEqual(node(self.docs['dbs-nov'],'timing')['status'],'review')

    def test_approximation_is_not_an_exact_patmi_assumption(self):
        d=self.docs['inventory']
        self.assertIn('~',d['claims']['profitDelta']['quote'])
        self.assertNotIn('ratio',node(d,'marginEffect')['data'])
        self.assertIn('hc : new < old',(PROJECT/d['file']).read_text())
        self.assertEqual(node(self.docs['blackwell'],'marginEffect')['data']['ratio'],'97/105')

    def test_html_and_every_link_to_proof_and_evidence(self):
        html=(self.s.root/'source_lean.html').read_text()
        b=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',html,re.S)[1])
        audit=(self.s.root/'source_audit.html').read_text()
        dashboard=json.loads(re.search(r'<script id="auditData" type="application/json">(.*?)</script>',audit,re.S)[1])
        self.assertEqual(dashboard['verified']['digest'],self.cert['ledger_sha256'])
        for d in dashboard['reports']:
            slug=d['slug'];data=(b if slug=='dbs-nov' else b['cases'][slug])['data']
            self.assertEqual(d['source_id'],data['source_id'])
            self.assertEqual(data['modules'][5]['source'],(PROJECT/CORE).read_text())
            entries={e['name']:e for e in data['entries'] if e['module']==d['module']}
            for n in d['nodes']:
                if not n['proofs']:
                    keys=data['audit_ref']['ref-'+n['id']]['source_keys']
                    self.assertTrue(keys and set(keys)<=data['evidence'].keys())
                for name in n['proofs']:
                    e=entries[name]
                    self.assertEqual(e['code'],d['code'][name])
                    self.assertIn(e['id'],self.cert['proof_axioms'])
                    self.assertEqual(e['source_keys'],n['inputs'] or n['context'])
                    for k in e['source_keys']:
                        self.assertTrue(data['evidence'][k]['locations'])
                        if k.startswith('cell'):
                            self.assertEqual(data['evidence'][k]['locations'][0]['page'],2)
                            self.assertEqual(data['evidence'][k]['quote'],d['claims'][k]['quote'])

if __name__=='__main__':unittest.main()
