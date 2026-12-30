from bridge import *
import csv,html,zipfile
def csvout(n,rows):
 with open(n+'.csv','w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f).writerows(rows)
def prepare():
 bridge()
 spec=read(R/'freeze.json');receipt=read('verified.json')
 assert all(sha(Path(k))==v for k,v in spec['hashes'].items())
 assert receipt['source']==sha(R/'freeze.json') and sha(Path('Vintage.lean'))==receipt['lean'] and sha(Path('Vintage.log'))==receipt['log']
 assert Path('Vintage.log').read_text().endswith('exit 0\n') and len(receipt['theorems'])==82 and len(spec['items'])==82
 assert not read(R/'reconcile.json')
 ext=read(ALT/'external.json');by={d['n']:d for d in ext}
 docs=read(R/'reports.json')
 for x in docs:
    y=by[x['n']]
    x['official']=y['url'];x['same']=x['day']==y['day'];x['sameBytes']=x['sha']==y['sha']
    assert y['same']
    if x['n'].startswith('600809_山西汾酒_2024年年'):
        print('FEN exact bytes?',x['sameBytes'])
 index={x['n']:x for x in docs}
 cells=read(R/'export.json')
 bs=read(R/'books.json');lookup={x['file']:x['link'] for x in bs}
 hist=read(R/'history.json')
 assert len(hist)==870
 assert all(x['page']>0 for x in hist)
 alt=read(ALT/'direct-check.json')
 tags=sorted((x['id'],x['title'],x['year'],x['period'],D(x['later'])) for x in alt['changes'])
 full=sorted((by[x['file']]['announcementId'],x['key'],int(x['period'][:4]),x['period'][4:],D(x['amt'])) for x in hist if x['tag'] in ('调整后','更正后') and x['delta']!=None and D(x['delta'])!=0)
 assert tags==full and len(tags)==45
 assert len(alt['qflags'])==1 and alt['qflags'][0][0]=='I8'
 assert len(cells)==2910 and len(bs)==13 and sum(x['early'] for x in cells)==90
 assert sum(x['dateMismatch'] for x in cells)==1
 assert len(set((x['co'],x['period'],x['key']) for x in hist if x['delta'] and D(x['delta'])))==39
 for x in alt['changes']:
    if 'address' not in x:continue
    match=[c for c in cells if c['file'].startswith(x['code']) and c['file'].endswith('20260930.xlsx') and c['period']==str(x['year'])+x['period'] and c['cell']==x['address'] and c['key']==x['title']]
    assert len(match)==1 and D(match[0]['amount'])==D(x['amount']),x
 fen=read(ALT/'fen.json')
 assert D(fen['assets'])==sum(D(fen[k]) for k in ['liabilities','minority','equity'])
 assert D('21320842517.33')+D('131016.89')==D(fen['equity'])
 assert all(len(z)==5 for z in fen['positions'].values())
 assert len(read(R/'sensitivity.json'))==288 and sum(not z['direct'] for z in read(R/'sensitivity.json'))==13
 receipts=[]
 for folder,pr,labels in [(Path('../fleLogs'),'vintage',['collect','mscan2','stmt2','exports','ext','lean']), (ALT,'local',['ann','dl','account','walk','tie','dates2'])]:
    for tag in labels:
        z=[json.loads(t) for t in (folder/(pr+tag+'.jsonl')).read_text().splitlines()]
        ok=[]
        for r in z:
            if r['type']=='assistant':
                for b in r['message']['content']:
                    if b.get('type')=='tool_use' and b['name']=='Bash' and re.fullmatch(r'[^ ]*python3 [a-z0-9]+\.py',b['input']['command']):
                        if any(t.get('tool_use_id')==b['id'] and not t.get('is_error') and 'Traceback (' not in str(t.get('content')) for v in z if v['type']=='user' for t in v['message']['content']):
                            ok.append(dict(stage=tag,session=hashlib.sha256(r['session_id'].encode()).hexdigest(),model=r['message']['model']))
        assert ok,tag
        receipts.extend(ok)
 save(R/'receipts.json',receipts)
 csvout('documents',[['公司','题包文件名','报告期','题包文件日期','公告目录日期','字节一致','原始数据室','巨潮原件','FLE SHA256','巨潮 SHA256']]+[[d['company'],d['n'],d['period'],d['day'],by[d['n']]['day'],d['sameBytes'],d['url'],d['official'],d['sha'],by[d['n']]['sha']] for d in docs])
 csvout('history',[['公司','期间','科目','版本','金额（元）','初报（元）','相差（元）','公告日期','引用报告','页','巨潮原件','FLE 原件']]+[[x['co'],x['period'],x['key'],x['tag'],x['amt'],x['original'],x['delta'],x['pub'],x['file'],x['page'],by[x['file']]['url']+'#page='+str(x['page']),index[x['file']]['url']] for x in hist])
 csvout('exports',[['公司','期间','指标','文件','工作表','地址','原值','乘数','换算为元或股','首报','候选对照值','按直接舍入','导出日','文件内公告日','题包内首报日','导出早于首报','公告与版本待复核','原件','配对记录（日期,金额,类型,文件,页）']]+[[x['co'],x['period'],x['key'],x['file'],x['sheet'],x['cell'],x['display'],x['factor'],x['amount'],x['before'],'/'.join(x['versions']),x['kind'],x['cutoff'],x['ann'],x['firstday'],x['early'],x['dateMismatch'],lookup[x['file']],json.dumps(x['evidence'],ensure_ascii=False)] for x in cells])
 rows=[dict(c=x['co'],p=x['period'],k=x['key'],t=x['tag'],v=x['amt'],o=x['original'],d=x['delta'],date=x['pub'],url=by[x['file']]['url']+'#page='+str(x['page']),name=x['file'],page=x['page']) for x in hist]
 changes=[x for x in cells if x['versions'] or x['early'] or x['kind']=='原值超界']
 small=[]
 for x in changes:
    small.append(dict(c=x['co'],p=x['period'],k=x['key'],a=x['cell'],s=x['sheet'],f=x['file'],v=x['amount'],o=x['before'],adj=x['versions'],t=x['kind'],url=lookup[x['file']],dt=x['cutoff'],ann=x['ann'],early=x['early'],issue=x['dateMismatch'],wide=x.get('wideOriginal',None)))
 save(R/'external.json',ext)
 save(R/'fen.json',fen)
 save(R/'checks.json',alt)
 save(R/'occurrences.json',read(ALT/'dates.json'))
 save(R/'official.json',read(ALT/'official.json'))
 d=dict(rows=rows,excel=small,docs=docs,books=bs,counts=Counter(x['kind'] for x in cells),receipt=receipt)
 Path('index.html').write_text(Path('template.html').read_text().replace('__DATA__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')))
 print('reconciled',len(rows),len(alt['changes']),len(small),'across',len(docs),'docs',len(receipts),'verified sessions')
if __name__=='__main__':prepare()

