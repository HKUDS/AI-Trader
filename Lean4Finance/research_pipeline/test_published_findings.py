"""Read-only audit of published figures. No generated scenarios or mutation cases."""
import json,re,unittest
from collections import Counter
from fractions import Fraction as F
from .published_findings import Store,current

class PublicationAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s=Store();cls.addClassCleanup(s.close);cls.s=s
        cls.record=current(s)['record']

    def test_only_observed_items(self):
        g=self.record
        self.assertEqual(g['tasks']['total'],g['eligible'])
        self.assertEqual((g['sources'],g['families'],g['audited']),(4,1,19))
        self.assertIsNone(g['reportAccuracy'])
        self.assertEqual(g['tasks'],dict(total=6,correct=6,missing=0))

    def test_source_amounts(self):
        prior,q1,q2,q3=self.record['inputs']['observations']
        may=q1['revenue']-prior['revenue']
        self.assertEqual(may,13488)
        self.assertLess(prior['guide']*F(102,100)-prior['revenue'],12500)
        self.assertEqual(q3['revenue']-q2['revenue'],19623)
        self.assertEqual(q3['guide']*F(103,100)-q3['revenue'],18056)
        self.assertGreater(q3['revenue']**2,q3['guide']*F(103,100)*q2['revenue'])
        self.assertIn('USD13bn',self.record['mayText'])
        self.assertIn('record q/q change in quarterly revenue',self.record['novText'])

    def test_original_only_page(self):
        flags=self.record['flags']
        self.assertEqual(Counter(x['issue'] for x in flags),{'dbs-nov':16,'dbs-may':8})
        page=(self.s.root/'finlean.html').read_text()
        data=json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>',page,re.S)[1])
        self.assertEqual(data['real'],self.record)
        self.assertEqual(set(data),{'docs','proofs','real'})
        self.assertTrue(all('axes' not in d and 'program' not in d for d in data['docs']))
        self.assertFalse(any(x in page for x in ['hidden_R1','transport_v2','95.93%','259 / 270']))
        self.assertEqual(len(data['proofs']),46)
if __name__=='__main__':unittest.main()
