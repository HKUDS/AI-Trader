from pypdf import PdfReader
import subprocess,re
for year,path in [('2023','attachDir/2024/05/2024050717014512450.pdf'),('2022','articleFileDir/2023-03/31/555219.pdf'),('2021','articleFileDir/2022-03/31/527022.pdf')]:
 p=year+'.pdf'
 if subprocess.call(['curl','-fsSL','--max-time','18','https://www.moutaichina.com/mtgf/'+path,'-o',p]):continue
 if open(p,'rb').read(4)!=b'%PDF':continue
 pdf=PdfReader(p)
 for n in [5,6]+([107] if year=='2023' else []):
    page=pdf.pages[n-1].extract_text()
    for row in page.splitlines():
        if re.search('52,435|52,460|52,556|52,581|120,958|24,637|解释16号|追溯调整|调整后 调整前',row):print(year,n,row.strip()[:155])
