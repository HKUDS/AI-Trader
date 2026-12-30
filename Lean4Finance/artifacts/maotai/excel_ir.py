"""Read-only A1 dependency engine. No Python eval, DDE, macros, query refresh or link resolution."""
from openpyxl import load_workbook
from openpyxl.formula.tokenizer import Tokenizer
from openpyxl.utils.cell import range_boundaries,get_column_letter
from openpyxl.formula.translate import Translator
from collections import defaultdict,Counter
from decimal import Decimal,ROUND_HALF_UP
import re,math,hashlib,zipfile,operator
class Stop(Exception):pass
PREC={'=':1,'<>':1,'<':1,'>':1,'<=':1,'>=':1,'&':2,'+':3,'-':3,'*':4,'/':4,'^':5}
def group_refs(sheet,token):
    sh,sep,addr=token.rpartition('!')
    if not sep:sh=sheet
    else:sh=sh.strip("'").replace("''","'")
    return sh,addr.upper().replace('$','')
def rect(sh,r):
    l,t,u,b=range_boundaries(r)
    if not all((l,t,u,b)) or (b-t+1)*(u-l+1)>200000:raise Stop('range-limit')
    return [[f'{sh}!{get_column_letter(col)}{row}' for col in range(l,u+1)] for row in range(t,b+1)]
class Parser:
    def __init__(self,s,f):
        self.sheet=s
        self.t=[t for t in Tokenizer(f).items if t.type!='WHITE-SPACE'];self.i=0
    def token(self):
        return self.t[self.i] if self.i<len(self.t) else None
    def eat(self):
        t=self.token()
        if t is None:raise Stop('truncated')
        self.i+=1;return t
    def parse(self):
        t=self.expr(1)
        if self.token():raise Stop('trailing-token')
        return t
    def expr(self,lo):
        x=self.eat();v=x.value
        if x.type=='OPERAND':
            if x.subtype=='NUMBER':a=['num',v]
            elif x.subtype=='TEXT':a=['text',v[1:-1].replace('""','"')]
            elif x.subtype=='LOGICAL':a=['bool',v=='TRUE']
            elif x.subtype=='ERROR' or '#REF!' in v:a=['err',v]
            elif x.subtype=='RANGE':
                sh,r=group_refs(self.sheet,v)
                if '[' in sh:a=['external',v]
                elif re.fullmatch(r'[A-Z]{1,3}[1-9]\d*(?::[A-Z]{1,3}[1-9]\d*)?',r):
                    a=['range' if ':' in r else 'cell',sh,r,v]
                else:a=['name',v]
            else:raise Stop('operand')
        elif x.type=='OPERATOR-PREFIX' and v in ('-','+'):a=['unary',v,self.expr(7)]
        elif x.type=='PAREN' and x.subtype=='OPEN':
            a=self.expr(1)
            if self.eat().value!=')':raise Stop('parentheses')
        elif x.type=='FUNC' and x.subtype=='OPEN':
            args=[]
            if self.token().value!=')':
                while True:
                    args.append(['blank'] if self.token().value in (',',')') else self.expr(1))
                    if self.token().value!=',':break
                    self.eat()
            if self.eat().value!=')':raise Stop('function')
            a=['fn',v[:-1].upper(),*args]
        else:raise Stop('unsupported token '+v)
        while self.token():
            op=self.token().value
            if op=='%' and 6>=lo:self.eat();a=['unary','%',a];continue
            if PREC.get(op,0)<lo:break
            self.eat();a=['op',op,a,self.expr(PREC[op]+1)]
        return a
def walk(node):
    yield node
    for child in node[1:]:
        if isinstance(child,list):yield from walk(child)
def nums(x):
    if x is None:return 0
    if isinstance(x,(int,float)):return x
    try:return float(x)
    except:raise Stop('non-numeric')
def compare(a,b):
    if isinstance(a,str) or isinstance(b,str):
        if a is None:a=''
        if b is None:b=''
        if isinstance(a,str) and isinstance(b,str):a,b=a.casefold(),b.casefold()
        else:return 1 if isinstance(a,str) else -1
    else:a,b=nums(a),nums(b)
    return (a>b)-(a<b)
def same(a,b):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-8)
    return a==b
def closure(edges,start):
    s=set();stack=list(edges.get(start,()))
    while stack:
        k=stack.pop()
        if k in s:continue
        s.add(k);stack.extend(edges.get(k,()))
    return s
def cycles(graph):
    idx={};low={};stack=[];pending=set();out=[]
    def visit(k):
        low[k]=idx[k]=len(idx);stack.append(k);pending.add(k)
        for j in graph[k]:
            if j not in graph:continue
            if j not in idx:visit(j);low[k]=min(low[k],low[j])
            elif j in pending:low[k]=min(low[k],idx[j])
        if low[k]==idx[k]:
            part=[]
            while True:
                a=stack.pop();pending.remove(a);part.append(a)
                if a==k:break
            if len(part)>1 or k in graph[k]:out.append(part)
    for k in graph:
        if k not in idx:visit(k)
    return out
