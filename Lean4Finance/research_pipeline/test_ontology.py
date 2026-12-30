"""Regression over the source archive only. Never alter, generate or perturb a report."""
import json,subprocess,sys,unittest
from fractions import Fraction
from .ontology import arguments,read_archive,lookup,operator,compatibility,arithmetic,digest
from .ontology_verify import current,Store,PROJECT

class PublishedReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s=Store()
        try:cls.d,cls.cert=current(s)
        finally:s.close()
        cls.obs=cls.d['observations']

    def test_signed_catalogue(self):
        self.assertEqual(read_archive(),self.d)
        self.assertEqual(len(self.cert['proofs']),6)
        for op in self.d['operators'].values():
            self.assertEqual(digest(PROJECT/op['path']),op['leanHash'])
            for k in op['aliases']:self.assertEqual(operator(self.d,k)['id'],op['id'])

    def test_pe(self):
        self.assertEqual(len(lookup(self.d,'P/E')['candidates']),4)
        for oid,role in [('dbs-nov/peg','peg'),('dbs-nov/forwardPE','trading'),
                         ('roll-forward/peers','peer'),('psr-66e204c2ef4c/implied','implied')]:
            self.assertEqual([c['id'] for c in lookup(self.d,'P/E',role=role)['candidates']],[self.obs[oid]['concept']])

    def test_table_labels(self):
        for x in self.obs.values():
            if x['channel']!='table':continue
            self.assertIn(x['concept'],[c['id'] for c in lookup(self.d,x['referenceContext'][2])['candidates']])
            self.assertIn(x['period'][-4:],x['referenceContext'][1])
            self.assertEqual(x['quote'],x['context'])

    def test_date_boundary(self):
        for slug in ('dbs-nov','dbs-may'):
            for row in self.d['calls']:
                if row['op']!='rating.barrier' or row['inputs'][0]!=slug+'/spot':continue
                xs=[self.obs[i] for i in row['inputs']]
                day=self.d['reports'][slug]['date']
                if xs[0]['asOf']>day:
                    with self.assertRaisesRegex(ValueError,'future observation'):arguments(self.d,row['op'],xs,day)
                else:arguments(self.d,row['op'],xs,day)

    def test_report_comparisons(self):
        for pair in self.d['compatibility']:
            x,y=(self.obs[pair[k]] for k in ('a','b'))
            self.assertFalse(compatibility(x,y)['interchangeable'])
        self.assertEqual(self.obs['dbs-may/revenue.2027']['period'],'FY Apr 2027')
        self.assertEqual(self.obs['dbs-nov/revenue.2027']['period'],'FY Jan 2027')
        self.assertEqual(self.d['reports']['PSR25']['family'],self.d['reports']['psr-a403d3c6e067']['family'])

    def test_real_calls(self):
        for row in self.d['calls']:
            op=operator(self.d,row['op'])
            typ,v=arguments(self.d,op['id'],[self.obs[x] for x in row['inputs']])
            self.assertEqual(Fraction(row['value']),arithmetic(op,v))
            self.assertEqual(row['output'],typ)
        self.assertEqual(operator(self.d,'spotShares')['output'],'market.share_proxy')
        self.assertEqual(operator(self.d,'bookBase')['output'],'market.implied_bvps')

    def test_published_cli(self):
        def cli(*args):
            return json.loads(subprocess.check_output([sys.executable,'-m','research_pipeline.ontology',*args]))
        self.assertEqual(cli('lookup','P/E','--role','peg')['status'],'resolved')
        self.assertEqual(cli('op','growthPercent')['id'],'accounting.growth')
        a,b='dbs-may/revenue.2027','dbs-nov/revenue.2027'
        self.assertIn(b,cli('sources','finance.revenue'))
        self.assertIn('period',cli('compare',a,b)['different'])
        x=cli('apply','accounting.growth','dbs-may/revenue.2026',a)
        self.assertEqual(x['value'],next(t['derived'] for t in self.d['relations'] if t['inputs']==x['inputs']))

if __name__=='__main__':unittest.main()
