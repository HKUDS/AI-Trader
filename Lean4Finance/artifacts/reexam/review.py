from pathlib import Path
import json,hashlib,csv
from fractions import Fraction as F
from openpyxl import load_workbook
M=Path('../maotai')
def verify_moutai():
 paths=list((M/'source').glob('600519*导出*.xlsx'))
 x=[next(p for p in paths if p.name.endswith(s+'.xlsx')) for s in ('20250115','20260430_v2','20260930') if s!='20260930']
 x.append(next(p for p in paths if '财务数据_数据商导出_20260930.xlsx' in p.name))
 for p in x:assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open(M/'replay.json'))['inputs']['source/'+p.name]
 books=[load_workbook(p,read_only=False,data_only=False) for p in x]
 data={}
 for sh in books[0]:
    assert '2024年报列为空' in sh['A1'].value and sh['G3'].value=='2024年报'
    rec=[]
    for c in sh['G'][3:]:
        if c.value is None:continue
        assert c.data_type=='n'
        for b in books[1:]:
            t=b[sh.title]
            assert t['G3'].value==sh['G3'].value and t['A'+str(c.row)].value==sh['A'+str(c.row)].value and t[c.coordinate].value==c.value
        rec.append(c.coordinate)
    data[sh.title]=len(rec)
 print('same labels dates values all 3 exports',data,books[0]['利润表']['G4'].value,flush=True)
 return data
data=verify_moutai()
# Reconcile aggregate cash and weights from the two position snapshots.
root=Path('../fle-data/source')
hashes=json.loads((root.parent/'sources.json').read_text())
def holdings(pattern):
    path,=root.glob(pattern)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==hashes[path.relative_to(root).as_posix()]
    lines=path.read_text(encoding='utf-8-sig').splitlines()
    return {r['标的']:r for r in csv.DictReader(line for line in lines if line and not line.startswith('#'))}
orig=holdings('03*/*.csv')
end=holdings('05_第二*/持*.csv')
# Infer opening shares from opening market values, except for the
# position reported as sold by half and the unchanged dividend holding.
H={name:round(F(row['持仓亿元'])*10**8/F(row['收盘价_0712'])) for name,row in orig.items()}
H['寒武纪']=2*int(end['寒武纪']['持股数'])
H['工业富联']=int(end['工业富联']['持股数'])
stocks0=sum(H[s]*F(v['收盘价_0712']) for s,v in orig.items())
cash0=2*10**9-stocks0
print('opening stocks and cash',float(stocks0),float(cash0))
assert abs(cash0-400000000)<500000
for s in orig:assert abs(H[s]*F(orig[s]['收盘价_0712'])/2000000000-F(orig[s]['占净值']))<F('0.00005')
stocks={s:int(v['持股数'])*F(v['收盘价_0816']) for s,v in end.items()}
stock=sum(stocks.values())
for s in stocks:assert abs(stocks[s]-F(end[s]['持仓亿元'])*10**8)<50000
fii=H['工业富联']*F('.58');finger=H['烽火通信']*F('.128')
assert abs(fii+finger-2660000)<5000
print('dividends',float(fii),float(finger),'stock',float(stock))
out=[]
for include,amt in [(True,433000000),(False,433000000),(False,433450000)]:
 fees=amt*F('.0008')
 assert abs(fees-350000)<5000 and abs(amt-433000000)<500000
 cash=cash0+amt-fees+fii+finger*include-650000000
 nav=stock+cash
 bad=[s for s in stocks if abs(stocks[s]/nav-F(end[s]['占净值']))>=F('0.00005')]
 print('includes Fiber as incremental',include,'gross',amt,'cash',float(cash),'nav',float(nav),'weight exceptions',bad,flush=True)
 assert abs(nav-1296000000)<500000 and abs(cash-185000000)<500000 and abs(stock-1111000000)<500000
 if bad:continue
 out.append(dict(incrementalFiber=include,gross=amt,fee=float(fees),opening=float(cash0),closing=float(cash),nav=float(nav),
                 dividendShares={name:H[name] for name in ('工业富联','烽火通信')}))
assert len(out)==2
ratio=(184500000-100000000-2665000)/1196500000
assert ratio>0.05 and 1111500000/1195500000<0.95
assert stock+185500000-100000000<1295500000
print('conditional rounded cash floor, upper stock ratio',ratio,1111500000/1195500000)
json.dump(dict(cases=out,excel=data),open('review.json','w'),ensure_ascii=False,indent=2)
import render
