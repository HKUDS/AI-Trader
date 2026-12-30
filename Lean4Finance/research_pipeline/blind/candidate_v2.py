"""Open-development successor. Never used for H1 or the frozen R1 evaluation."""
from fractions import Fraction as F
import re,sys,hashlib,json,subprocess,tempfile
from pathlib import Path

HEADER="""import ReportModels.FinChecks
open ResearchCore.FinDSL
def numberAnswer (v : ℚ) := s!"{v.num}/{v.den}"
def statusAnswer : Status → String
  | .unknown => "U"
  | .refuted => "R"
  | .supported => "S"
def runCase (cut : Nat) (x : Report) : String :=
  match run cut x with
  | none => "U"
  | some r => String.intercalate "," [numberAnswer r.sales,numberAnswer r.profit,
      numberAnswer r.freeCash,numberAnswer r.price,statusAnswer r.numerical]
def growthAnswer (x y : ℚ) :=
  match growth x y with
  | none => "U"
  | some z => numberAnswer z
"""
def num(x):
    if type(x) not in (int,str) or not re.fullmatch(r'-?(?:0|[1-9][0-9]{0,35})(?:[.][0-9]{1,36}|/[1-9][0-9]{0,35})?',str(x)):
        raise ValueError('decimal or rational text required')
    r=F(x)
    if max(abs(r.numerator),r.denominator)>=10**36:raise ValueError('36 digit transport bound')
    return f'({r.numerator}/{r.denominator} : ℚ)'
def nat(x):
    if type(x)!=int or not 0<=x<100000000:raise ValueError('nat')
    return str(x)
def vector(v,n):
    if len(v)!=n:raise ValueError('arity')
    return ','.join(map(num,v))
def mandate(m):
    if m is None:return 'none'
    p,d,l,u=m
    return '(some ⟨'+vector([p,d,l],3)+', '+('none' if u is None else 'some '+num(u))+'⟩)'
def expression(x):
    if x['op']=='growth':return 'growthAnswer '+num(x['from'])+' '+num(x['to'])
    if x['op']=='judge':return 'statusAnswer (judge '+mandate(x['rule'])+' '+num(x['target'])+')'
    if x['op']=='evidence':
        def tree(t):
            if type(t)==int:return '(.fact '+nat(t)+')'
            k,a,b=t
            return '(.'+{'&':'require','|':'alternative'}[k]+' '+tree(a)+' '+tree(b)+')'
        states=','.join({'S':'.supported','R':'.refuted','U':'.unknown'}[k] for k in x['states'])
        return 'statusAnswer (evaluate (fun i => (['+states+'] : List Status)[i]?.getD .unknown) (simplify '+tree(x['tree'])+'))'
    k,n={'PE':('earnings',4),'PB':('book',5),'DCF':('discounted',7)}[x['op']]
    if len(x['route'])!=n:raise ValueError('route signature')
    body='⟨⟨⟨'+vector(x['ops'],12)+'⟩,'+vector(x['cash'],2)+', .'+k+' '+' '.join(map(num,x['route']))+', 0⟩, '+mandate(x['rule'])+', .scenario, '+nat(x['asOf'])+'⟩'
    return 'runCase '+nat(x['cut'])+' '+body
def run(tasks):
    lines=[HEADER];ids=set()
    for x in tasks:
        key=x['id']
        if not re.fullmatch('[0-9a-f]{20}',key) or key in ids:raise ValueError('identity')
        ids.add(key)
        try:compiled=expression(x)
        except (ValueError,ZeroDivisionError,KeyError,TypeError):
            continue
        lines.append(f'#eval IO.println ("REPLY|{key}|" ++ ({compiled}))')
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'Submission.lean';file.write_text('\n'.join(lines)+'\n')
        p=subprocess.run(['lake','env','lean',str(file)],capture_output=True,text=True,timeout=600)
        if p.returncode:raise RuntimeError('Lean submission build failed: '+str(p.returncode))
    ans={}
    for row in p.stdout.splitlines():
        if row.startswith('REPLY|'):
            _,k,v=row.split('|')
            if k in ans or k not in ids:raise ValueError('duplicate')
            ans[k]=v
    return ans
if __name__=='__main__':
    path=Path(sys.argv[1]);out=Path(sys.argv[2]);tasks=json.loads(path.read_text())
    resp=dict(input=hashlib.sha256(path.read_bytes()).hexdigest(),answers=run(tasks))
    with out.open('x') as fp:json.dump(resp,fp,sort_keys=True)
    print('Submitted',len(resp['answers']))