class Work:
    def __init__(self,p):
        self.path=p;self.cells={};self.deps={};self.active=defaultdict(set);self.rev=defaultdict(set);self.seen=set()
        self.sheets=[];self.func=Counter()
        with zipfile.ZipFile(p) as z:
            xml=[x for x in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',x)]
            self.rawFormulaCount=sum(len(re.findall(br'<f(?:\s|>|/)',z.read(x))) for x in xml)
            self.links=[x for x in z.namelist() if 'externalLinks/' in x or 'vbaProject' in x]
        w=load_workbook(p,data_only=False);values=load_workbook(p,data_only=True)
        self.snames=set(w.sheetnames)
        self.names={n:str(x.attr_text) for n,x in w.defined_names.items()}
        for sheet in w:
            sh=sheet.title
            self.sheets.append(dict(name=sh,state=sheet.sheet_state,rows=sheet.max_row,cols=sheet.max_column,merged=[str(x) for x in sheet.merged_cells.ranges],hiddenRows=[i for i,x in sheet.row_dimensions.items() if x.hidden],hiddenColumns=[i for i,x in sheet.column_dimensions.items() if x.hidden],names={n:str(x.attr_text) for n,x in sheet.defined_names.items()}))
            for c in sheet._cells.values():
                if c.value is None:continue
                k=sh+'!'+c.coordinate
                obj=dict(address=k,raw=c.value,kind=c.data_type,format=c.number_format,style=c.style_id)
                self.cells[k]=obj
                if c.data_type!='f':continue
                obj['cache']=values[sh][c.coordinate].value
                refs=set()
                try:
                    node=Parser(sh,c.value).parse();obj['ast']=node
                    for x in walk(node):
                        if x[0]=='cell':refs.add(x[1]+'!'+x[2])
                        if x[0]=='range':refs.update(i for row in rect(x[1],x[2]) for i in row)
                        if x[0]=='fn':self.func[x[1]]+=1
                        if x[0] in ('err','name','external'):obj.setdefault('warnings',[]).append(x[1])
                except Exception as e:obj['parseError']=str(e)[:140]
                self.deps[k]=refs
                for a in refs:self.rev[a].add(k)
        self.cycles=cycles(self.deps)
        for k in self.deps:
            try:self.val(k)
            except Stop:pass
        self.ractive=defaultdict(set)
        for k,refs in self.active.items():
            for a in refs:self.ractive[a].add(k)
        for k in self.deps:
            obj=self.cells[k]
            obj['direct']=sorted(self.deps[k]);obj['active']=sorted(self.active[k])
            obj['comparison']='blocked' if 'blocked' in obj else 'no-cache' if obj['cache'] is None else 'match' if same(obj['value'],obj['cache']) else 'different'
        assert self.rawFormulaCount==len(self.deps),(p,self.rawFormulaCount,len(self.deps))
    def val(self,k):
        if k.split('!')[0] not in self.snames:raise Stop('missing sheet '+k)
        c=self.cells.get(k)
        if c is None:return None
        if c['kind']=='e':raise Stop('source error '+str(c['raw'])+' '+k)
        if c['kind']!='f':return c['raw']
        if 'blocked' in c:raise Stop(c['blocked'])
        if 'value' in c:return c['value']
        if k in self.seen:raise Stop('cycle '+k)
        self.seen.add(k)
        try:
            if 'parseError' in c:raise Stop(c['parseError'])
            result=self.calc(c['ast'],k)
            if result is None:result=0
            if isinstance(result,(list,complex)) or isinstance(result,float) and not math.isfinite(result):raise Stop('invalid scalar')
            c['value']=result;return result
        except (Stop,ZeroDivisionError,ValueError,OverflowError,IndexError,TypeError) as e:
            c['blocked']=str(e)[:152];raise Stop(c['blocked'])
        finally:self.seen.remove(k)
    def calc(self,a,k):
        op=a[0]
        ev=lambda v:self.calc(v,k)
        def ref(x):
            self.active[k].add(x);return self.val(x)
        if op=='num':return float(a[1])
        if op in ('text','bool'):return a[1]
        if op=='blank':return 0
        if op in ('external','err','name'):raise Stop(op+' '+a[1]+' @ '+k)
        if op=='cell':return ref(a[1]+'!'+a[2])
        if op=='range':return [[ref(i) for i in row] for row in rect(a[1],a[2])]
        if op=='unary':
            v=nums(ev(a[2]));return -v if a[1]=='-' else v/100 if a[1]=='%' else v
        if op=='op':
            x=ev(a[2]);y=ev(a[3]);sym=a[1]
            if sym=='&':return str(x or '')+str(y or '')
            if sym in ('=','<>','<','>','<=','>='):
                s=compare(x,y);return {'=':s==0,'<>':s!=0,'<':s<0,'>':s>0,'<=':s<=0,'>=':s>=0}[sym]
            return {'+':operator.add,'-':operator.sub,'*':operator.mul,'/':operator.truediv,'^':operator.pow}[sym](nums(x),nums(y))
        if op!='fn':raise Stop('syntax')
        f=a[1];args=a[2:]
        if f=='IF':return ev(args[1]) if ev(args[0]) else ev(args[2]) if len(args)>2 else False
        if f=='CHOOSE':
            i=int(nums(ev(args[0])))
            if i<1 or i>=len(args):raise Stop('CHOOSE index @ '+k)
            return ev(args[i])
        if f=='VLOOKUP':
            v=ev(args[0]);t=args[1];idx=int(ev(args[2]));approx=len(args)==3 or bool(ev(args[3]))
            if t[0]!='range':raise Stop('unsupported lookup table')
            table=rect(t[1],t[2]);row=None
            if idx<1 or idx>len(table[0]):raise Stop('lookup index')
            for r in table:
                cmp=compare(ref(r[0]),v)
                if cmp==0:
                    row=r
                    if not approx:break
                elif approx and cmp<0:row=r
                elif approx and cmp>0:break
            if row is None:raise Stop('no match @ '+k)
            return ref(row[idx-1])
        if f=='INDEX' and args[0][0]=='range':
            r=int(ev(args[1]));c=int(ev(args[2])) if len(args)>2 else 1
            if min(r,c)<1:raise Stop('INDEX array')
            return ref(rect(*args[0][1:3])[r-1][c-1])
        def flat(x):
            if isinstance(x,list):
                for z in x:yield from flat(z)
            else:yield x
        values=[list(flat(ev(x))) for x in args]
        data=[x for v in values for x in v if type(x) in [int,float]]
        if f=='SUM':return sum(data)
        if f=='AVERAGE':return sum(data)/len(data)
        if f=='MIN':return min(data or [0])
        if f=='MAX':return max(data or [0])
        if f=='SUMPRODUCT':
            if len(set(map(len,values)))!=1:raise Stop('SUMPRODUCT shape')
            return sum(math.prod(x if type(x) in (float,int) else 0 for x in group) for group in zip(*values))
        if f in ('AND','OR'):return (all if f=='AND' else any)(z for v in values for z in v if z is not None)
        if f=='NPV':
            rate=values[0][0];flows=[z for group in values[1:] for z in group if type(z) in (float,int)]
            return sum(x/(1+rate)**i for i,x in enumerate(flows,1))
        if f=='ROUND':return float(Decimal(str(data[0])).quantize(Decimal(1).scaleb(-int(data[1])),rounding=ROUND_HALF_UP))
        if f=='NORMSDIST':return (1+math.erf(data[0]/math.sqrt(2)))/2
        if f=='LN':return math.log(data[0])
        if f=='EXP':return math.exp(data[0])
        raise Stop('unsupported function '+f)
    def stats(self):
        a=list(self.deps)
        return dict(file=self.path.name,sha=hashlib.sha256(self.path.read_bytes()).hexdigest(),sheets=self.sheets,names=self.names,links=self.links,formulas=len(a),cells=len(self.cells),parsed=sum('ast' in self.cells[i] for i in a),cycles=self.cycles,functions=self.func,counts=Counter(self.cells[i]['comparison'] for i in a),edges=sum(len(x) for x in self.deps.values()),activeEdges=sum(len(x) for x in self.active.values()),warnings={k:v['warnings'] for k,v in self.cells.items() if 'warnings' in v})
    def impact(self,i):
        return dict(static=sorted(closure(self.rev,i)),active=sorted(closure(self.ractive,i)))
    def gaps(self):
        ans=[]
        for i,cell in self.cells.items():
            if cell['kind']!='n':continue
            sh,addr=i.rsplit('!',1);col,row,_,_=range_boundaries(addr)
            for dx,dy in [(1,0),(0,1)]:
                if col<=dx or row<=dy:continue
                neighbors=[get_column_letter(col+dx*s)+str(row+dy*s) for s in (-1,1)]
                cells=[self.cells.get(sh+'!'+x,{}) for x in neighbors]
                if not all(c.get('kind')=='f' for c in cells):continue
                try:fs=[Translator(c['raw'],origin=a).translate_formula(addr) for c,a in zip(cells,neighbors)]
                except Exception:continue
                if fs[0]==fs[1]:ans.append(dict(cell=i,value=cell['raw'],neighbors=neighbors,pattern=fs[0]))
        return ans
