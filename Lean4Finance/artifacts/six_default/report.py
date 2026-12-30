"""Rendering and source-backed comparison of two archived submissions."""
from audit import *
import csv
def delta():
    prior=read(O/'prior-review.json')
    current=read(O/'scores.json')
    baseline=read(BASE.parent/'six/output/scores.json')
    assert sha(BASE.parent/'six/output/scores.json')==read(O/'prior-registration.json')['prior']
    assert prior['source']==sha(BASE.parent/'six/output/submission.json')
    data=dict(initial=baseline['now'],old=prior['now'],now=current['now'],cases=current['cases'])
    runs=[dict(x,session=sid) for sid,x in read(O/'sessions.json').items()]+prior['runs']
    allids=set()
    for f in A.glob('*.json'):
        r=read(f);assert r['session'] not in allids and r['prompt']==sha(f.with_suffix('.txt'))
        allids.add(r['session']);assert r['host']=='Claude Code'
    model={v for f in A.glob('*.json') for v in read(f)['model']}
    assert len(model)==1,model
    assert len(set(r['session'] for r in runs))==len(runs)
    data['backend']=next(iter(model));data['nSessions']=len(allids)
    short=[];pair=[];data['gain']=data['loss']=0
    for c in data['cases']:
        k=c['key'];orig=next(v for v in prior['cases'] if v['key']==k)
        c['before']=orig['now']
        assert len(c['rows'])==len(orig['rows'])==20 and len(c['topics'])==len(orig['topics'])==12
        for t,o in zip(c['topics'],orig['topics']):
            assert t['id']==o['id'] and t['topic']==o['topic']
            t['old']=o['current'];t['prior']=o
            t['change']='新增完整' if t['current'] and not t['old'] else '退步' if t['old'] and not t['current'] else '保留' if t['current'] else '仍不完整'
            data['gain']+=int(t['change']=='新增完整');data['loss']+=int(t['change']=='退步')
            pair.append([c['name'],t['id'],t['topic'],t['page'],t['change'],o['current'],t['current'],o['confirmed'],t['confirmed'],o['strict'],t['strict'],o['a'][-1],o['b'][-1],t['a'][-1],t['b'][-1],t['math'][-1]])
        short.append([c['name'],c['before'],c['now']])
    assert data['old']['topics']+data['gain']-data['loss']==data['now']['topics']
    with (O/'matched.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['报告','ID','主题','参考页','变化','旧稿完整','新稿完整','旧稿D','新稿D','旧稿严格D','新稿严格D','旧稿评审A','旧稿评审B','新稿评审A','新稿评审B','新稿数学意见']);w.writerows(pair)
    stats={k:v for k,v in data.items() if k!='cases'}
    stats['reports']=short;stats['source']={str(f.name):sha(f) for f in (O/'prior-review.json',O/'scores.json',O/'submission.json',O/'matched.csv')}
    seal(O/'comparison.json',stats)
    print(data['backend'],'sessions',data['nSessions'],'gains',data['gain'],'losses',data['loss'])
    keys=['both','loc','joint','topics','direct','confirmed','strict','tests','kernel','refuted','aligned','grounded','complete']
    print(' '.join(keys))
    for name,values in [('old',data['initial']),('regraded',data['old']),('current',data['now'])]:print(name,[values[k] for k in keys])
    for name,x,y in short:print(name,[(i,x[i],y[i]) for i in ('joint','topics','confirmed','strict')])
    return data
def display():
    d=delta();res=read(O/'residual.json')
    d['residual']=res
    d['log']=Path('Verified.log').read_text()
    d['theorems']={}
    raw=Path('Verified.lean').read_text()
    for name in read(O/'submission.json')['verified']:
        k,n=name.split('.')
        d['theorems'][name]=next(t for t in raw.split('namespace '+k+'\n')[1].split('end '+k)[0].splitlines() if t.startswith('theorem '+n+' '))
    page=Path('report.html').read_text().replace('__SCORES__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    Path('index.html').write_text(page)
    subprocess.run(['node','inspect.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True,timeout=80)

