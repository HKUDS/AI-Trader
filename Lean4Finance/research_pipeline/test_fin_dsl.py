from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import json,re,unittest
from .fin_dsl import Store,PROJECT,CheckError,compile_document
from .verify_fin_dsl import spec,check_log,LOGS
from .dsl_view import summary,published
from .program_check import check
from .blind import candidate,candidate_v2
from .blind.public_checks import controls

class FinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        cls.data=summary(cls.s);cls.docs=cls.data['docs']
        cls.nov=next(x for x in cls.docs if x['slug']=='dbs-nov')
        cls.html=(cls.s.root/'finlean.html').read_text()

    def test_coverage(self):
        self.assertEqual(len(self.docs),6)
        self.assertEqual(len(self.data['proofs']),40)
        self.assertEqual({check(d,self.docs)['route'] for d in self.docs},{'discounted','book','earnings'})
        self.assertEqual(sum(self.data['counts']['cases'].values()),6075)
        self.assertEqual(sum(len(d['evidence']['rules']) for d in self.docs),31)
        for d in self.docs:
            self.assertFalse(set(d['inputs'])&set(d['comparisonOnly']))
            self.assertEqual(self.data['baseline'][d['module']][-1],'U')
            if d['program']['valuation']=='DCF':self.assertIsNone(d['program']['policy'])

    def test_source_tampering(self):
        for key in ['period','basis','issuer','available','role','version','value','source','unit']:
            d=deepcopy(self.nov);d['observations']['profit28'][key]='changed'
            with self.assertRaises(CheckError):check(d,self.docs)
        d=deepcopy(self.nov);d['program']['asOf']='2026-11-18'
        with self.assertRaises(CheckError):compile_document(d)

    def test_no_target_implicit_or_explicit(self):
        for expr in ['reportedTarget','scale(reportedTarget,1)','twice','price','__import__("os")','x[2]']:
            d=deepcopy(self.nov);d['program']['bindings']['twice']='reportedTarget' if expr=='twice' else '1'
            d['program']['ops'][0]=expr
            with self.assertRaises(CheckError):compile_document(d)
        d=deepcopy(self.nov);d['program']['bindings']['capacity']='demand';d['program']['bindings']['demand']='capacity'
        with self.assertRaises(CheckError):compile_document(d)

    def test_missing_does_not_mean_denied(self):
        e=self.nov['evidence']
        leaves={k:'U' for k in e['missing']}
        self.assertEqual(spec(e,leaves)['buy'],'U')
        for status in 'SUR':
            leaves['pricingRule']=status
            self.assertEqual(spec(e,leaves)['sustainPE'],status)
        leaves.update(ratio='R',memory='R')
        self.assertEqual(spec(e,leaves)['buy'],'R')
        leaves['ratio']='S';self.assertEqual(spec(e,leaves)['buy'],'S')

    def test_graph_rejects_cycle_or_target(self):
        for key in ['reportedTarget','buy','neverDeclared']:
            d=deepcopy(self.nov);d['evidence']['rules']['orders']=[[key]]
            with self.assertRaises(CheckError):compile_document(d)

    def test_no_foreign_policy_or_approx_as_fact(self):
        inv=deepcopy(next(d for d in self.docs if d['slug']=='inventory'))
        inv['program']['policy']=['quote',0,'large']
        with self.assertRaises(CheckError):compile_document(inv)
        inv['program']['policy']=None
        inv['program']['bindings']['demand']='forecast(base(200),profitDelta)'
        with self.assertRaises(CheckError):compile_document(inv)
        d=deepcopy(self.nov);d['program']['route'][2]='revenue28'
        with self.assertRaises(CheckError):compile_document(d)

    def test_log_mutants(self):
        text=(self.s.root/'verification'/LOGS[-1]).read_text()
        line=next(x for x in text.splitlines() if x.startswith('G|'))
        order=next(x for x in text.splitlines() if x.startswith('F|'))
        for bad in [text.replace(line,line[:-1]+'X',1),text.replace(order,order[:-1]+'S',1),text.replace(line,'',1)]:
            with self.assertRaises(CheckError):check_log(self.s,self.docs,bad)

    def test_sealed_results(self):
        d=self.data;h=d['freeze'];r=d['standby']
        self.assertEqual(h['size'],270);self.assertEqual(r['size'],264)
        self.assertEqual(d['score']['groups']['published'],dict(correct=6,total=6,missing=0))
        self.assertEqual(sum(g['correct'] for g in d['score']['groups'].values()),259)
        self.assertEqual(d['score']['groups']['PE']['missing'],11)
        self.assertNotIn('gold.private',self.html)
        self.assertNotIn('"answers":',self.html)
        self.assertEqual(len(h['real']['reports']),4)
        self.assertFalse((self.s.root/'verification/hidden_R1_result.json').exists())
        self.assertEqual(h['real']['excluded']+h['real']['duplicates']+h['real']['eligible'],20)

    def test_open_fix(self):
        for arg in ['0.333333333333333333','1/30000000000000000']:
            with self.assertRaises(ValueError):candidate.num(arg)
            self.assertIn('/',candidate_v2.num(arg))
        for arg in ['(1:ℚ)','3.0e100','9'*38]:
            with self.assertRaises(ValueError):candidate_v2.num(arg)
        self.assertEqual(len(controls()[0]),self.data['transport']['correct'])

    def test_html_consistency(self):
        content=json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>',self.html,re.S)[1])
        self.assertEqual(content,published(self.s))
        self.assertIn('finlean.html',(self.s.root/'review.html').read_text())
        for p in content['proofs']:
            self.assertTrue(p['code'].startswith('theorem '+p['name']))
            self.assertIn(p['code'],(PROJECT/p['file']).read_text())

if __name__=='__main__':unittest.main()
