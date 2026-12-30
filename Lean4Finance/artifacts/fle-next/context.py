from audit import *
def examine():
 tree=read(MA/'tree.json')
 contexts=[]
 for x in tree['tree']:
    p=x['path']
    if '/maotai-valuation-long/' not in p or x['type']!='blob':continue
    if ('/environment/' in p and ('_组内/' in p or '贵州茅台' in p or '五粮液_000858' in p) and p.endswith('.md') and not any(w in p for w in ['新闻_','新闻摘编','券商观点'])) or p.endswith(('/q1/instruction.md','/q2/instruction.md')):
        contexts.append(dict(key='ctx_'+p.split('/')[-2]+'_'+p.split('/')[-1],path=p,blob=x['sha'],url='https://raw.githubusercontent.com/MiniMax-AI/Finance-Last-Exam/'+tree['sha']+'/'+urllib.parse.quote(p)))
 def download(x):
    p=S/x['key']
    if not p.exists():
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','40',x['url'],'-o',str(p)],check=True)
    b=p.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['blob']
    return dict(x,sha256=sha(p))
 with concurrent.futures.ThreadPoolExecutor(5) as pool:reg=list(pool.map(download,contexts))
 assert len(set(i['key'] for i in reg))==len(reg)
 seal(R/'contexts.json',reg)
 hits=[]
 for x in reg:
    for i,l in enumerate((S/x['key']).read_text().splitlines()):
        if any(w in l for w in ['股本','股数','净现金','DCF','市盈率','股权价值','终值','自由现金流','旧版','复合增速','差错','重述','更新后']):
            hits.append(dict(key=x['key'],line=i+1,excerpt=l))
            print(x['key'][-22:],i+1,l[:145])
 save(R/'context-matches.json',hits)
 print('context sources',len(reg))
