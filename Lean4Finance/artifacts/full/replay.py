"""Recheck source scales and use all declared input observations. Never edit the submitted IR."""
from audit import *
from model import F,units,local
import solve,cert,copy
scales={'T':12,'trillion':12,'B':9,'billion':9,'bn':9,'M':6,'million':6,'mn':6,'K':3,'thousand':3}
def normalize(k,ir):
 s=copy.deepcopy(ir);changes=[];flags=[];rows=doc(k)['blocks']
 styles={}
 if file(k).suffix=='.xlsx':
    from openpyxl import load_workbook
    book=load_workbook(file(k),data_only=True,keep_links=False)
    for sh in book:
        for c in sh._cells.values():
            if type(c.value) in (float,int):
                styles[sh.title+'!'+c.coordinate]=(c.number_format,F(str(c.value)))
 for n,v in s['vars'].items():
    power=units[v['unit']][2]
    for q in v['obs']:
        i=q['block'];t=rows[i][2].replace('−','-');a,b=q['span'];tail=t[b:];head=t[:a]
        assert t[a:b]==q['token']
        if styles and v['unit']=='pct':
            address=re.match(r'^(.+?![A-Z]+[0-9]+) ',t)
            fmt,raw=styles.get(address[1] if address else '',('',None))
            if raw is not None and F(q['value'])*100==raw and '%' in fmt and not (t[a-1:a].isalpha()):
                changes.append(dict(name=n,block=i,fromScale=-2,toScale=0,token=q['token'],format=fmt,address=address[1]))
                q.update(sourceScale=0,value=str(raw),radius='0')
                continue
            flags.append([n,i,'表格百分比未确认，核对单元格类型和真实存储值'])
        if re.search(r'(?:about|nearly|around|approximately|approx\.|~|≈|roughly|more than|less than)\s*\$?\s*$',head,re.I):
            flags.append([n,i,'近似或非等式措辞，仅作显示精度检查'])
        if re.search(r'(?:\d,|\d-)$',head):flags.append([n,i,'数字的左边界有歧义'])
        m=re.match(r'^(?:([TBMK])\b|\s*(trillion|billion|million|thousand|bn|mn)\b)',tail)
        if not m:continue
        suffix=m[1] or m[2];scale=scales[suffix]
        if scale==power:continue
        if tuple(v['dimension']) not in [(1,0),(0,1)]:
            flags.append([n,i,'后缀与变量量纲有歧义']);continue
        changes.append(dict(name=n,block=i,fromScale=power,toScale=scale,token=q['token']+m[0]))
        for f in ('value','radius'):q[f]=str(F(q[f])*F(10)**(scale-power))
        q['sourceScale']=scale
 return s,changes,flags
def run(k):
 from pipeline import verify
 verify(k)
 d=D/k;orig=read(d/'ir.json');ir,changes,flags=normalize(k,orig)
 h=d/'replay';h.mkdir(exist_ok=True)
 seal(h/'ir.json',ir)
 previous=read(d/'global.json')
 ar=local(ir);seal(h/'local.json',ar)
 g=read(h/'global.json') if (h/'global.json').exists() else solve.solve(ir,timeout=75,strict=True)
 seal(h/'global.json',g)
 r=cert.run(k+'/replay',ir,ar,g)
 seal(h/'kernel.json',r)
 out=dict(changes=changes,flags=flags,additional=[i for i in g['base'] if i not in previous['base']],before=previous['all'][0]['status'],after=g['all'][0]['status'],premises=g['premises'][0]['status'],cores=g['all'],kernel=r,changed={n:[old['status'],g['queries'][n]['status']] for n,old in previous['queries'].items() if n in g['queries'] and old['status']!=g['queries'][n]['status']},outcomes={n:q for n,q in g['queries'].items() if q.get('subject') and ir['vars'][q['subject']]['role'] in ('target','return')})
 seal(d/'replay.json',out)
 print('STRICT',k,len(changes),len(flags),len(out['additional']),out['premises'],out['after'],[(n,q['status']) for n,q in out['outcomes'].items()],r['count'])
