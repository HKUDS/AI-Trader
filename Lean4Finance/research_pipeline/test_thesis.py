import base64,json,re,unittest
from fractions import Fraction as F
from itertools import product
from .store import Store,PROJECT
from .generate_thesis import generate,read_case
from .thesis_search import STAGES,point,order,evaluate
from .verify_thesis import verify_trace,current

class ThesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        _,docs,cls.grids=generate(cls.s,True)
        cls.docs={d['slug']:d for d in docs}
        cls.proof=json.loads((cls.s.root/'verification/thesis_result.json').read_text())
    def test_actual_lean_sets_and_every_stage(self):
        log=(self.s.root/'verification/thesis_execution.log').read_text()
        self.assertEqual(verify_trace(log,self.docs.values(),self.grids),self.proof['constrained_sets'])
        self.assertTrue(current(self.s,self.proof))
        repeated=next(x for x in log.splitlines() if x.startswith('CASE|'))
        with self.assertRaisesRegex(ValueError,'Duplicate'):verify_trace(log+'\n'+repeated,self.docs.values(),self.grids)
    def test_each_grid_has_independent_counterexamples(self):
        for slug,d in self.docs.items():
            rows=self.grids[slug];summary=d['summary'];base=rows[(0,)*6]
            self.assertEqual(len(rows),len(list(product(*(axis[2] for axis in d['spec']['axes'])))))
            candidates=[idx for idx,r in rows.items() if r['premise'] and r['pass']!=base['pass']]
            idx=tuple(summary['nearest']['index'])
            self.assertEqual(idx,min(candidates,key=order))
            same=rows[tuple(summary['matched']['index'])]
            self.assertEqual((same['sales'],same['net']),(base['sales'],base['net']))
            self.assertNotEqual(same['pass'],base['pass'])
            self.assertNotEqual(rows[tuple(summary['reportWitness']['index'])]['meetsReport'],base['meetsReport'])
            j=tuple(summary['joint']['index'])
            for subset in product(*[([0,v] if v else [0]) for v in j]):
                if subset!=j:
                    self.assertEqual(rows[subset]['pass'],base['pass'])
                    self.assertTrue(rows[subset]['premise'])
            self.assertNotEqual(rows[j]['pass'],base['pass'])
    def test_strict_roots_and_both_directions(self):
        for slug,d in self.docs.items():
            spec=d['spec'];_,x,_=read_case(self.s,slug,spec);cut=d['summary']['cutoff']
            r=F(cut['root']);k=point(spec,(0,)*6)
            def run(z):return evaluate(slug,x,{**k,cut['driver']:z})
            self.assertEqual(run(r)['gap'],0)
            self.assertFalse(run(r)['pass'])
            self.assertEqual(run(r+F(1,100000))['pass'],cut['operator']=='>')
            self.assertEqual(run(r-F(1,100000))['pass'],cut['operator']=='<')
    def test_no_price_or_rating_feedback(self):
        for slug,d in self.docs.items():
            spec=d['spec'];_,x,_=read_case(self.s,slug,spec);k=point(spec,(0,)*6)
            result=evaluate(slug,x,k)
            altered=evaluate(slug,{**x,'target':F(999999),'reportedTarget':F(999999)},k)
            self.assertEqual([result[z] for z in STAGES],[altered[z] for z in STAGES])
            self.assertNotEqual(result['reportHurdle'],altered['reportHurdle'])
            self.assertFalse({'reportedTarget','target','oldTarget','rating'}&set(d['evidence']['decision']))
    def test_noncash_write_down_not_charged_twice(self):
        d=self.docs['inventory'];spec=d['spec'];_,x,_=read_case(self.s,'inventory',spec)
        k=point(spec,(0,)*6)
        def run(tax,charge):return evaluate('inventory',{**x,'charge':F(charge)},{**k,'tax':F(tax)})
        a,b=run(0,0),run(0,'4.5')
        self.assertEqual(b['net']-a['net'],F('-4.5'));self.assertEqual(a['fcf'],b['fcf'])
        self.assertEqual(run('.2','4.5')['fcf']-a['fcf'],F('.9'))
    def test_extra_demand_without_funding_does_not_erase_base(self):
        d=self.docs['dbs-nov'];spec=d['spec'];_,x,_=read_case(self.s,'dbs-nov',spec)
        a=evaluate('dbs-nov',x,{**point(spec,(0,)*6),'funding':F(0)})
        self.assertEqual(a['sales'],x['revenue27']);self.assertEqual(a['net'],x['profit27'])
    def test_displayed_sources_and_proofs(self):
        html=(self.s.root/'source_lean.html').read_text()
        payload=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',html,re.S).group(1))
        for slug,d in self.docs.items():
            data=(payload if slug=='dbs-nov' else payload['cases'][slug])['data']
            self.assertEqual(data['source_id'],d['source_id'])
            mod=next(x for x in data['modules'] if x['id']==d['module'])
            self.assertEqual(mod['source'],(PROJECT/d['file']).read_text())
            proof=[x for x in data['entries'] if x['module']==d['module'] and x['declaration_kind']=='theorem']
            self.assertEqual(len(proof),self.proof['report_theorems'][slug])
            for e in proof:
                self.assertIn(e['id'],self.proof['proof_axioms'])
                self.assertTrue(set(e['source_keys'])<=set(data['evidence']))
                self.assertTrue(e['assumption_ids'])
    def test_full_report_gaps_remain(self):
        self.assertEqual(self.proof['independent_semantic_review'],'pending')
        for slug,d in self.docs.items():
            self.assertTrue(d['spec']['missing'])
            self.assertFalse(d['observed_rating_reproduced'])
            self.assertFalse(d['baseline_from_source_only'])
            if d['spec']['method']=='DCF':
                self.assertIn(d['module']+'.noPublishedPolicy',self.proof['proof_axioms'])
                self.assertNotIn('largeThreshold',d['source_nodes'])

if __name__=='__main__':unittest.main()
