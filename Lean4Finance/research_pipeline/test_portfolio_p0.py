"""Regression checks for evidence and cross-report non-transfer."""
from fractions import Fraction as F
import re,json,unittest
from .portfolio_p0 import Store,current,compute,terminal_cases,book_cases,LOGS
from .portfolio_evidence import solve_graph
from .thesis_search import specs

class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        d,cls.cert=current(cls.s);cls.roles=d['reports']

    def test_scope_and_compilation(self):
        self.assertEqual(len({x['source_sha256'] for x in self.roles.values()}),5)
        self.assertEqual(sum(x['checked'] for x in self.roles.values()),6656)
        self.assertEqual(len(self.cert['proofs']),27)
        self.assertEqual(self.cert['rejected'],6)
        self.assertEqual(sum(len(x['operating']) for x in self.roles.values()),69)
        self.assertEqual(sum(len(x['variants']['rows']) for x in self.roles.values()),28)

    def test_circular_or_out_of_scope_paths(self):
        for forbidden in ('rating','target','oldTarget','largeThreshold'):
            with self.assertRaises(ValueError):solve_graph({'x':[[forbidden]]},{},set())
        with self.assertRaises(ValueError):solve_graph({'x':[['y']],'y':[['x']]},{},set())
        for d in self.roles.values():
            nodes,total=solve_graph(d['rules'],d['hidden'],set(d['supplied']))
            self.assertEqual(total,d['checked'])
            self.assertEqual(nodes,d['nodes'])
            self.assertTrue(all(nodes['ratingCheck']['minimal']))
            self.assertFalse(d['ratingVerified'] or d['originalTargetProved'])

    def test_disclosure_boundaries(self):
        for slug,r in self.roles.items():
            if slug=='dbs-may':continue
            self.assertIsNone(r['variants']['rating'])
            self.assertTrue({'mandate','spot'}<=set(r['nodes']['ratingCheck']['common']))
            self.assertNotIn('large',r['supplied'])
        self.assertEqual(self.roles['inventory']['metrics']['profitDelta']['precision'],'approximate')
        self.assertIn('shield',self.roles['inventory']['nodes']['valuation']['common'])
        self.assertIn('roll',self.roles['roll-forward']['nodes']['valuation']['common'])

    def test_may_fiscal_guard_thresholds(self):
        may=self.roles['dbs-may']
        self.assertIn('FY Apr',may['metrics']['netPlan']['period'])
        self.assertEqual(len(may['salesConflicts']),8)
        self.assertEqual(F(may['variants']['proxy']),F('243.9'))
        for row in may['variants']['rows']:
            self.assertEqual(F(row['target']),20*F(row['book']))
            for idx,threshold in enumerate([10,15]):
                self.assertEqual((F(row['book'])+F(row['cuts'][idx]))*20+
                    (F('.7') if row['paid'] else 0),F('219.51')*(1+F(threshold,100)))
        for trial in may['operating']:self.assertEqual(trial['point']['multiple'],'20')

    def test_targets_are_comparisons_only(self):
        for slug,r in self.roles.items():
            x={k:F(v['value']) for k,v in r['metrics'].items() if v['value'] is not None}
            x['target']+=1
            emit=lambda *args:None
            if slug=='dbs-may':self.assertEqual(book_cases(x,emit),r['variants'])
            else:
                new=terminal_cases(slug,x,specs()[slug],emit)
                for row,y in zip(new['rows'],r['variants']['rows'],strict=True):
                    self.assertNotEqual(row['comparisonOnly'],y['comparisonOnly'])
                    self.assertEqual({k for k in row if row[k]!=y[k]},{'comparisonOnly'})

    def test_terminal_and_interventions(self):
        self.assertEqual(self.roles['blackwell']['variants']['counts'],{'down':6})
        self.assertEqual(self.roles['inventory']['variants']['counts'],{'up':6})
        self.assertEqual(self.roles['roll-forward']['variants']['counts'],{'up':3,'flat':1,'down':4})
        for row in self.roles['roll-forward']['variants']['rows']:
            self.assertEqual(F(row['cut']),F('1.1'))
            self.assertEqual(F(row['comparisonOnly']),F('1.21'))
        for r in self.roles.values():
            base=r['operating'][0]['point']
            for x in r['operating'][1:]:
                self.assertEqual(sum(base[k]!=v for k,v in x['point'].items()),1)

    def test_cross_engine_and_reader(self):
        _,expect,_=compute(self.s)
        log=(self.s.root/'verification'/LOGS[-1]).read_text()
        found={k:F(int(n),int(d)) for k,n,d in re.findall(r'^RAT\|([^|]+)\|(-?\d+)\|(\d+)$',log,re.M)}
        self.assertEqual(len(found),386)
        self.assertEqual(found,{r['id']:F(r['expected']['numerator'],r['expected']['denominator']) for r in expect})
        html=(self.s.root/'source_lean.html').read_text()
        b=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',html,re.S)[1])
        for slug,r in self.roles.items():
            d=b['cases'][slug]['data'];self.assertEqual(d['source_id'],r['source_id'])
            names={e['name']:e for e in d['entries']}
            for k,m in r['metrics'].items():
                if k.startswith('cell'):self.assertEqual(d['audit_ref']['ref-metric-'+k]['source_keys'],[k])
                else:self.assertIn(k,names['src_'+k]['source_keys'])
                self.assertEqual(m['quote'],d['evidence'][k]['quote'])
        html=(self.s.root/'portfolio_p0.html').read_text()
        obj=json.loads(re.search(r'<script type="application/json" id="bundle">(.*?)</script>',html,re.S)[1])
        self.assertEqual(obj['reports'],self.roles)
        self.assertEqual(obj['verified']['proofs'],self.cert['proofs'])

if __name__=='__main__':unittest.main()
