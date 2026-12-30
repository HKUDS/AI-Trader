"""Bound economic display precision separately from arithmetic reproducibility."""
from audit import *
from fractions import Fraction as F
import math,copy
def fmtstep(fmt):
 # Ignore colors, alignment and literal currency. Do not infer precision for General or time values.
 pattern=fmt.split(';')[0]
 pattern=re.sub(r'"[^"]*"|\[[^]]+\]|\\.|_.|\*.','',pattern).strip()
 if not re.fullmatch(r'[$#0,]+(?:\.0+)?%?',pattern) or pattern.rstrip('%').endswith(','):return None
 return F(1,(100 if pattern.endswith('%') else 1)*10**len(pattern.rstrip('%').partition('.')[2]))
def load(k):
 import excel_ir
 if file(k).suffix!='.xlsx':return None
 return excel_ir.Work(file(k))
def evidence(w):
 import openpyxl.utils as u
 errors=[];labels=[];guards=[];audit={};names={}
 for addr,c in w.cells.items():
    raw=c['raw']
    if c['kind']=='f':
        comp=c['comparison'];cached=c['cache'];value=c.get('value')
        good=all(type(v) in (int,float) and math.isfinite(v) for v in (cached,value))
        delta=abs(float(value)-float(cached)) if good else None
        # A match within binary roundoff is a separate test, never a dollar tolerance.
        ulps=delta/max(math.ulp(float(value)),math.ulp(float(cached))) if good else None
        step=fmtstep(c['format'])
        exact=good and ulps<=2 and comp=='match'
        audit[addr]=dict(formula=raw,fmt=c['format'],step=str(step) if step else None,cache=str(cached),evaluated=str(value),ulps=ulps,verified=exact,comparison=comp,active=c['active'])
        if '#REF!' in raw:
            errors.append(dict(address=addr,formula=raw,status='阻断' if comp=='blocked' else '公式含无效引用，当前分支可复算',active=c['active']))
        if comp=='different':guards.append(addr)
    elif isinstance(raw,str):
        sh,cell=addr.rsplit('!',1)
        match=re.fullmatch(r'([A-Z]+)(\d+)',cell)
        if match:
            col,row=match[1],int(match[2])
            names[sh,col,row]=raw.strip()
 # Candidate duplicate financial line labels whose preceding financial block consistently names a different segment.
 for (sh,col,row),text in names.items():
    tag=re.fullmatch(r'(.+?)\s*\(([^()]+)\)',text)
    if not tag or not re.search('FCFF|EBITDA|cash flow|profit|revenue',tag[1],re.I):continue
    before=[(j,names.get((sh,col,j),'')) for j in range(max(1,row-9),row)]
    named=[(j,m[1].casefold()) for j,t in before if (m:=re.search(r'(?:market|share|revenue[s]?)\s*\(([a-zA-Z ]+)\)$',t,re.I))]
    if len(named)<2 or len({x[1] for x in named})!=1 or named[-1][1]==tag[2].casefold():continue
    duplicates=[j for (s,x,j),t in names.items() if s==sh and x==col and j!=row and t==text]
    if not duplicates:continue
    supports=[]
    for a,ev in audit.items():
        if a.rsplit('!',1)[0]!=sh or re.sub('[A-Z]','',a.rsplit('!',1)[1])!=str(row):continue
        if any(re.sub('[A-Z]','',v.rsplit('!',1)[-1]) in (str(row-1),str(row-2)) for v in ev['active']):supports.append(a)
    if supports:labels.append(dict(address=sh+'!'+col+str(row),label=text,segment=named[-1][1],headers=[sh+'!'+col+str(i) for i,t in named],duplicates=duplicates,supports=supports))
 return dict(formulas=audit,count=w.rawFormulaCount,counts=collections.Counter(x['comparison'] for x in audit.values()),references=errors,labels=labels,different=guards)
def apply(k,ir,w,work):
 out=copy.deepcopy(ir);blocks=doc(k)['blocks'];risks=[];byname={}
 for n,r in out['vars'].items():
    for v in r['obs']:
        t=blocks[v['block']][2];meta=dict(raw=v['token'],span=v['span'],priorRadius=v['radius'],kind='printed',block=v['block'])
        if w:
            matched=re.match(r'^(.+?![A-Z]+\d+) ',t)
            address=matched[1] if matched else ''
            c=w.cells.get(address,{})
            formula=c.get('kind')=='f'
            field=c.get('cache') if formula else c.get('raw')
            step=fmtstep(c.get('format',''))
            checked=work['formulas'].get(address,{}).get('verified') if formula else True
            # A digit from an A1 address, a formula literal or its heading is not an observed result.
            located=(v['span'][0]>=t.rfind(' | cache ')+9 if formula else v['span'][0]>=len(address)+1)
            valid=type(field) in (float,int) and located and F(str(field))==F(v['token'].replace(',','')) and bool(step) and checked
            meta.update(kind='formulaCache' if formula else 'inputCell',address=address,fmt=c.get('format'),verified=bool(valid),stored=str(field))
            if valid:
                scale=F(v['value'])/F(str(field)) if field else F(10)**v.get('sourceScale',__import__('model').units[r['unit']][2])
                if scale<=0 or scale not in [F(10)**i for i in (0,3,6,9,12)]:valid=False
                elif '%' in c['format'] and scale!=1:valid=False
                else:
                    tick=step*scale;raw=F(v['value'])
                    # Excel displayed rounding, sign symmetric. Analytical interval is centered on that display.
                    center=int(abs(raw)/tick+F(1,2))*tick*(1 if raw>=0 else -1)
                    meta.update(rawBase=str(raw),step=str(tick))
                    v.update(value=str(center),radius=str(tick/2))
            if not valid:
                meta['verified']=False;risks.append([n,address,'原值、单元格格式或实际计算路径未通过，不能免除冲突'])
        elif r['role']=='target':
            meta.update(kind='publishedTarget',policy='精度待证，另查正文报价步长')
        elif re.search(r'(about|approximately|around|nearly|~|≈)\s*\$?\s*$',t[:v['span'][0]],re.I):
            meta['kind']='approximate';risks.append([n,v['block'],'近似值'])
        meta.update(center=v['value'],radius=v['radius'])
        byname.setdefault(n,[]).append(meta)
 return out,byname,risks
def trail(work,addresses):
 forms=work['formulas'];seen=set();stack=list(addresses)
 while stack:
    a=stack.pop()
    if a in seen:continue
    seen.add(a)
    if a in forms:stack.extend(forms[a]['active'])
 return dict(formulas=sorted(seen&forms.keys()),unverified=sorted(a for a in seen&forms.keys() if not forms[a]['verified']))

