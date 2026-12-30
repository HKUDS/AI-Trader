"""Open transport controls. No H1 or R1 inputs are read here."""
from fractions import Fraction as F
from pathlib import Path
from . import candidate_v2 as candidate
from ..store import PROJECT,write_json
from ..november_global import sha

def controls():
    rows=[];want={}
    def add(x,v):
        k=f'{len(rows):020x}';rows.append(dict(x,id=k))
        if v is not None:want[k]=v
    for p in ['1/3','7/12','0.000000000000000001','0.333333333333333333','0.666666666666666666666','0.8125000000000000001','1','0']:
        # Zero incremental volume, 48 current earnings and 24 prior with one share and 2x.
        tt=96-48*F(p)
        answer=f'100/1,48/1,38/1,{tt.numerator}/{tt.denominator},U'
        add(dict(op='PE',ops=[100,48,0,0,1,1,1,0,0,0,0,0],cash=[0,10],asOf=1,cut=1,route=[24,p,1,2],rule=None),answer)
    add(dict(op='growth',**{'from':'2','to':'1'+'0'*50}),None)
    add(dict(op='growth',**{'from':0,'to':10}),'U')
    add(dict(op='growth',**{'from':50,'to':60}),'20/1')
    add(dict(op='judge',target=110,rule=[100,0,10,None]),'R')
    add(dict(op='judge',target=110,rule=None),'U')
    add(dict(op='evidence',tree=['&',0,1],states=['R','U']),'R')
    return rows,want

if __name__=='__main__':
    rows,want=controls()
    got=candidate.run(rows)
    if want!=got:raise ValueError('Open controls failed')
    write_json(PROJECT/'corpus/nvidia/verification/transport_v2.json',dict(version='open-v2',
      candidate=sha(Path(candidate.__file__)),driver=sha(Path(__file__)),items=len(rows),correct=len(rows),
      refused=len(rows)-len(got),blind=False))
    print('Open controls',len(rows))

