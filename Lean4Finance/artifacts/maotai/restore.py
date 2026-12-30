"""Download only registered sources to an empty working copy. Existing files must match their registered SHA-256."""
from pathlib import Path
import json,hashlib,urllib.parse,subprocess,concurrent.futures,tempfile,os
root=Path(__file__).resolve().parent
os.chdir(root)
def read(name):return json.loads(Path(name).read_text())
s=read('evidence/sources.json')
assert s['pin']=='d00e01870df20522841be5210b47d502f4e9642c'
urls={'public/2025.pdf':'https://www.moutaichina.com/mtgf/articleFileDir/2026-04/17/07cf01cc11a14ea18cfadf9ebe2a4eb3.pdf','public/Nvidia2024.xlsx':'https://pages.stern.nyu.edu/~adamodar/pc/blog/Nvidia2024.xlsx'}
for name,item in s['files'].items():
 assert item['path'].startswith('public_tasks/maotai-valuation-long/environment/') and Path(name).name==name and '..' not in item['path']
 urls['source/'+name]='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+s['pin']+'/'+urllib.parse.quote(item['path'])
def get(pair):
 name,h=pair;url=urls[name];f=Path(name);f.parent.mkdir(exist_ok=True)
 if not f.exists():
    with tempfile.NamedTemporaryFile(dir=f.parent) as t:
        subprocess.run(['curl','--proto','=https','--proto-redir','=https','--max-time','120','--retry','2','-fsSL',url,'-o',t.name],check=True)
        assert hashlib.sha256(Path(t.name).read_bytes()).hexdigest()==h,name
        os.link(t.name,f)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h,name
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as p:list(p.map(get,read('replay.json')['inputs'].items()))
 print('Source hashes match')
