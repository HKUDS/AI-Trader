"""Cross-report regression and negative controls for chronology, basis and infeasibility."""
import unittest,re,json
from fractions import Fraction as F
from copy import deepcopy
from .joint_validation import current,compute,Store,LOGS
from .joint_readings import official

class JointValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        cls.d,cls.cert=current(cls.s);cls.ps=cls.d['phillip'];cls.r=cls.d['official']['revenue']
    def test_scope_pairs(self):
        docs=self.ps+self.d['dbs']
        self.assertEqual(len({p['sha'] for p in docs}),19)
        main={n['id'] for n in docs if n['main']}
        self.assertEqual(len(main),6)
        pairs=self.d['pairs']
        self.assertEqual(len({tuple(sorted([p['a'],p['b']])) for p in pairs}),15)
        self.assertTrue(all({p['a'],p['b']}<main and not p['commonQuote'] for p in pairs))
        self.assertEqual(sum(p['status']=='broker' for p in pairs),8)
    def test_body_sidebar_and_scale(self):
        self.assertEqual([(p['day'],p['header']) for p in self.ps if F(p['header'])!=p['target']],
                         [('2023-11-27','6685'),('2024-05-30','140')])
        self.assertEqual(F(self.ps[5]['adjusted']),self.ps[6]['prev'])
        self.assertNotEqual(self.ps[5]['target'],self.ps[6]['prev'])
        self.assertEqual(self.ps[3]['target'],self.ps[4]['prev'])
    def test_real_predecessors_and_ratings(self):
        for a,b in zip(self.ps,self.ps[1:]):
            self.assertLess(a['day'],b['day'])
            self.assertEqual(F(a['adjusted']),F(b['prev'],b['basis']))
            self.assertEqual(b['status'],'Maintained' if a['rating']==b['rating'] else 'Upgraded' if b['rating']=='BUY' else 'Downgraded')
        self.assertEqual([r['target'] for r in self.ps[10:14]],[145,185,200,220])
        self.assertNotEqual(self.ps[10]['target'],self.ps[13]['prev'])
        self.assertEqual([b['day'] for a,b in zip(self.ps,self.ps[1:]) if b['status']=='Downgraded' and F(a['adjusted'])<F(b['adjusted'])],['2023-05-29','2024-11-22'])
        self.assertTrue(all(r['waccMatch'] is not False for r in self.ps[1:]))
    def test_no_lookahead(self):
        self.assertGreater(self.d['dbs'][1]['quoteDay'],self.d['dbs'][1]['day'])
        for x in self.r:self.assertLessEqual(x['asOf'],x['day'])
        wrong=deepcopy(self.ps);wrong[10]['day']='2025-01-01'
        with self.assertRaises(ValueError):official(wrong)
        self.assertEqual(self.r[5]['usdMillion'],177837)
        self.assertNotEqual(self.r[5]['usdMillion'],81615+96221)
    def test_fy26_and_bad_quarter(self):
        v=F(self.d['metrics']['old'])
        for i,x in enumerate(self.r[:4]):
            denom=v if i<3 else v*F('1.04')
            self.assertLessEqual(abs(100*x['usdMillion']/denom-x['rate']),F('.5'))
        self.assertGreater(F(self.r[0]['low']),F(4674350,435)*10)
        self.assertLess(F(self.r[2]['high']),F(self.r[3]['low']))
    def test_no_solution_and_two_separate_repairs(self):
        a,b,c=self.r[4:]
        self.assertLess(F(b['high']),F(c['low']))
        self.assertEqual(F(b['low'])*F('1.105')-F(c['high']),F(self.d['metrics']['gap']))
        self.assertTrue(37<F(self.d['metrics']['gap'])<38)
        for x,y in [(a,345000),(b,382950),(c,F(29368100,70))]:
            self.assertLessEqual(abs(F(x['usdMillion']*100)/y-x['rate']),F('.5'))
        self.assertNotEqual(382950*F('1.11'),F(29368100,70))
        r=F(29368100)/(382447*F('1.10501'))
        self.assertTrue(F('.5')<70-r<F('.51'))
    def test_cross_broker(self):
        for db,ip in zip(self.d['dbs'],[14,16]):
            self.assertGreater(self.ps[ip]['target'],db['target'])
            self.assertLess(F(db['maxRevenue']),F(db['sales'])-F('.5'))
        self.assertEqual(self.d['metrics']['q4'],'130472')
        self.assertEqual(self.d['metrics']['mayGap'],'14')
        self.assertEqual(self.d['metrics']['novGap'],'25/2')
        self.assertTrue(130000*F('.97')<130472<130000*F('1.03'))
    def test_lean_and_dashboard(self):
        doc,expected,_=compute(self.s)
        self.assertEqual(len(self.cert['proofs']),41)
        self.assertEqual(len(expected),97)
        log=(self.s.root/'verification'/LOGS[-1]).read_text()
        actual={}
        for line in log.splitlines():
            if line.startswith('RAT|'):
                _,key,n,d=line.split('|');actual[key]=F(int(n),int(d))
            elif line.startswith('BOOL|'):
                _,key,b=line.split('|');actual[key]=b=='true'
        self.assertEqual(actual,{r['id']:r['expected'] if r['type']=='bool' else F(r['expected']['numerator'],r['expected']['denominator']) for r in expected})
        p=(self.s.root/'joint.html').read_text()
        ui=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',p,re.S)[1])
        self.assertTrue(all(ui[k]==v for k,v in doc.items()))
        self.assertEqual(ui['proofs'],self.cert['proofs'])
        self.assertIn('href="joint.html"',(self.s.root/'portfolio_p0.html').read_text())

if __name__=='__main__':unittest.main()
