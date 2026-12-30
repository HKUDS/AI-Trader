from audit import *
import pymupdf as pdf
from openpyxl import load_workbook
from decimal import Decimal as N,getcontext
from fractions import Fraction as F
from solve import symbolic,Z
out=BASE/'review12';out.mkdir(exist_ok=True)
keys=[next(D.glob("uaa*")).name,'pairbirling','pairzacks','excel']
log=[]; rec=lambda *a:log.append(" ".join(map(str,a)))
getcontext().prec=42
for i,k in enumerate(keys):
 r=read(D/k/'final.json');f=file(k)
 assert sha(f)==r['input']['source'] and read(BASE/'verified.json')['cases'][k]['sha']==sha(D/k/'final.json')
 atoms,*_=symbolic(r['ir'])
 for j,c in enumerate(r['solver']['all'],1):
    cs=c['core'];assert c['minimal']
    def query(sub):
        s=Z.SolverFor("QF_NRA");s.set(timeout=10000);s.add(*[atoms[t] for t in sub]);return str(s.check())
    assert query(cs)=='unsat' and all(query([v for v in cs if v!=t])=='sat' for t in cs)
    rec(k[:11],j,'minimal',len(cs),cs)
 if i<3:
    with pdf.open(f) as d:
        for page in [[1,2],[1,6,7,12],[1,7]][i]:
            d[page-1].get_pixmap(matrix=pdf.Matrix(1.6,1.6)).save(out/f'{i}-{page}.png')
        (out/f'{i}.txt').write_text('\n'.join(p.get_text() for p in d))
    continue
 wb=load_workbook(f,data_only=False);v=load_workbook(f,data_only=True)
 for n,cells in [('Input sheet','B22 B26 B57 B60 B67 B68 B75 B76 B78 B79 B33'),('Valuation output','B3 B10 C2 C3 C4 C5 C6 C7 C8 C9 C23 C24 C25 C26 C27 C28 G30 H30 I30 J30 K30 L30 M30 M2 M6 M25 M26 M27 M28 M59 N28')]:
    for addr in cells.split():rec(n,addr,v[n][addr].value,wb[n][addr].number_format,str(wb[n][addr].value)[:155])
 s=v['Valuation output'];a=lambda c:s[c].value; e=lambda c:N(str(a(c)))
 for addr,calc,exact in [('L30',a('K30')-(a('G30')-a('M30'))/5,e('K30')-(e('G30')-e('M30'))/5),('C9',a('C3')*a('C4')*(1-a('C6'))-a('C8'),e('C3')*e('C4')*(1-e('C6'))-e('C8')),('C28',a('C25')*(1-a('C6'))-a('C27'),e('C25')*(1-e('C6'))-e('C27')),('N28',a('M28')/(a('M30')-a('M2')),e('M28')/(e('M30')-e('M2'))),('N28',a('M28')/(a('L30')-a('M2')),e('M26')*(1-e('M2')/e('M59'))/(e('L30')-e('M2'))),('N28',a('M28')/(a('M30')-a('M2')),e('M26')*(1-e('M2')/e('M59'))/(e('M30')-e('M2')))]:
    rec(addr,'float',calc,'cache',a(addr),'float delta',calc-a(addr),'exact',exact,'decimal delta',exact-e(addr))
 for num in [9,28]:rec('implied tax',num,1-(e('C'+str(num))+e('C'+str(num-1)))/(e('C3')*e('C4') if num==9 else e('C25')))
def ratio(x,y,e1=.5,e2=.5,scale=1):
 rec(x,y,scale*x/y,'interval',scale*(x-e1)/(y+e2),scale*(x+e1)/(y-e2))
ratio(233714,424153,scale=100);ratio(281840,424153,scale=100);ratio(733933,424153,scale=100)
ratio(233714,.55,.5,.0005);ratio(281840,.665,.5,.0005);ratio(733933,1.73,.5,.0005)
rec('fy28',100*(733933/(233714/.55)-1))
for x,y in [(148.52,30.27),(72.06,62.39)]:
 ratio(4433,x,.5,.005);rec('imp cap',x*y,(x-.005)*(y-.005),(x+.005)*(y+.005),'imp shares',x*y/181.77)
ratio(157,38.41,.005,.005);ratio(149.43,36.58,.005,.005)
rec('price equivalent',149.43/36.58*38.41)
(out/'checks.txt').write_text('\n'.join(log));print('rechecked 12',len(log))

