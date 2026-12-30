import sys
sys.path.insert(0,'.')
import library as L
L.catalog()
d,_=L.get()
print('search',[(r['module'],r['name']) for r in L.search(d,'年化 CAGR',4)])
print('dupes',len(d['entries'])-len(set(a['name'] for a in d['entries'])))
