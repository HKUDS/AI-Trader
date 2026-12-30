"""Regression and adversarial tests for the DBS one-world audit."""
from copy import deepcopy
from fractions import Fraction as F
import json,re,unittest
from .november_global import generate,search,PDF
from .store import Store,PROJECT
from .verify_november_global import current,independent,evaluation,names

class NovemberTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=Store();cls.addClassCleanup(cls.s.close)
        cls.d=generate(cls.s);cls.c=current(cls.s,cls.d)
        cls.w=cls.d['worlds']

    def test_document_coverage_and_input_separation(self):
        self.assertEqual(self.d['pdf'],PDF)
        self.assertEqual({b['page'] for b in self.d['blocks']},set(range(1,8)))
        anchors=set(i for c in self.d['claims'] for i in c['blocks'])
        for row in self.d['rows']:anchors.update(range(row['head'],row['head']+6))
        self.assertEqual(anchors,set(range(558)))
        self.assertEqual(sum(len(r['raw']) for r in self.d['rows']),165)
        self.assertEqual(sum(x is None for r in self.d['rows'] for x in r['values']),1)
        claims={c['id']:c for c in self.d['claims']}
        self.assertEqual({k for k,v in claims.items() if v['role']=='goal'},{'publishedTP','publishedBuy'})
        def visit(k,seen):
            self.assertNotIn(k,seen)
            for p in claims[k]['parents']:visit(p,seen|{k})
        for k in claims:visit(k,set())

    def test_full_unsat_is_not_a_proof_of_buy(self):
        self.assertEqual(len(names()),54)
        self.assertEqual(len(evaluation(self.d)[1]),338)
        self.assertFalse(self.c['counterexample_all_original'])
        for suffix in ['.no_original','.no_original_counterexample','.original_not_certified',
                       '.maximal_reconciliation','.sharp_repair','.accepting_target','.aligned_no_joint_target']:
            self.assertTrue(any(n.endswith(suffix) for n in self.c['proofs']))

    def test_mask_is_exact_and_cannot_be_relaxed_silently(self):
        self.assertEqual(sum(r['keep'] for r in self.d['rules']),18)
        for rule in self.d['rules']:
            changed={**self.d,'rules':[{**rule,'keep':not rule['keep']}]}
            with self.assertRaisesRegex(ValueError,rule['key']):independent(changed)

    def test_target_never_used_for_search(self):
        other=deepcopy(self.d);other['blocks'][28]['text']='201.00'
        new=search(other)
        self.assertNotEqual(new['published'],self.w['published'])
        for k in new:
            if k!='published':self.assertEqual(new[k],self.w[k])

    def test_shared_dividend_and_shares_and_binding_month(self):
        a,b=self.w['smooth'],self.w['edge']
        for k in ['jan27','dividend','shares']:self.assertEqual(a[k],b[k])
        self.assertEqual(F(a['income'])-F(b['income']),F(b['jan28'])-F(a['jan28']))
        self.assertEqual(F(b['pct']),10)
        self.assertTrue(a['small'] and a['large'])
        self.assertFalse(b['small'] or b['large'])
        for w in self.w.values():
            self.assertEqual(F(w['target']),13*F(w['eps']))
            self.assertEqual(F(w['income']),397591+F(w['jan27'])-F(w['jan28']))

    def test_forward_basis_is_optional(self):
        self.assertNotEqual(self.w['smooth']['eps'],self.w['forward']['eps'])
        self.assertEqual(F(self.w['forward']['eps'])*F('8.19'),F('125.53'))
        self.assertLess(13*F('125.535')/F('8.185'),F('199.5'))
        self.assertEqual(F(self.w['published']['target']),200)
        self.assertTrue(self.w['forward']['small'] and self.w['published']['small'])

    def test_eps_ratio_strict_and_tight(self):
        for key,ratio,threshold in [('zeroLarge','0.693','large'),('zeroSmall','0.7245','small')]:
            v=self.w[key]
            self.assertFalse(v[threshold])
            self.assertEqual(F(v['eps']),F(ratio)*F(self.w['forward']['eps']))
            self.assertEqual(F(v['dividend']),0)

    def test_tampering_fails(self):
        for k in ['jan27','jan28','shares','income','dividend','eps','target','pct','small','large']:
            d=deepcopy(self.d)
            d['worlds']['edge'][k]=True if k in ['small','large'] else '9'
            with self.assertRaises(ValueError):independent(d)

    def test_all_declarations_and_highlights(self):
        reader=(self.s.root/'source_lean.html').read_text()
        data=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',reader,re.S)[1])['data']
        doc=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',(self.s.root/'november_global.html').read_text(),re.S)[1])
        self.assertEqual(doc['proofs'],self.c['proofs'])
        self.assertEqual(doc['worlds'],self.w)
        self.assertEqual(data['pdf_sha256'],self.d['pdf'])
        for e in doc['decls']:
            self.assertEqual(data['novSymbols'][e['novKey']],e['id'])
            src=(PROJECT/e['file']).read_text().splitlines()
            self.assertEqual(e['code'],'\n'.join(src[e['start_line']-1:e['end_line']]))
            self.assertTrue(set(e['source_keys'])<=data['evidence'].keys())
        for c in doc['claims']:
            self.assertIn('ngref_'+c['id'],data['audit_ref'])
        for row in doc['rows']:
            for col in range(5):
                idx=row['head']+1+col
                item=data['audit_ref']['ngcell_'+str(idx)]
                cell=data['evidence'][item['source_keys'][0]]
                self.assertEqual(cell['quote'],row['raw'][col])
                self.assertEqual(cell['locations'][0]['page'],2)

if __name__=='__main__':unittest.main()
