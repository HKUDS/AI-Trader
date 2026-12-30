"""Post-seal diagnosis only. Never enter this file into the model, reference or score."""
from ledger import *
from decimal import Decimal as D
def review():
 b=blocks('henry')
 def pct(label,v):
    assert label in b[v-1] and b[v].endswith('%')
    return D(b[v][:-1])
 equity=pct('Cost of Equity',5025);pretax=pct('Pre-Tax',5034);after=pct('After-Tax',5039)
 assert b[5045]=='MV of Equity' and b[5056]=='MV of Total Debt'
 we,wd=[D(b[n][:-1]) for n in (5047,5058)]
 expected=pct('Estimated WACC',5063)
 pre=(equity*we+pretax*wd)/100;post=(equity*we+after*wd)/100
 assert we+wd==100 and pre!=post and pre.quantize(D('0.01'))==post.quantize(D('0.01'))==expected
 assert F(pre)==F(read(O/'henry.json')['math']['goals']['wacc_build']['lhs'])
 sigma=read(O/'sigma.json')['math']['goals']['pegCurrent26']
 assert F(sigma['lhs'])==F(307,6)
 assert '0.51' in sigma['limits']
 io=blocks('iowa');assert '2198.22' in io[1034] and '198.22' in io[15]
 obj=dict(wacc=dict(ids=[5024,5025,5033,5034,5038,5039,5045,5047,5056,5058,5062,5063],pre=str(pre),after=str(post),rounded=str(expected)),peg=dict(expression=sigma['expr'],actual=sigma['lhs'],comment=sigma['limits']),prices=[[n,io[n]] for n in (15,1001,1034)])
 print(obj)
 seal(O/'examples.json',obj)

