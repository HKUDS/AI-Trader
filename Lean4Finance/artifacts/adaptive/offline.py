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
    assert len(c['topics'])==12 and len(c['rows'])==c['now']['rows'] and len(d['inventory'])==12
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

 assert len(goals)==len(cert['verified'])==a['kernel'] and len(rows)==a['rows']
 assert data['baseline']==read('protocol.json')['baseline']
 assert sum(c['counts']['pages'] for c in reports)==140
 assert sum(c['counts']['sections'] for c in reports)==26
 assert sum(c['counts']['sourceBlocks'] for c in reports)==14674
 assert sum(t['current'] and not t['old'] for t in topics)==a['gains']
 assert sum(t['old'] and not t['current'] for t in topics)==a['losses']
 for c in reports:
    trace=c['index']['trace'];cands=c['index']['candidates'];stats=c['now']
    assert len(trace)==c['counts']['sourceBlocks'] and len(cands)==c['counts']['raw']
    assert sum(x['all'] for x in c['rows'])==stats['joint']
    assert sum(t['current'] for t in c['topics'])==stats['topics']
    for r in c['rows']:
        assert all(r['id'] in trace[i][3] for i,t in r['citations'])
        assert all(r['id'] in cands[i-1]['mapped'] for i in r['rawIds'])
        assert all(0<n<=len(c['rows']) and n!=r['id'] for n in r['parents'])
    for i,pg,xs,ys,zs in trace:
        assert all(i in cands[n-1]['refs'] for n in xs)
        assert all(i in dict(c['rows'][n-1]['citations']) for n in ys)
        assert all(n in c['goals'] for n in zs)
    for t in c['topics']:
        assert all(n in c['goals'] for n in t['math'][2])
 ctrl=read('control/output/review.json')
 assert sum(x['now']['rows'] for x in ctrl['cases'])==ctrl['now']['rows']==80
 assert sum(x['now']['topics'] for x in ctrl['cases'])==ctrl['now']['topics']
 assert read('output/paired.json')['scores']==sha('output/scores.json') and read('output/paired.json')['control_hash']==sha('control/output/review.json')
 for name,n in [('topics',len(topics)),('claims',len(rows)),('formal',len(goals)),('coverage',14674)]:
    with (base/'output'/(name+'.csv')).open(encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==n+1
 print('Checked matched counts, receipts, all references and proof bindings',actual)
if __name__=='__main__':run()

