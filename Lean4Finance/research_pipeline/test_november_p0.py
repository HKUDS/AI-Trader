from dataclasses import replace
from fractions import Fraction as F
from copy import deepcopy
import unittest,re,json
from .november_p0 import current,check_sets,compute,FILES,LOGS
from .november_evidence import derive,solve,RULES,H,EVIDENCE
from .november_policy import Observation,rounded
from .store import Store,PROJECT

class NovemberFourStages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        cls.doc,cls.cert=current(cls.s)
        cls.e=cls.doc['evidence']
        cls.rows=cls.doc['repairs']

    def test_type_misuse_rejected_by_compiler(self):
        self.assertEqual(self.cert['type_rejections'],10)
        log=(self.s.root/'verification/november_p0_invalid.log').read_text()
        self.assertEqual([int(s) for s in re.findall(r'\.lean:(\d+):\d+: error: (?:Type|Application type) mismatch',log)],list(range(3,13)))
        self.assertNotIn('unknown identifier',log.lower())

    def test_semantic_dimensions(self):
        data=self.doc['typed'];ms=data['metrics']
        self.assertEqual(len(ms),178)
        self.assertFalse(data['backtest']);self.assertGreater(data['priceDate'],data['header'])
        a=Observation(**ms['t127'])
        self.assertEqual(a.delta(a),0)
        for key in ('unit','role','period','metric','basis','vintage','issuer','currency','precision'):
            with self.assertRaises(ValueError):a.delta(replace(a,**{key:'x'}))
        for k in ['ramp','guide']:
            x=Observation(**ms[k])
            with self.assertRaises(ValueError):x.delta(x)
        self.assertEqual(ms['industry']['issuer'],'cloud industry')
        self.assertNotEqual(ms['fw']['period'],ms['pe']['period'])

    def test_no_blanket_correction(self):
        self.assertEqual([len(x['matched']) for x in self.doc['typed']['readings']],[0,1,2,1,1,1,5])
        self.assertNotEqual(rounded('66.44772','single'),rounded('66.44772','double'))
        self.assertNotEqual(rounded('69.25804','single'),rounded('69.25804','truncate'))

    def test_no_target_in_evidence(self):
        self.assertEqual(len(self.e['facts']),22)
        for f in self.e['facts'].values():
            self.assertTrue(f['blocks'])
            self.assertNotRegex(f['quote'],r'USD200|Maintain BUY')
        for x in ['publishedBuy','publishedTP','target','netForecast']:
            with self.assertRaises(ValueError):solve(x)
        with self.assertRaisesRegex(ValueError,'Circular'):solve('buy',{'buy':[['cy']],'cy':[['buy']]})
        self.assertFalse(set(RULES)&derive(set()))
        self.assertNotIn('sustainPE',derive(set(H)-{'pricingRule'}))

    def test_complete_reachability_and_deleted_conditions(self):
        graph=deepcopy(self.e)
        self.assertEqual(check_sets(graph),262144)
        for k,v in graph['nodes'].items():
            for path in v['minimal']:
                self.assertIn(k,derive(path))
                for x in path:self.assertNotIn(k,derive(set(path)-{x}))
        graph['nodes']['buy']['minimal'].pop()
        with self.assertRaisesRegex(ValueError,'unsupported'):check_sets(graph)

    def test_redundancy_is_path_specific(self):
        n=self.e['nodes']
        self.assertEqual([len(p) for p in n['buy']['minimal']],[1,9,13])
        self.assertEqual(set(n['operatingBuy']['necessary']),set('scope other memory pack price deduct timing shares'.split()))
        self.assertIn('fund',n['operatingBuy']['alternatives'])
        self.assertIn('buy',derive({'ratio'}));self.assertNotIn('sales',derive({'ratio'}))
        self.assertNotIn('operatingBuy',derive(set(H)-{'pack'}))
        self.assertNotIn('buy',derive(set(H)-{'ratio','paid','fund'}))
        self.assertIn('buy',derive(set(H)-{'cfo','cost','pricingRule'}))

    def test_pairwise_interventions(self):
        base,*cases=self.doc['interventions']
        self.assertEqual(len(cases),11)
        self.assertTrue(base['meets'])
        for trial in cases:
            changed=[k for k,v in trial['inputs'].items() if v!=base['inputs'][k]]
            self.assertEqual(changed,['fund' if trial['cut']=='zero' else trial['cut']])
            self.assertFalse(trial['meets'])
            x={k:F(v) for k,v in trial['values'].items()}
            self.assertEqual(x['target'],13*x['eps'])
            self.assertEqual(x['gross']-x['net'],132774)
            self.assertEqual(x['net']-x['fcf'],55246)
            self.assertEqual(trial['small'],x['returnPct']>15)
        self.assertTrue(next(x for x in cases if x['cut']=='fund')['small'])
        self.assertFalse(cases[-1]['large'])

    def test_continuous_funding_threshold(self):
        for bound,threshold in zip(self.doc['cuts'],[10,15]):
            f=F(bound)
            self.assertTrue(0<f<F('0.4'))
            net=397591-(309780-387225*f)*F(3,4)
            price=13*(net+F(233714-397591,12))/F(self.doc['shares'])
            self.assertEqual((price/F('125.53')-1)*100,threshold)

    def test_every_repair_and_continuous_boundary(self):
        self.assertEqual(len(set(x['id'] for x in self.rows)),54)
        q=F('125.53')
        for row in self.rows:
            a,b,s,d=map(lambda k:F(row[k]),['profit27','profit28','shares','div'])
            for idx,h in enumerate([10,15]):
                j=F(row['bounds'][idx]);f=F(row['funding'][idx])
                self.assertTrue(0<b/12<j<b)
                self.assertEqual(13*(a/12+b-j)/s+d,q*(1+F(h,100)))
                shock=(387225*f-309780)*F(3,4)
                self.assertEqual(13*(a+11*(b+shock))/(12*s)+d,q*(1+F(h,100)))
                self.assertGreater(F(row['pct']),h)
        self.assertEqual([sum(F(x['funding'][i])<F('.35') for x in self.rows) for i in range(2)],[54,19])

    def test_no_lax_certificates_or_missing_proofs(self):
        self.assertEqual(len(self.cert['proofs']),51)
        self.assertEqual(self.cert['outputs'],464)
        trace=(self.s.root/'verification/november_p0_execution.log').read_text()
        vals={k:F(int(n),int(d)) for k,n,d in re.findall(r'^RAT\|([^|]+)\|(-?\d+)\|(\d+)$',trace,re.M)}
        _,expected,_=compute(self.s)
        self.assertEqual(vals,{x['id']:F(x['expected']['numerator'],x['expected']['denominator']) for x in expected})
        self.assertNotIn('sorryAx',str(self.cert['proofs']))

    def test_published_artifact(self):
        text=(self.s.root/'november_p0.html').read_text()
        doc=json.loads(re.search(r'<script type="application/json" id="bundle">(.*?)</script>',text,re.S)[1])
        for k in self.doc:self.assertEqual(self.doc[k],doc[k])
        self.assertEqual(doc['verified']['proofs'],self.cert['proofs'])
        for f in doc['modules']:
            self.assertEqual((PROJECT/f['path']).read_text(),f['source'])
        self.assertIn('november_p0.html',(self.s.root/'november_global.html').read_text())

if __name__=='__main__':unittest.main()
