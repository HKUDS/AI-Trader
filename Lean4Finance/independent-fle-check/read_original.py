import urllib.parse,subprocess,zipfile,glob
from xml.etree import ElementTree as E
from decimal import Decimal
from pathlib import Path
p='public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_贵州茅台_财务数据_数据商导出_20260930.xlsx'
url='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/d00e01870df20522841be5210b47d502f4e9642c/'+urllib.parse.quote(p)
subprocess.run(['curl','-fsSL','--retry','2',url,'-o','source.xlsx'],check=True)
z=zipfile.ZipFile('source.xlsx')
s=E.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
print([x.get('name') for x in s])
assert s[0].get('name')=='利润表'
sheet=E.fromstring(z.read('xl/worksheets/sheet1.xml'))
print('hidden rows',[x.attrib['r'] for x in sheet.findall('.//{*}row') if x.get('hidden')=='1'])
cells={x.get('r'):''.join(x.itertext()) for x in sheet.findall('.//{*}c')}
print(cells['A1'])
for i in [3,27,28,29,30,31,32]:
 print(i,*[cells.get(c+str(i)) for c in 'ACDEF'])
for cell in ['D30','D32']:
 x=sheet.find('.//{*}c[@r="'+cell+'"]')
 print(E.tostring(x,encoding='unicode'))
print('D30-D32',(Decimal(cells['D30'])-Decimal(cells['D32']))*1000000)
print('comments/links',[n for n in z.namelist() if 'comment' in n.lower() or 'externalLink' in n])
