"""Build the workstation from original, immutable adaptive audit evidence."""
import json, hashlib, shutil, re, sys, os, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
CORE=BASE.parent; A=CORE/'artifacts/adaptive'; P=BASE/'public'; OUT=P/'data'; OUT.mkdir(exist_ok=True)
def read(path):return json.loads(Path(path).read_text())
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
    allc=read(A/'output/scores.json'); layout=read(A/'layout.json')
    cert=read(A/'output/submission.json');control=read(A/'control/output/review.json')
    assert cert['lean']==sha(A/'Verified.lean') and cert['log']==sha(A/'Verified.log') and allc['run']==sha(A/'output/submission.json')
    for file in ['Verified.lean','Verified.log']:shutil.copyfile(A/file,OUT/file)
    lines=(A/'Verified.lean').read_text().splitlines()
    logs=(A/'Verified.log').read_text().splitlines()
    latest=read(CORE/'corpus/nvidia/holdout/results.json')['cases']
    index=dict(engine=cert['engine'],backend=allc['model'][0],hash=cert['lean'],spec=cert['spec'],now=allc['now'],old=allc['old'],control=control['now'],cases=[])
    for c in allc['cases']:
        k=c['key'];pdf=CORE/f'artifacts/e4/sources/{k}.pdf'
        info=read(A/'output'/f'{k}-intake.json')
        assert sha(pdf)==info['source']
        shutil.copyfile(pdf,OUT/(k+'.pdf'))
        doc=CORE/'artifacts/e4/intake'/k/info['source']/'design.txt'
        bl={int(n):txt for n,txt in re.findall(r'(?m)^(\d+) (.*)$',doc.read_text().split('BEGIN DOCUMENT\n')[1].split('\nEND DOCUMENT')[0])}
        assert sha(doc)==info['packet'] and len(layout[k]['blocks'])==len(bl)
        blocks=[]
        for i,page,row,kind,box,sz,bold,head,h in layout[k]['blocks']:
            assert hashlib.sha256(bl[i].encode()).hexdigest()==h
            blocks.append([page,box,bl[i],row,kind,head])
        c['blocks']=blocks
        c['sourceHash']=info['source']
        c['summary']=next(a for a in latest if a['k']==k)
        c['summary']={key:c['summary'][key] for key in ('date','price','thesis','name')}
        c['control']=next(r for r in control['cases'] if r['key']==k)['now']
        for n,g in c['goals'].items():
            name=('verify_' if g['direction']=='prove' else 'reject_')+n
            fq='Fidelity.'+k+'.'+name
            assert k+'.'+name in cert['verified']
            first=lines.index('namespace '+k);end=lines.index('end '+k)
            m=next(i for i in range(first,end) if lines[i].startswith('theorem '+name+' : '))
            defs=[next(i for i in range(first,end) if lines[i].startswith('def v_'+x+' : ')) for x in (g['depends']+g['against'])]
            g['code']=[[i+1,lines[i]] for i in defs+[m,m+1]]
            g['receipt']=next(t for t in logs if t.startswith("'"+fq+"'"))
            g['fullName']=fq
            g['mentions']=[r['id'] for r in c['rows'] if n in r['formulaHints']]
        for r in c['rows']:
            r['citations']=[n for n,t in r['citations']]
            r['children']=[x['id'] for x in c['rows'] if r['id'] in x['parents']]
        for q in c['topics']:
            q['rows']=[r['id'] for r in c['rows'] if r['topic']==q['id']]
            q['goals']=[n for n,g in c['goals'].items() if g['topic']==q['id']]
        for x in c['index']['candidates']:
            if 'disposition' not in x:x['disposition']=['linked' if x['mapped'] else 'uncertain','']
        save(OUT/(k+'.json'),c)
        index['cases'].append(dict(key=k,name=c['name'].replace(' 课程报告',''),date=c['summary']['date'],pages=c['counts']['pages'],now=c['now'],price=c['summary']['price'],hash=sha(pdf)))
        print(k,len(bl),len(c['rows']),len(c['goals']),c['summary']['date'])
    save(OUT/'index.json',index)
    subprocess.run(['node','icons.cjs'],check=True)
if __name__=='__main__':build()
