from pathlib import Path
import json,hashlib,re
from decimal import Decimal as D
def verify():
    spec=json.load(open("results/locked.json"))
    check=json.load(open('verified.json'))
    assert check['source']==hashlib.sha256(Path('results/locked.json').read_bytes()).hexdigest()
    for p,v in json.load(open('results/locked.json'))['sources'].items():
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==v
    lines=Path('Findings.lean').read_text().splitlines()
    assert len(spec['items'])==len(check['theorems'])==21
    for x in spec['items']:
        assert 'theorem '+x['name']+' : '+x['prop']+' := by decide +kernel' in lines
    a=json.load(open('results/core.json'));m=a['moutai']
    assert D(m['tons'])-D(str(m['books'][0][1]))*10000==D('4472.25')
    assert D(m['mixed'])-D(m['nonrecurring'])==D('24558278.08')
    assert sum(1 for x in a['meta']['checks'] if not x['compatible'])==1
    assert hashlib.sha256(Path('Findings.lean').read_bytes()).hexdigest()==check['lean']
    assert hashlib.sha256(Path('Findings.log').read_bytes()).hexdigest()==check['log']
    assert Path('Findings.log').read_text().endswith('exit 0\n')
    assert '同列两行' in Path('review.md').read_text()
    print('Evidence bundle rechecked')
if __name__=='__main__':verify()
