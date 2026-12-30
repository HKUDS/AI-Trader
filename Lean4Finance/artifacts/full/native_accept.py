from native import *
import importlib.abc
class NoFinance(importlib.abc.MetaPathFinder):
 def find_spec(self, fullname, path=None,target=None):
    if fullname.split('.')[0] in ('model','finance','pipeline','solve','z3','replay','runtime8','work8','excel_ir','basis8','precision8','prompts','cert'):raise ImportError(fullname+' is optional')
def accept():
 sys.meta_path.insert(0,NoFinance())
 ui=read(BASE.parents[1]/'workbench/build/native-ui.json')
 rows={};history=[]
 for old in ['pairbirling','pairzacks','alba',next(p.name for p in D.glob('u494*')),'submitted']:
    sub=old=='submitted'
    raw=file(old if not sub else 'pairbirling')
    k=store_source(raw,BASE/'v8/Applicability.lean' if sub else None)
    validate(k)
    d=D/k;p=read(d/'native.json');rec=read(d/'instances.json')
    assert rec['receipt']['sha']==p['receipt']['sha']==sha(d/'Audit.lean')
    assert rec['receipt']['seccomp'] and rec['receipt']['landlock'] and rec['receipt']['uid']==61472
    assert p['engine']=='native' and p['summary']['compiled'] and not p['summary']['untrusted']
    assert len(p['review'])>70 and any(s['stage'].startswith('review') for s in p['sessions'])
    assert all(s['model']==['MiniMax-M4'] and s['host']=='Claude Code' for s in p['sessions'])
    assert not (d/'ir.json').exists() and not (d/'frozen8.json').exists()
    assert [k,p['status'],len(p['summary']['theorems'])] in ui
    for part,x in p['attempts'].items():
        assert digest(x['code'])==x['sha']
        if part.startswith('Proof'):assert x['code'].startswith((d/'Spec.lean').read_text()) and x['uid']==61472
    if sub:
        assert p['code']==(BASE/'v8/Applicability.lean').read_text() and p['links']==[]
    else:
        version=p['freeze']['version']
        assert p['attempts'][version]['uid']==61471 and p['freeze']['spec']==sha(d/'Spec.lean')
        assert lean(reply(k,'spec' if version=='Spec0' else 'specfix'+version[4:]))==(d/'Spec.lean').read_text()
        assert p['code']==(d/'Spec.lean').read_text()+'\n'+lean(reply(k,p['selected'].lower()))
        assert len(p['links'])>0
    assert not (set(history)&{s['session'] for s in p['sessions']})
    history.extend(s['session'] for s in p['sessions'])
    st=p['summary'];rows[old]=dict(key=k,source=p['source'],compiled=st['compiled'],selected=p['selected'],status=p['status'],theorems=len(st['theorems']),proved=len(st['proved']),negated=len(st['refuted']),specialized=len(rec['instances']),other=len(st['unproved'])-len(rec['instances']),sha=sha(d/'Audit.lean'),review=digest(p['review']),delivery=sha(d/'delivery.json'),links=len(p['links']),attempts={t:x['compiled'] for t,x in p['attempts'].items()})
    print(old[:12],rows[old]['theorems'],rows[old]['status'],rows[old]['attempts'])
 assert rows['pairbirling']['attempts']['Proof0']==False and rows['pairbirling']['attempts']['Proof1']
 assert rows['pairbirling']['negated']>0
 assert json.loads((BASE/'logs/native-live.json').read_text())['engine']=='native'
 assert json.loads((BASE/'logs/supplied-result.json').read_text())['engine']=='native'
 assert '1.5.0' in (BASE/'logs/installed-native.txt').read_text()
 # Repeat the original Excel reader in the absence of the financial compiler.
 cells,meta=read_source(file('excel'))
 assert any('M59 ' in x[2] and '#REF!' in x[2] for x in cells)
 seal(BASE/'native-acceptance.json',dict(reports=rows,workbookIntake=dict(pages=meta['pages'],cells=len(cells)),sessions=len(set(history)),ui=sha(BASE.parents[1]/'workbench/build/native-ui.json'),checker=sha(BASE/'NativeCheck.lean'),runner=sha(BASE/'native_runner.py')))
 print('NATIVE ACCEPTED',len(rows),len(cells))
