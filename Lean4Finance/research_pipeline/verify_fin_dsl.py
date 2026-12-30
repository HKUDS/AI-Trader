"""Check the frozen IR, compiler, source refinements and every emitted execution."""
import re,json
from fractions import Fraction as F
from .fin_dsl import Store,PROJECT,write_json,GEN,RECIPE,OUT,build,generate,guard,sha,formulas
from .store import now
from .verify_investment_chain import public_theorems
from .verification_helpers import Runner,ALLOWED_AXIOMS

LEAN=['ResearchCore/FinDSL.lean','ResearchCore/FinRefinement.lean',GEN,'ReportModels/FinChecks.lean']
FILES=LEAN+[RECIPE,'research_pipeline/fin_dsl.py','research_pipeline/verify_fin_dsl.py',
           'ResearchCore/Thesis.lean','ResearchCore/MetricPolicy.lean','ReportModels/NovemberMechanism.lean',
           'research_pipeline/verification_helpers.py','lean-toolchain','lake-manifest.json']
LOGS=['FinDSLAxioms.lean','FinDSLRun.lean','dsl_build.log','dsl_axioms.log','dsl_execution.log']
CERT='verification/dsl_result.json'

def names():
    return [t for path in LEAN for t in public_theorems(PROJECT/path,path[:-5].replace('/','.').replace('FinRefinement','FinDSL'))]

def script(docs):
    src=["""import ReportModels.FinChecks
open ResearchCore.Thesis ResearchCore.FinDSL ReportModels.FinPrograms
def qstr (x : ℚ) := s!"{x.num}/{x.den}"
def flag : Status → String
  | .supported => "S"
  | .refuted => "R"
  | .unknown => "U"

def checkRows (name : String) (make : Point → Report) (xs : List Point) : IO Unit := do
  for p in xs do
    let r := make p
    let some a := run r.availableOn r | throw (IO.userError "invalid scenario")
    IO.println s!"F|{name}|{qstr a.delivered}|{qstr a.sales}|{qstr a.profit}|{qstr a.freeCash}|{qstr a.price}|{a.hurdlePass}|{flag a.numerical}|{flag (certified r.availableOn r .supported)}"

def checkGraph (key : String) (fixed atomCount : Nat) (expr : Rule) : IO Unit := do
  let mut results := ""
  for i in [:3+atomCount*3] do
    let atom (n : Nat) : Status :=
      if n < fixed then .supported else
      if i = 0 then .unknown else if i = 1 then .supported else if i = 2 then .refuted else
      if n-fixed = (i-3)/3 then
        match (i-3)%3 with
        | 0 => .refuted
        | 1 => .unknown
        | _ => .supported
      else if (i-3)%3 = 2 then .unknown else .supported
    let a := evaluate atom expr
    if a != evaluate atom (simplify expr) then throw (IO.userError "optimization mismatch")
    results := results ++ flag a
  IO.println s!"G|{key}|{results}"
"""]
    for d in docs:
        n=d['module'];e=d['evidence']
        src.append(f'#eval checkRows "{n}" {n} ReportModels.Thesis.{n}.scenarios')
        for k in e['rules']:
            src.append(f'#eval checkGraph "{n}.{k}" {len(e["facts"])} {len(e["missing"])} {n}_{k}')
    return '\n'.join(src)+'\n'

def spec(e,assignment):
    states={k:'S' for k in e['facts']};states.update(assignment)
    for k,branches in e['rules'].items():
        ok=any(all(states[n]=='S' for n in terms) for terms in branches)
        no=all(any(states[n]=='R' for n in terms) for terms in branches)
        states[k]='S' if ok else 'R' if no else 'U'
    return states

def vectors(e):
    keys=list(e['missing'])
    for status in 'USR':yield spec(e,{k:status for k in keys})
    for key in keys:
        for one,others in [('R','S'),('U','S'),('S','U')]:
            yield spec(e,{k:one if k==key else others for k in keys})

def check_log(s,docs,log):
    _,_,grids=generate(s,True)
    by={};graphs={}
    for d in docs:
        n=d['module'];e=d['evidence']
        tests=list(vectors(e))
        for k in e['rules']:graphs[n+'.'+k]=''.join(v[k] for v in tests)
        by[n]=[]
        for row in grids[d['slug']].values():
            price=row['target']
            state='U'
            if d['program']['policy']:
                p,div,h=d['program']['policy'];c=d['observations']
                outcome=100*((price+(F(c[div]['value']) if div else 0))/F(c[p]['value'])-1)
                state='S' if outcome>F(c[h]['value']) else 'R'
            by[n].append(([row[k] for k in ['delivered','sales','net','fcf','target']],str(row['pass']).lower(),state,'U'))
    seen=set();counts={k:0 for k in by}
    for line in log.splitlines():
        if line.startswith('G|'):
            _,key,v=line.split('|')
            guard(key not in seen and v==graphs[key],'evidence mismatch '+key)
            seen.add(key)
        if line.startswith('F|'):
            _,n,*values,passed,status,issuer=line.split('|')
            idx=counts[n];counts[n]+=1
            guard(idx<len(by[n]) and (list(map(F,values)),passed,status,issuer)==by[n][idx],f'trace mismatch {n} {idx}')
    guard(seen==set(graphs) and all(counts[n]==len(v) for n,v in by.items()),'incomplete trace')
    return dict(cases=counts,graphs=len(graphs),states=sum(map(len,graphs.values())),fields=8*sum(counts.values()))

def current(s):
    docs=build(s);v=json.loads((s.root/CERT).read_text());out=s.root/'verification'
    guard(v['success'] and v['manifest']==sha(s.root/OUT),'manifest')
    guard(v['files']=={p:sha(PROJECT/p) for p in FILES} and v['logs']=={k:sha(out/k) for k in LOGS},'files changed')
    guard(script(docs)==(out/LOGS[1]).read_text() and check_log(s,docs,(out/LOGS[-1]).read_text())==v['counts'],'outputs')
    guard(list(v['proofs'])==names() and all(set(a)<=ALLOWED_AXIOMS for a in v['proofs'].values()),'axioms')
    return docs,v

if __name__=='__main__':
    s=Store()
    try:
        docs=build(s);out=s.root/'verification';runner=Runner(PROJECT,out,'dsl')
        runner.run(['lake','build','ReportModels.FinChecks'],'build')
        proof=runner.audit('ReportModels.FinChecks',names(),out/LOGS[0])
        (out/LOGS[1]).write_text(script(docs))
        _,log=runner.run(['lake','env','lean',str(out/LOGS[1])],'execution')
        counts=check_log(s,docs,log)
        write_json(s.root/CERT,dict(success=True,at=now(),manifest=sha(s.root/OUT),proofs=proof,counts=counts,
             files={p:sha(PROJECT/p) for p in FILES},logs={k:sha(out/k) for k in LOGS}))
        print(len(proof),counts)
    finally:s.close()
