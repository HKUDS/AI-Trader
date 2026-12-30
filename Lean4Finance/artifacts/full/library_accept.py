from native import *
import library as lib
from collections import Counter
def accept():
 current,src=lib.get()
 assert src==lib.sources()
 checks=read(lib.home/'check-all.json')
 assert checks['library']==lib.active() and checks['result']['compiled'] and checks['landlock'] and checks['seccomp']
 assert len(checks['result']['messages'])==len(current['entries'])
 ax=read(lib.home/'axiom-audit.json')
 assert len(ax['result']['messages'])==len(current['entries'])
 assert all(not set(t.strip() for t in v.split('[')[-1].split(']')[0].split(','))-{'Classical.choice','propext','Quot.sound'} for v in ax['result']['messages'] if 'depends on axioms:' in v)
 assert read(lib.home/'versions-tested.json')['active']==lib.active()
 assert len({r['name'] for r in current['entries']})==len(current['entries'])
 core={k for k in src if k.startswith('ResearchCore.')}
 assert len(core)==35 and all('public import '+m+'\n' in src['ResearchCore'] for m in core)
 assert all('import FinLean' not in c and 'import ReportModels.NovemberMechanism' not in c for c in src.values())
 assert sum(x['kind']=='theorem' and x['module'] in core for x in current['entries'])==282
 assert read(lib.home/'smoke.json')['version']==lib.active()
 versions=set();results={};ui=read(BASE.parents[1]/'workbench/build/shared-ui.json')
 assert ui['count']==len(current['entries'])
 assert len(ui['tested'])>=5
 for k,used in ui['tested']:
    validate(k)
    d=D/k;doc=read(d/'native.json');r=doc['receipt'];lock=doc['freeze'];m=doc['library']
    key=lock['library'];versions.add(key)
    assert r['library']==m['key']==key==pin(k)
    assert (lib.home/'versions'/key/'build.json').exists()
    assert m==lib.usage(k,r) and used==len(m['symbols'])
    assert doc['source']==sha(file(k)) and r['uid']==61472 and r['landlock'] and r['seccomp']
    assert all(a['model']==['MiniMax-M4'] and a['host']=='Claude Code' for a in doc['sessions'])
    assert len(doc['review'])>50
    if doc['selected']!='Submitted':
        assert any(s['stage'].startswith('lookup') for s in doc['sessions'])
        assert m['query']==reply(k,'lookup')
        assert all(x['code'].startswith((d/'Spec.lean').read_text()) for n,x in doc['attempts'].items() if n.startswith('Proof'))
    indexed={a['name']:a for a in lib.get(key)[0]['entries']}
    direct={a['name'] for dec in r['result']['declarations'] for a in dec['library'] if a['name'] in indexed}
    assert all(z['name'] in direct for z in m['symbols'])
    assert doc['summary']['compiled'] and not doc['summary']['untrusted'],k
    results[k]=dict(key=k,status=doc['status'],source=doc['source'],version=key,delivery=sha(d/'delivery.json'),lean=r['sha'],attempt=doc['selected'],lookup=m['modules'],imports=m['imports'],symbols=[z['name'] for z in m['symbols']],lemmas=m['theorems'],publicTheorems=len(doc['summary']['theorems']),proved=len(doc['summary']['proved']),refuted=len(doc['summary']['refuted']),other=len(doc['summary']['unproved']))
 tc=read(lib.home/'TypeReview.json')
 assert tc['sha']==sha(lib.home/'TypeReview.lean') and tc['result']['compiled']
 assert len(report_status(tc['result'])['theorems'])==3
 assert len(versions)>=2
 assert sum(bool(r['symbols']) for r in results.values() if r['attempt']!='Submitted')>=2
 for fname in ['ForwardMultiple','ShareBasis']:
    e=read(lib.home/'extensions'/(fname+'.json'))
    assert e['code']==sha(BASE.parents[1]/'ResearchExtensions'/(fname+'.lean'))
    assert e['importCheck']['result']['compiled'] and e['verified']['result']['compiled']
    assert e['importCheck']['library']==e['version']
 assert any(z['name'].endswith('.no_common_eps_of_cross_ne') for z in current['entries'])
 assert any('ResearchExtensions.ForwardMultiple.no_common_eps_of_cross_ne' in v['lemmas'] for v in results.values())
 trial=lib.home/'reuse-trial'
 record=read(trial/'success.json');t=record['attempt']
 assert sha(trial/f'Attempt{t}.lean')==record['sha']
 assert (trial/f'Attempt{t}.lean').read_text().startswith((D/record['key']/'Spec.lean').read_text())
 test=read(trial/f'Attempt{t}.json')
 assert record['theorems']==lib.usage(record['key'],test)['theorems'] and test['result']['compiled']
 assert 'ResearchCore.ForecastRules.compound_band_incompatible_with_bounds' in record['theorems']
 assert len({p['source'] for p in results.values()})>=4
 counts=lib.stats(current)
 lib.save(lib.home/'acceptance.json',dict(**counts,reports=results,coreModules=len(core),coreTheorems=282,checker=sha(BASE/'NativeCheck.lean'),runner=sha(BASE/'native_runner.py'),catalog=sha(lib.home/'versions'/lib.active()/'catalog.json'),visible=len(checks['result']['messages']),trial=record['sha'],ui=ui))
 print('SHARED OK',counts,len(results))
if __name__=='__main__':accept()

