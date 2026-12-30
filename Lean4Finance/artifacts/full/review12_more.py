from audit import *
import openpyxl,math,decimal
from solve import symbolic,Z
from fractions import Fraction as F
from decimal import Decimal as N
r=read(D/'excel/final.json')
s=openpyxl.load_workbook(file('excel'),data_only=True)
b=openpyxl.load_workbook(file('excel'),data_only=False)
out=[]
def show(*t):out.append(' '.join(map(str,t)))
for a in ['B56','B57','B59','B60','B22']:
 show(a,s['Input sheet'][a].value)
for a in ['B6','C1','C3','A3','A9','A23','A28','A30','L1','M1','M30','M59']:
 show(a,s['Valuation output'][a].value,b['Valuation output'][a].value)
ir=r['ir']
for name,v in ir['vars'].items():
 for obs in v['obs']:
    line=r['input']['blocks'][obs['block']][2]
    addr=line.split(' ')[2] if line.startswith(('Input sheet!','Valuation output!')) else None
    m=re.match(r"(.+?)!([A-Z]+\d+) ",line)
    if not m:continue
    cell=s[m[1]][m[2]]
    if not isinstance(cell.value,(int,float)) or cell.value==0:continue
    val=F(obs['value']);unit=val/F(str(cell.value))
    if unit not in (1,1000,1000000,1000000000):continue
    fmt=cell.number_format
    if '0.00%' in fmt:obs['radius']=str(unit/20000)
    elif '0.00' in fmt:obs['radius']=str(unit/200)
atoms,*_=symbolic(ir)
sets=[c['core'] for c in r['solver']['all']]
for core in sets+[sorted(set().union(*sets))]:
    solver=Z.SolverFor('QF_NRA');solver.set(timeout=12000)
    solver.add(*[atoms[t] for t in core]);res=solver.check();show('with native display precision',len(core),res);assert res==Z.sat
v=lambda x:s['Valuation output'][x].value
for addr,calc in [('C5',v('C3')*v('C4')),('C7',v('C5')-(v('C5')-v('B10'))*v('C6')),('C9',v('C7')-v('C8')),('C26',v('C25')*(1-v('C6'))),('C28',v('C26')-v('C27')),('M26',v('M25')*(1-v('M6'))),('M27',v('M2')/v('M59')*v('M26')),('M28',v('M26')-v('M27')),('N28',v('M28')/(v('M30')-v('M2')))]:
    show(addr,'calc',calc,'cache',v(addr),'gap',calc-v(addr))
    assert round(calc,2)==round(v(addr),2)
shares=[24848,24774,24706,24611]
diluted=sum(shares)/4000
show('4Q diluted bn',diluted,181.77*diluted,4433/181.77)
for t,printed in [(148.52,30.27),(72.06,62.39)]:
 val=181.77*diluted/t;show('per-share check',t,val,printed);assert round(val,2)==printed
show('dbs',[(yr,100*e/sales,100*n/sales) for yr,e,n,sales in [(24,38642,32312,60922),(25,88652,74266,130497),(26,140142,116996,215938),(27,281840,233714,424153),(28,478562,397591,733933)]])
show('dbs gaps',281840/424153*100-66.45,233714-0.55*424153)
show('zacks implied target range',149.425*38.405/36.585,149.435*38.415/36.575)
(BASE/'review12/extra.txt').write_text('\n'.join(out)); print('\n'.join(out))

