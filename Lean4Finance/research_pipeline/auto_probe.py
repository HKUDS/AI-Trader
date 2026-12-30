"""Public development baseline: one English NVDA PDF -> anchored claims -> Lean.
No registry, legacy models, private references, stored verdicts or third-party API.
This adapter handles the DBS layout family only. It is not an LLM."""
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime
import argparse, hashlib, json, re, subprocess, tempfile
from .parse import parse_document
from .logical import pdf_blocks
from .store import PROJECT, write_json
from .verification_helpers import ALLOWED_AXIOMS

def digest(raw): return hashlib.sha256(raw).hexdigest()

def unique(rows, pattern):
    hits=[i for i,r in enumerate(rows) if re.fullmatch(pattern,r['text'],re.I)]
    if len(hits)!=1:raise ValueError(f'Expected one match for {pattern}, got {len(hits)}')
    return hits[0]

def anchor(row):
    a=row['source_anchor']
    return dict(page=a['page'],bbox=a['bbox'],text=row['text'])

def amount(row):
    val=row['text']
    if not re.fullmatch(r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?',val):
        raise ValueError('Unsupported numeric format')
    return F(val.replace(',',''))

def half(row):
    a=row['text'].partition('.')[2]
    return F(1,2*10**len(a))

def date_value(t):
    for fmt in ('%d %B %Y','%d %b %Y'):
        try:return datetime.strptime(t,fmt).date().isoformat()
        except ValueError:continue
    raise ValueError('Date format')

def extract(path):
    sha=digest(path.read_bytes())
    source=dict(id='raw'+sha[:12],url='local:report.pdf')
    native=parse_document(path,source,dict(kind='pdf',sha256=sha))
    source['canonical']=dict(canonical_sha256=digest(json.dumps(native,sort_keys=True).encode()))
    with tempfile.TemporaryDirectory() as tmp:
        blocks,_,_,coverage=pdf_blocks(source,native,Path(tmp))
    face=[r for r in blocks if r['source_anchor']['page']==1]
    unique([r for r in face if r['source_anchor']['bbox'][1] < 155],r'NVIDIA Corp')
    unique(face,'DBS Rating')
    def pair(pattern):
        name=face[unique(face,pattern)]
        box=name['source_anchor']['bbox']
        rights=[r for r in face if r['source_anchor']['bbox'][0]>box[2] and abs(r['source_anchor']['bbox'][1]-box[1])<6]
        if len(rights)!=1:raise ValueError('Missing or ambiguous value: '+pattern)
        return [anchor(name),anchor(rights[0])]
    q=pair(r'Share Price\s*\(USD\)')
    tp=pair(r'12-mth Target Price(?: \(USD\))?')
    rating=pair('DBS Rating')
    if rating[1]['text']!='BUY':raise ValueError('Only BUY condition supported')
    day=anchor(face[unique(face,r'\d+ [A-Za-z]+ \d{4}')])
    close=anchor(face[unique(face,r'Closing Price as of .*')])
    policy=r'(?:BUY|BBUUYY) \(>([\d.]+)% total return over the next 12 months for small caps, >([\d.]+)% for large caps\)'
    rule=anchor(blocks[unique(blocks,policy)])
    div=anchor(blocks[unique(blocks,r'\*Share price appreciation \+ dividends')])
    if div['page']!=rule['page']:raise ValueError('Ambiguous dividend scope')
    small,large=re.fullmatch(policy,rule['text'],re.I).groups()
    table=next((r['source_anchor']['page'] for r in blocks if r['text']=='Sales'),None)
    rows=[r for r in blocks if r['source_anchor']['page']==table]
    j=unique(rows,'Sales')
    k=j-1
    while k>=0 and re.fullmatch(r'FY\d{4}\([AF]\)',rows[k]['text']):k-=1
    if k<0 or j-k<3 or not re.fullmatch('FY [A-Za-z]+',rows[k]['text']):raise ValueError('Table layout')
    heads=rows[k+1:j]
    years=[int(t['text'][2:6]) for t in heads]
    if years!=list(range(years[0],years[0]+len(years))):raise ValueError('Nonconsecutive years')
    header=anchor(rows[k])
    by={};checks=[]
    def line():
        nonlocal j
        title=rows[j];cols=rows[j+1:j+1+len(heads)]
        if len(cols)!=len(heads) or any(abs(t['source_anchor']['bbox'][1]-title['source_anchor']['bbox'][1])>4 for t in cols):
            raise ValueError('Incomplete or misaligned row')
        for col,h in zip(cols,heads):
            if abs(col['source_anchor']['bbox'][2]-h['source_anchor']['bbox'][2])>22:raise ValueError('Column offset')
        j+=1+len(heads)
        return title,cols
    def record(metric,kind,i,x,y,r):
        a,b,g=map(amount,[x,y,r]);da,db,dc=half(x),half(y),half(r)/100
        c=g/100+int(kind=='growth')
        if min(a-da,b-db,c-dc)<=0:raise ValueError('Positive-domain proof unavailable')
        # Find a witness if possible. The checker still needs a kernel proof.
        lo=max(b-db,(a-da)*(c-dc));hi=min(b+db,(a+da)*(c+dc))
        witness=[]
        if lo<=hi:
            z=(lo+hi)/2;u=(max(a-da,z/(c+dc))+min(a+da,z/(c-dc)))/2
            witness=list(map(str,[u,z,z/u]))
        checks.append(dict(metric=metric,year=years[i],kind=kind,
            source=[anchor(v) for v in ([heads[i-1]] if kind=='growth' else [])+[heads[i],by[metric][0],label,x,y,r]],
            box=list(map(str,[a,b,c,da,db,dc])),witness=witness,
            query='feasible' if witness else 'minimal_conflict'))
    while j<len(rows) and rows[j]['text'] in ('Sales','Gross Profit','EBITDA','Net Profit','FCF','CAPEX'):
        title,vals=line();key=title['text']
        if key in by:raise ValueError('Duplicate metric')
        by[key]=(title,vals);label,pcts=line()
        if label['text']!='% y/y':raise ValueError('Unknown growth row')
        for i in range(1,len(heads)):record(key,'growth',i,vals[i-1],vals[i],pcts[i])
    while j<len(rows) and rows[j]['text'] in ('EBITDA Margin (%)','Net Margin (%)'):
        label,rates=line()
        metric='EBITDA' if label['text'].startswith('EBITDA') else 'Net Profit'
        for i,t in enumerate(rates):record(metric,'margin',i,by['Sales'][1][i],by[metric][1][i],t)
    if not checks:raise ValueError('No checks generated')
    if amount(q[1])<=0 or amount(tp[1])<=0:raise ValueError('Price')
    return dict(schema='finlean/probe-1',source=sha,issuer='NVDA',broker='DBS',
      title=date_value(day['text']),quoteDate=date_value(close['text'].split('as of ')[1]),
      anchors=dict(header=header,day=day,close=close,spot=q,target=tp,rating=rating,rule=rule,dividend=div),
      checks=checks,policy=dict(large=large,small=small),blocks=len(blocks),
      limits=['Only supported financial summary rows and the 12-month BUY test.',
        'Equal basis and nearest display precision are conditional readings.',
        'No whole-report verdict. No stock-size classification or independent target proof.'])

def rat(x):
    v=F(x)
    return f'({v.numerator}/{v.denominator} : ℚ)'

def statements(d):
    claims=[]
    for i,row in enumerate(d['checks']):
        obj='⟨'+','.join(map(rat,row['box']))+'⟩'
        if row['witness']:
            w=','.join(map(rat,row['witness']))
            typ='Feasible '+obj
            tactic='exact ⟨'+w+', by unfold InBox inside; decide +kernel, by decide +kernel⟩'
        else:
            typ='MinimalConflict '+obj
            tactic='apply separated <;> decide +kernel'
        claims.append((f'row{i}',typ,tactic))
    q,t=[amount(d['anchors'][k][1]) for k in ['spot','target']]
    for size,h in d['policy'].items():
        pred='Clears '+rat(q)+' '+rat(t)+' '+rat(h)
        gap=q*(1+F(h)/100)-t
        if gap<0:
            claims.append((size,'Forced (fun d => 0 ≤ d) ('+pred+')','apply dividend_floor; decide +kernel'))
        else:
            claims.append((size+'DividendIff','∀ d : ℚ, '+pred+' d ↔ '+rat(gap)+' < d',
                           'intro d; unfold Clears; constructor <;> intro h <;> linarith'))
    relation='>' if d['quoteDate']>d['title'] else '≤'
    claims.append(('timing',"("+d['quoteDate'].replace('-','')+" : Nat) "+relation+" "+d['title'].replace('-',''),'decide'))
    return claims

def run(path,folder,prepare=False):
    out=folder/digest(path.read_bytes())
    out.mkdir(parents=True,exist_ok=False)
    try:
        doc=extract(path)
        if digest(path.read_bytes())!=doc['source']:raise ValueError('source moved')
        claims=statements(doc)
        spec=dict(doc=doc,obligations={k:stmt for k,stmt,_ in claims})
        write_json(out/'contract.json',spec)
        frozen=digest((out/'contract.json').read_bytes())
        code='import ResearchCore.SourceAudit\nopen ResearchCore.SourceAudit\nnamespace Probe\n'
        code+=''.join(f'theorem {k} : {stmt} := by\n  {tac}\n#print axioms {k}\n' for k,stmt,tac in claims)+'end Probe\n'
        lean=out/'Probe.lean';lean.write_text(code)
        receipt=dict(contract=frozen,lean=digest(lean.read_bytes()),source=doc['source'],status='prepared')
        if not prepare:
            p=subprocess.run(['lake','env','lean',str(lean)],cwd=PROJECT,capture_output=True,text=True,timeout=600)
            log=p.stdout+p.stderr;(out/'check.log').write_text(log)
            if p.returncode or 'sorryAx' in log:raise ValueError('Kernel check failed; see check.log')
            ax={}
            for k,_,_ in claims:
                m=re.search(r"Probe\."+k+r"['’]? (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",log)
                if not m:raise ValueError('Missing audit '+k)
                values=sorted(set(q.strip() for q in (m[1] or '').split(',') if q.strip()))
                if not set(values)<=ALLOWED_AXIOMS:raise ValueError('Unapproved axiom')
                ax[k]=values
            if frozen!=digest((out/'contract.json').read_bytes()) or digest(lean.read_bytes())!=receipt['lean']:
                raise ValueError('changed after freeze')
            receipt.update(status='verified',axioms=ax,log=digest(log.encode()))
    except Exception as ex:
        write_json(out/'receipt.json',dict(status='review',error=str(ex)))
        raise
    write_json(out/'receipt.json',receipt)
    return dict(status=receipt['status'],title=doc['title'],checks=len(claims),conflicts=sum(not z['witness'] for z in doc['checks']))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pdf',type=Path,nargs='+');ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--prepare',action='store_true')
    args=ap.parse_args()
    for path in args.pdf:print(run(path,args.out,args.prepare))

