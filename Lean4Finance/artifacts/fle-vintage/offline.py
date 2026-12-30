import json,csv,hashlib,re
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
 v=read('verified.json');assert v['source']==sha('results/freeze.json')
 for p,h in read('results/freeze.json')['hashes'].items():assert sha(p)==h
 assert sha('Vintage.lean')==v['lean'] and sha('Vintage.log')==v['log']
 assert len(v['theorems'])==82 and v['theorems']==re.findall(r"'Vintage\.(\w+)' does not depend on any axioms",Path('Vintage.log').read_text())
 assert Path('Vintage.log').read_text().endswith('exit 0\n')
 for x in read('results/freeze.json')['items']:assert 'theorem '+x['name']+' : '+x['claim']+' := by decide +kernel' in Path('Vintage.lean').read_text()
 for name,n in [('history',870),('documents',66),('exports',2910)]:
    with open(name+'.csv',encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==n+1
 docs=read('results/reports.json');official=read('results/external.json')
 assert all(d['same'] for d in official)
 assert Counter(t['period'][4:] if t['period']!='notice' else 'notice' for t in docs)==Counter(FY=27,H1=27,Q1=6,Q3=5,notice=1)
 a=read('results/history.json')
 assert len(a)==870 and sum(bool(D(t['delta'] or 0)) for t in a)==60
 assert len(set((t['co'],t['key'],t['period']) for t in a if D(t['delta'] or 0)))==39
 b=read('results/official.json')
 assert sorted((t['file'],t['key'],D(t['amt'])) for t in a)==sorted((t['n'],k,D(x)) for t in b for k,vs in t['rows'].items() for x in vs['values'])
 f=read('results/fen.json');assert D(f['assets'])==D(f['liabilities'])+D(f['minority'])+D(f['equity'])
 assert sum(z['kind']=='数值检索命中' for z in read('results/export.json'))==538
 print('Offline PASS: 66 documents, 870 amounts, 2910 cells, 82 checked claims')
if __name__=='__main__':check()

