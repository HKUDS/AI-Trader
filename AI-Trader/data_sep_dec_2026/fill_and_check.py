import json, sys, glob, collections, shutil, runpy
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
H=Path(__file__).resolve().parent; NY=ZoneInfo("America/New_York"); K="Time Series (60min)"
def direct(s):
    a=int(datetime(2026,8,28,tzinfo=NY).timestamp()); b=int(datetime(2026,12,29,tzinfo=NY).timestamp())
    r=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}",params=dict(period1=a,period2=b,interval="60m"),headers={"User-Agent":"Mozilla/5.0"},timeout=15)
    x=r.json()["chart"]["result"][0]; q=x["indicators"]["quote"][0]; out={}
    for i,t in enumerate(x["timestamp"]):
        v=[q[k][i] for k in("open","high","low","close","volume")]
        if v[0] is None or v[3] is None: continue
        out[datetime.fromtimestamp(t,NY).strftime("%Y-%m-%d %H:%M:%S")]=dict(zip(("1. open","2. high","3. low","4. close"),(f"{p:.4f}" for p in v[:4])))|{"5. volume":str(int(v[4] or 0))}
    return out
ref=json.loads((H/"daily_prices_AAPL.json").read_text()); grid=set(ref[K])
ctl=direct("AAPL")
# Endpoint also returns closing-quote stamps (half-day 13:00, latest quote); these are not bars.
print("ignored non-bar stamps:",sorted(set(ctl)-grid))
bad=[t for t in grid if t not in ctl or any(abs(float(ctl[t][k])-float(ref[K][t][k]))>.001 for k in("1. open","4. close"))]
print("AAPL control mismatches:",len(bad),"of",len(grid)); assert not bad
for s in("NVDA","MSFT"):
    ts={t:v for t,v in direct(s).items() if t in grid}; d={"Meta Data":dict(ref["Meta Data"],**{"2. Symbol":s,"3. Last Refreshed":max(ts)}),K:ts}
    (H/f"daily_prices_{s}.json").write_text(json.dumps(d,indent=4)); print(s,len(ts),min(ts),max(ts))
for f in sorted(H.glob("daily_prices_*.json")):
    d=json.loads(f.read_text()); s=d[K]; extra=sorted(set(s)-grid); miss=sorted(grid-set(s))
    if extra:
        print(f.stem,"removing off-schedule bars",extra); [s.pop(t) for t in extra]; f.write_text(json.dumps(d,indent=4))
    if miss: print(f.stem,"missing",len(miss),miss[:2],miss[-1])
    p=[float(s[t]["4. close"]) for t in sorted(s)]
    j=[(t,round(b/a,2)) for a,b,t in zip(p,p[1:],sorted(s)[1:]) if not .75<b/a<1.33]
    if j or min(p)<=0: print(f.stem,"big jumps",j[:4])
shutil.copy(H.parent/"data"/"merge_jsonl.py",H/"merge_jsonl.py"); runpy.run_path(str(H/"merge_jsonl.py"))
ts=set();n=0
for l in open(H/"merged.jsonl",encoding="utf-8"):
    d=json.loads(l);n+=1;ts|=set(d[K])
w=[t for t in ts if t>="2026-09-01"]
print("merged symbols",n,"bars from 1 Sep",len(w),min(w),max(w),"days",len({t[:10] for t in w}))
print("bars/day",collections.Counter(collections.Counter(t[:10] for t in w).values()))
