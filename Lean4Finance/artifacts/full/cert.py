"""Translate only trusted compiled arithmetic ASTs. No raw Lean from reports or agent."""
from model import *
import shlex
def remote(src):
 cfg=Path.home()/'.config/finlean';pr=read(cfg/'config.json')
 ssh=['ssh','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oForwardAgent=no','-oClearAllForwardings=yes','-oConnectTimeout=12']
 if pr.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
 check(all(re.fullmatch('/[A-Za-z0-9/_-]+',pr[x]) for x in ('project','env')) and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]*',pr['alias']),'ssh configuration')
 program=(ROOT/'workbench/remote.py').read_text()
 cmd='cd '+pr['project']+' && source '+pr['env']+'/env.sh && '+pr['env']+'/pipeline-venv/bin/python -c '+shlex.quote(program)
 res=subprocess.run(ssh+[pr['alias'],cmd],input=src.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=148)
 if res.returncode:raise RuntimeError((res.stdout+res.stderr).decode(errors='replace')[:1000])
 return res.stdout.decode()
def generate(ir,ar,g):
 lines=['import Init','namespace Audit','set_option maxRecDepth 6000','set_option maxHeartbeats 4000000']
 names={};seen={};bundles={};defs={}
 def prove(st):
    if st not in seen:
        id='fact'+str(len(seen))
        lines.extend([f'theorem {id} : {st} := by decide +kernel','#print axioms Audit.'+id])
        seen[st]=id;defs[id]=st
    return seen[st]
 for k,r in ar.items():
    if 'lean' in r:
        names[k]=[prove(x) for x in r['guards']]+[prove(('' if r['value'] else '¬ ')+r['lean'])]
 def world(label,key,premises,prop=None):
    w=g['worlds'][key]
    def sub(s):
        return re.sub(r'w\.v_([A-Za-z][a-zA-Z0-9_]*)',lambda m:rat(w[m[1]]),s)
    p={n:prove(sub(g['catalog'][n]['lean'])) for n in premises}
    if prop:p['conclusion']=prove(sub(prop))
    bundles[label]=dict(world=key,proofs=p)
 for group,keys in [('premises','base'),('all','disclosures')]:
    for j,c in enumerate(g[group]):
        if c.get('witness'):world(group,c['witness'],g[keys])
        for n,(status,key) in c.get('removals',{}).items():
            if status=='sat' and key:world(f'{group}.{j}.drop.{n}',key,[t for t in c['core'] if t!=n])
 for n,q in g['queries'].items():
    for typ in ['holds','violated','different']:
        entry=q.get(typ)
        if entry and entry[0]=='sat' and entry[1]:
            st=q['differentGoal'] if typ=='different' else q['goal']
            if typ=='violated':st='¬ ('+st+')'
            world(n+'.'+typ,entry[1],q['premises'],st)
 lines.append('end Audit')
 return '\n'.join(lines)+'\n',dict(local=names,bundles=bundles,statements=defs)
def run(k,ir,ar,g):
 folder=D/k;src,info=generate(ir,ar,g)
 seal(folder/'Audit.lean',src);seal(folder/'index.json',info)
 fp=sha(folder/'Audit.lean')
 if not info['statements']:return dict(count=0,sha=fp)
 path=folder/'Audit.log';log=path.read_text() if path.exists() else remote(src)
 hits=re.findall(r"'Audit\.(fact[0-9]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",log)
 check('sha256 '+fp in log and 'sorry' not in log and 'error:' not in log and [x for x,v in hits]==list(info['statements']) and all(not v or set(v.split(', '))<={'propext','Quot.sound','Classical.choice'} for x,v in hits),'kernel receipt')
 seal(path,log)
 return dict(count=len(hits),sha=fp,log=sha(path),bundles=len(info['bundles']),local=len(info['local']),engine='Lean 4.36.0')
