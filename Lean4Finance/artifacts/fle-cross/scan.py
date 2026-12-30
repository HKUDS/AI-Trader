from pathlib import Path
import sys,os
sys.path.insert(0,str(Path('../fle-more').resolve()))
from audit import *
from core import blob
def fetch():
 batch('quarters',lambda p: '/maotai-valuation-long/environment/' in p and '600519_贵州茅台_' in p and '定期报告/' in p and p.endswith('.pdf') and '年年度报告' not in p)
 for p in S.glob('*报告*.pdf'):dump(p)
def load():
 prev=Path('../fle-more/results')
 return sorted(list(R.glob('*报告*.pdf.txt'))+list(prev.glob('600519_贵州茅台*年年度报告*.pdf.txt')))
def data():
 for p in load():
    year=re.search(r'_(20\d\d)年',p.name)[1]
    t=p.read_text()
    if '年年度' in p.name:print(year,re.findall(r'(?:营业收入|营业总收入|归属于上市公司股东的净利润|归属于上市公司股东的\\n净利润)\s+[\d,.]+\s+[\d,.]+\s+[\d,.]+\s+[\d,.]+',t)[:2])
    else:print(p.name.split('茅台_')[-1][:10],[l[:99] for l in t.splitlines() if re.match('^(?:一、营业总收入|其中：营业收入|税金及附加|其中：营业成本)',l.strip())][:4])
if __name__=='__main__':fetch();data()
