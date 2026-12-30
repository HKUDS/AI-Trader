"""Shared execution and axiom audit plumbing; no semantic acceptance policy."""
from fractions import Fraction as F
import subprocess,re
ALLOWED_AXIOMS={'propext','Classical.choice','Quot.sound'}
class Runner:
 def __init__(self,project,out,stem):self.project=project;self.out=out;self.stem=stem
 def run(self,cmd,stage,required=True):
  p=subprocess.run(cmd,cwd=self.project,capture_output=True,text=True);text=p.stdout+p.stderr;(self.out/(self.stem+'_'+stage+'.log')).write_text(text)
  if required and p.returncode:raise RuntimeError(stage+': '+text[-8000:])
  return p,text
 def audit(self,module,names,file):
  if len(set(names))!=len(names):raise ValueError('Repeated theorem audit target')
  file.write_text('module\nimport '+module+'\n'+'\n'.join('#print axioms '+n for n in names)+'\n');_,text=self.run(['lake','env','lean',str(file)],'axioms');proofs={}
  for name in names:
   m=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",text)
   if m:axioms={x.strip() for x in m[1].split(',') if x.strip()}
   elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",text):axioms=set()
   else:raise ValueError('Missing theorem '+name)
   if not axioms<=ALLOWED_AXIOMS:raise ValueError('Unapproved axiom '+name)
   proofs[name]=sorted(axioms)
  return proofs
 def execute(self,file,outputs):
  _,text=self.run(['lake','env','lean',str(file)],'execution');actual={};kinds={}
  for line in text.splitlines():
   if line.startswith('RAT|'):_,key,n,d=line.split('|');value=F(int(n),int(d));kind='rat'
   elif line.startswith('BOOL|'):_,key,b=line.split('|');assert b in ['true','false'];value=b=='true';kind='bool'
   else:continue
   if key in actual:raise ValueError('Repeated output '+key)
   actual[key]=value;kinds[key]=kind
  if set(actual)!={x['id'] for x in outputs}:raise ValueError('Output coverage mismatch')
  for x in outputs:
   if kinds[x['id']]!=x['type']:raise ValueError('Executable output type mismatch '+x['id'])
   expected=F(x['expected']['numerator'],x['expected']['denominator']) if x['type']=='rat' else x['expected']
   if actual[x['id']]!=expected:raise ValueError('Exact execution mismatch '+x['id'])
  return actual
 def reject(self,key,code,file,diagnostic,arithmetic=False):
  file.write_text(code);p,text=self.run(['lake','env','lean',str(file)],'reject_'+key,False)
  if not p.returncode or diagnostic not in text.lower() or any(s in text.lower() for s in ['unknown identifier','unknown module','no such file']):raise ValueError('Unexpected rejection reason '+key+': '+text[-1800:])
  if arithmetic and '⊢ False' not in text:raise ValueError('Arithmetic rejection lacks False goal '+key)
  return {'case':key,'rejected':True,'diagnostic':diagnostic}

def compare_outputs(outputs,actual,reference,absolute,relative):
 if set(actual)!=set(reference):raise ValueError('Reference output coverage mismatch')
 comparisons=[]
 for x in outputs:
  k=x['id'];v=reference[k]
  if x['type']=='bool':error=0 if actual[k]==v else 1;agrees=actual[k]==v
  else:error=abs(float(actual[k])-v);agrees=error<=absolute+relative*abs(v)
  comparisons.append({'id':k,'type':x['type'],'basis':x.get('basis'),'lean':str(actual[k]),'reference':v,'absolute_error':error,'agrees':bool(agrees)})
 return comparisons
