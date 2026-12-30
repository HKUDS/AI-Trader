"""Standard-library offline replay of the published coefficients, declarations, ledger and Lean log."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,re,sys,csv
base=Path(__file__).resolve().parent
def read(p):return json.loads((base/p).read_text())
def sha(p):return hashlib.sha256((base/p).read_bytes()).hexdigest()
def run():
 data=read('output/scores.json');cert=read('output/submission.json')
 assert data['run']==sha('output/submission.json') and cert['spec']==sha('output/freeze.json') and cert['lean']==sha('Verified.lean') and cert['log']==sha('Verified.log')
 for p,h in read('output/freeze.json').items():assert sha(p)==h
 source=(base/'Verified.lean').read_text();log=(base/'Verified.log').read_text()
 assert log.startswith('sha256 '+sha('Verified.lean')) and log.endswith('exit 0\n')
 assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',source)
 assert re.findall(r"'Fidelity\.([\w.]+)' (?:does not depend on any axioms|depends on axioms)",log)==cert['verified']
 assert all(set(y.split(', '))<={'Classical.choice','Quot.sound','propext'} for y in re.findall(r'depends on axioms: \[([^\]]+)\]',log))
 reports=data['cases'];assert len(reports)==4
 for c in reports:
    k=c['key'];d=read('output/'+k+'.json')
    assert d['original']['source']==read('protocol.json')['reports'][k]['sha']
    assert len(c['topics'])==12 and len(c['rows'])==20 and len(d['inventory'])==12
    body=source.split('namespace '+k+'\n')[1].split('end '+k)[0]
    for name,r in d['math']['inputs'].items():
        term=F(r['value'])
        assert f'def v_{name} : Rat := ({term.numerator} / {term.denominator} : Rat)' in body
        i,j=r['span'];assert dict(r['context'])[r['block']][i:j]==r['token']
    for name,g in d['math']['goals'].items():
        assert all(c['goals'][name][field]==v for field,v in g.items())
        ref=g['direction']=='refute'
        entry=('reject_' if ref else 'verify_')+name
        statement='¬ ('+g['statement']+')' if ref else g['statement']
        assert k+'.'+entry in cert['verified'] and 'theorem '+entry+' : '+statement+' := by decide +kernel' in body
    assert len(d['math']['submitted'])==len(d['math']['goals'])+sum(x.startswith('test ') for x in d['math']['blocked'])
 rows=[r for c in reports for r in c['rows']];topics=[t for c in reports for t in c['topics']];goals=[g for c in reports for g in c['goals'].values()]
 actual=[sum(r['a'][0]==r['b'][0]=='F' for r in rows),sum(r['loc'][0]=='F' for r in rows),sum(r['a'][0]==r['b'][0]==r['loc'][0]=='F' for r in rows),sum(t['old'] for t in topics),sum(t['current'] for t in topics),sum(t['confirmed'] for t in topics),sum(t['strict'] for t in topics),sum(g['aligned'] for g in goals),sum(g['strict'] for g in goals)]
 a=data['now'];assert actual==[a['both'],a['loc'],a['joint'],data['old']['topics'],a['topics'],a['confirmed'],a['strict'],a['aligned'],a['grounded']]
 scores=read('output/comparison.json')
 assert scores['now']==a and read('output/prior-review.json')['now']==scores['old']
 for name,h in scores['source'].items():assert sha('output/'+name)==h
 for run in [read('output/prior-review.json'),data]:
    cs=run['cases'];rs=[r for c in cs for r in c['rows']];ts=[r for c in cs for r in c['topics']]
    assert len(rs)==80 and len(ts)==48
    assert sum(t['a'][1]==t['b'][1]=='F' for t in ts)==run['now']['topics']
    assert sum(x['a'][0]==x['b'][0]==x['loc'][0]=='F' for x in rs)==run['now']['joint']
    assert sum(t['confirmed'] for t in ts)==run['now']['confirmed']
    assert sum(t['strict'] for t in ts)==run['now']['strict']
 assert scores['old']['topics']+scores['gain']-scores['loss']==a['topics']
 assert {m for r in [*read('output/sessions.json').values(),*read('output/prior-review.json')['runs']] for m in r['model']}=={scores['backend']}
 assert len(goals)==len(cert['verified'])==a['kernel']
 for name,n in [('topics',48),('claims',80),('formal',a['kernel']),('matched',48)]:
    with (base/'output'/(name+'.csv')).open(encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==n+1
 print('Offline receipts, numeric bindings and comparisons OK',actual)
if __name__=='__main__':run()
