from audit import *
from prompts import model
def segmentation(k):
 parts=[];current=[];size=0
 for i,(p,b,t) in enumerate(doc(k)['blocks']):
    if size>105000 and (p!=last or size>132000):parts.append(current);current=[];size=0
    last=p;current.append(i);size+=len(t)+len(str(p))+10
 if current:parts.append(current)
 return parts
def makeparts(k):
 parts=segmentation(k);d=doc(k)['blocks']
 for j,ids in enumerate(parts):
    emit(k,'read'+str(j),guide+"""This is part of a large source. Identify material evidence and dependency chains to retain for the final pass covering the entire report. For spreadsheet input use source cell/label, formula, precedent and output rows, keep actual numeric assumptions. Exclude unrelated peer datasets and templates but document scope. Never assume a cached output correct. Return ONLY compact JSON {"ids":[essential integer source IDs for the financial model including headers and numeric cells],"content":"concise coverage and caveats in this portion"}.\n"""+'\n'.join(f'{i}|{d[i][0]}|{d[i][2]}' for i in ids))
 print('parts',len(parts))
def join(k,write_design=True):
 d=doc(k)['blocks'];use=set();notes=[];index=[]
 for j,ids in enumerate(segmentation(k)):
    r=result(k,'read'+str(j));chosen=set(r['ids'])&set(ids);use.update(chosen)
    index.append([ids[0],ids[-1],sorted(chosen),r['content']]);notes.append(r['content'])
 seal(D/k/'sections.json',index)
 s='\n'.join(f'{i}|{d[i][0]}|{d[i][2]}' for i in sorted(use))
 s+='\nSection notes (not primary sources): '+js(notes)
 if len(s)>285000:raise ValueError('材料超出归并上下文，需要拆分模型')
 seal(D/k/'scope.txt',s)
 if write_design:emit(k,'design',guide+model+'For Excel, distinguish address, cells, formulas, and cached output (cache). Use the actual values printed in the original token as units, including ratio for fractional rates.\n'+s)
 print('combined',len(use),len(s))
def scope(k):
 p=D/k/'scope.txt'
 return p.read_text() if p.exists() else source(k)
