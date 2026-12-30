#!/usr/bin/env python3
"""FinLean plugin client, Python 3.9+; profile and SSH identity are user-owned."""
import argparse,base64,datetime,fcntl,hashlib,json,os,re,secrets,shutil,subprocess,sys,tempfile,time
from fractions import Fraction as F
from pathlib import Path

VERSION='1.6.0'
PROTOCOL='1.0.0'
HOME=Path(__file__).resolve().parent
CFG=Path.home()/'.config'/'finlean'
LIMIT=24*1024**2
FILES=('contract.json','Probe.lean','check.log','receipt.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def check(v,m):
    if not v:raise ValueError(m)
def write(path,blob):
    if not isinstance(blob,bytes):blob=(json.dumps(blob,ensure_ascii=False,indent=2)+'\n').encode()
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(blob);f.flush();os.fsync(f.fileno())
    os.replace(f.name,path)
def load(p):return json.loads(p.read_text())
def b64(b):return base64.b64encode(b).decode()
def config():
    profile=CFG/'config.json'
    check(profile.is_file(),'请先运行安装包中的 install.py configure，配置 NAS 验证端。')
    check(not profile.stat().st_mode&0o022,'连接配置不应允许其他用户写入')
    cfg=load(profile)
    check(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}',cfg['alias']),'无效 SSH 别名')
    for k in ['project','env']:
        check(re.fullmatch(r'/[a-zA-Z0-9_/-]+',cfg[k]),'无效远程路径')
    return cfg

def rpc(req,planned=False):
    cfg=config();ssh=shutil.which('ssh')
    check(ssh,'找不到 SSH')
    cmd=[ssh,'-T','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=10','-oForwardAgent=no','-oClearAllForwardings=yes','-oServerAliveInterval=15','-oServerAliveCountMax=2']
    if cfg.get('private_config'):
        cmd+=['-F',str(CFG/'ssh_config')]
    cmd+=[cfg['alias'],'cd '+cfg['project']+' && source '+cfg['env']+'/env.sh && exec '+cfg['env']+'/pipeline-venv/bin/python -m research_pipeline.finlean_worker']
    if planned:cmd[-1]=cmd[-1].replace('research_pipeline.finlean_worker','research_pipeline.plan_worker')
    p=subprocess.run(cmd,input=json.dumps(dict(req,version=PROTOCOL)).encode(),capture_output=True,timeout=100)
    if p.returncode:raise ConnectionError('SSH 或 NAS 执行端不可用，请运行 finlean doctor --json。')
    try:r=json.loads(p.stdout)
    except Exception:raise ConnectionError('验证端未返回有效 JSON')
    if r.get('status')=='tool_error' and not r.get('id'):raise RuntimeError(r.get('error','验证端异常'))
    check(r.get('version')==PROTOCOL,'客户端与验证端版本不匹配')
    return r

def render(job,record,raw,doc,lean):
    template=(HOME/'audit.html').read_text()
    payload=dict(run=job['id'],contract=record['contract'],doc=doc,lean=lean,asof=job['asof'],pdf=b64(raw))
    for key,file in [('pdfjs','pdf.min.mjs'),('worker','pdf.worker.min.mjs'),('license','LICENSE')]:
        payload[key]=b64((HOME/'pdfjs'/file).read_bytes())
    text=template.replace('__BUNDLE__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
    return text.encode()

def materialize(folder,job,reply,raw,verify):
    files={k:reply['files'][k].encode() for k in FILES}
    for k,b in files.items():
        check(sha(b)==reply['hashes'][k],'远程文件摘要不匹配')
        if verify:check((folder/k).read_bytes()==b,'本地文件与服务器不符 '+k)
    record=json.loads(files['receipt.json']);spec=json.loads(files['contract.json']);doc=spec['doc']
    check(doc['source']==job['source']==record['source']==sha(raw),'PDF 摘要不匹配')
    check(record['status']=='verified' and set(spec['obligations'])==set(record['axioms']),'未完成的证明')
    check(all(set(ax)<={'Classical.choice','propext','Quot.sound'} for ax in record['axioms'].values()),'公理检查失败')
    for k,h in zip(FILES,('contract','lean','log')):check(sha(files[k])==record[h],'回执摘要不匹配')
    html=render(job,record,raw,doc,files['Probe.lean'].decode())
    if verify:
        check((folder/'audit.html').read_bytes()==html,'HTML 与当前验证回执不一致，可用 resume 重新生成。')
    else:
        for k,b in files.items():write(folder/k,b)
        write(folder/'audit.html',html)
    summary=dict(status='verified',run_id=job['id'],version=VERSION,source=job['source'],contract=record['contract'],
       lean=record['lean'],engine=reply['engine'],report=str(folder/'audit.html'),proofs=len(record['axioms']),
       financial_checks=len(doc['checks']),conflicts=sum(v['query']=='minimal_conflict' for v in doc['checks']),
       quote_after_header=doc['quoteDate']>doc['title'],quote_date=doc['quoteDate'],report_date=doc['title'],
       as_of=job['asof'],eligible_by_dates=job['asof']>=max(doc['title'],doc['quoteDate']) if job['asof'] else None,
       scope='table identities, 12-month BUY arithmetic and date order only',whole_report_verified=False)
    q,t=[F(doc['anchors'][k][1]['text']) for k in ['spot','target']]
    gates={}
    for cap,h in doc['policy'].items():
        gap=q*(1+F(h)/100)-t
        gates[cap]=dict(nonnegative_dividend_suffices=gap<0,dividend_strictly_above_usd=str(gap))
    if summary['eligible_by_dates'] is not False:summary['buy_given_target']=gates
    summary['html_sha256']=sha(html)
    if verify:
        check(load(folder/'summary.json')==summary,'摘要与核验结果不一致')
    else:
        write(folder/'summary.json',summary)
        write(folder/'run.json',dict(job,status='verified',hashes=reply['hashes']))
    return summary

def report(a):
    out=Path(a.out).expanduser().resolve()
    if a.command=='audit':
        src=Path(a.pdf).expanduser().resolve(strict=True)
        check(src.is_file() and 0<src.stat().st_size<=LIMIT,'须提供不超过 24 MiB 的 PDF 文件')
        raw=src.read_bytes()
        check(raw.startswith(b'%PDF-'),'文件没有 PDF 标头')
        folder=out/sha(raw)
        folder.mkdir(parents=True,mode=0o700,exist_ok=True)
    else:
        check(re.fullmatch('[a-f0-9]{32}',a.run_id),'无效运行编号')
        matches=[p.parent for p in out.glob('*/run.json') if not p.parent.is_symlink() and
                 re.fullmatch('[a-f0-9]{64}',p.parent.name) and load(p).get('id')==a.run_id]
        check(len(matches)==1,'在指定 --out 中没有找到唯一的运行记录')
        folder=matches[0];raw=(folder/'source.pdf').read_bytes()
    check(not folder.is_symlink() and sha(raw)==folder.name,'工作目录或原始文件不匹配')
    marker=folder/'run.json'
    with (folder/'client.lock').open('a+') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        if marker.exists():
            job=load(marker)
            check(job['source']==sha(raw),'原始文件已变化')
            if a.command=='audit':
                check(job['asof']==a.as_of,'此输出目录已使用不同的截止日，请另选 --out')
            if job['status']=='verified':
                check((folder/'source.pdf').read_bytes()==raw,'本地原件不一致')
        else:
            check(a.command=='audit','缺少运行记录')
            check(not any(x.name!='client.lock' for x in folder.iterdir()),'拒绝覆盖已有文件')
            job=dict(id=secrets.token_hex(16),source=folder.name,asof=a.as_of,status='pending')
            write(folder/'source.pdf',raw);write(marker,job)
    meta=dict(run_id=job['id'],source=job['source'],out=str(out))
    req=dict(id=job['id'],source=job['source'],op='status')
    try:
        until=time.monotonic()+a.wait
        while True:
            response=rpc(req)
            check(response['id']==job['id'] and response['source']==job['source'],'响应和任务不符')
            status=response['status']
            if status=='not_found' and req['op']=='status' and job['status']=='pending' and a.command in ['audit','resume']:
                req.update(op='audit',pdf=b64(raw));continue
            if status=='verified':
                return materialize(folder,job,response,raw,a.command=='verify')
            if status in ['tool_error','review','not_found']:
                result=dict(meta,status=status,error=response.get('error','服务器没有该记录'))
                write(folder/'diagnostic.json',result);return result
            check(status=='running','未识别的运行状态')
            if time.monotonic()>=until:return dict(meta,status='running')
            req=dict(id=job['id'],source=job['source'],op='status')
            time.sleep(2)
    except (ConnectionError,subprocess.TimeoutExpired) as ex:
        return dict(meta,status='interrupted',error='SSH 连接中断，可凭同一编号恢复')

def dynamic(a):
    planned=bool(a.plan) if a.command=='compile' else not a.legacy
    def valid(k):check(re.fullmatch('[a-f0-9]{64}',k),'Invalid digest');return k
    def digest(x):return sha(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
    root=Path(a.out).expanduser().resolve()
    if a.command=='read':
        raw=Path(a.source).expanduser().read_bytes()
        check(len(raw)<=LIMIT,'Document too large')
        h=sha(raw);folder=root/h
        reply=rpc(dict(op='read',source=h,raw=b64(raw)),planned)
        check(reply['source']==h,'Input changed')
        expected={'document.json','input.txt'}
    else:
        if a.command=='compile':
            h=valid(a.source)
            document=load(root/h/'document.json')
            candidate=Path(a.plan or a.claims).expanduser().read_text()
            reply=rpc(dict(op='compile',source=h,document=digest(document),candidate=candidate,cutoff=a.as_of),planned)
        else:
            reply=rpc(dict(op='compare',runs=list(map(valid,a.runs)),cutoff=a.as_of),planned)
        folder=root/valid(reply['run'])
        expected={'receipt.json','programs.json','Replay.lean','check.log','obligations.json','joint.json'}
    files=reply.pop('files')
    check(set(files)==expected and all(sha(t.encode())==reply['hashes'][k] for k,t in files.items()),'Bad remote files')
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    if a.command=='read':
        d=json.loads(files['document.json']);check(d['source']==h and digest(d)==reply['document'],'Bad document digest')
    else:
        receipt=json.loads(files['receipt.json']);spec=json.loads(files['obligations.json'])
        check(receipt['spec']==digest(spec) and receipt['lean']==reply['hashes']['Replay.lean'] and receipt['log']==reply['hashes']['check.log'],'Receipt mismatch')
        check(set(spec['goals'])==set(receipt['axioms']) and all(set(v)<={'propext','Classical.choice','Quot.sound'} for v in receipt['axioms'].values()),'Unverified proofs')
        programs=json.loads(files['programs.json']);joint=json.loads(files['joint.json'])
        check({f['source']:f['fingerprint'] for f in programs}==spec['inputs'] and joint['relations']==spec['bridges'],'Input mismatch')
        if a.command=='compile':
            check(len(programs)==1 and programs[0]['source']==h and programs[0]['document']==digest(document),'Source mismatch')
            write(folder/('plan.json' if planned else 'claims.txt'),candidate.encode())
        docs={f['source']:load(root/valid(f['source'])/'document.json') for f in programs}
        for f in programs:
            check(digest(docs[f['source']])==f['document'],'Local source changed')
            check(digest({k:v for k,v in f.items() if k not in ('host','pending','fingerprint')})==f['fingerprint'],'Program fingerprint')
        payload=dict(programs=programs,joint=joint,docs=docs,proofs=spec['goals'],lean=files['Replay.lean'])
        files['audit.html']=(HOME/'dynamic.html').read_text().replace('__DATA__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
    for k,v in files.items():write(folder/k,v.encode())
    reply.pop('hashes')
    reply['protocol']=reply['version'];reply['version']=VERSION
    reply['out']=str(folder)
    if a.command=='read':reply['packet']=str(folder/'input.txt')
    else:reply['report']=str(folder/'audit.html')
    return reply

def main():
    os.umask(0o077)
    if sys.argv[1:2]==['audit'] and '--legacy' in sys.argv:
        sys.argv.remove('--legacy')
    elif sys.argv[1:2] in (['global'],['audit'],['library']):
        config_file=CFG/'global.json'
        if not config_file.exists():sys.exit('未配置本机全局审计目录。请安装 1.6 工作台。')
        opts=json.loads(config_file.read_text())
        runner=str(Path(opts['cli']).with_name('library.py')) if sys.argv[1]=='library' else opts['cli']
        os.execv(opts['python'],[opts['python'],runner,*sys.argv[2:]])
    ap=argparse.ArgumentParser(prog='finlean',epilog='finlean library [stats|list|search|show|build|add|extend] · finlean global FILE [--lean PATH | --dsl] [--stdlib]  原生 Lean 默认。audit --legacy 可运行旧版命令')
    ap.add_argument('--version',action='version',version=VERSION)
    subs=ap.add_subparsers(dest='command',required=True)
    for name in ['doctor','audit','resume','status','verify']:
        p=subs.add_parser(name);p.add_argument('--json',action='store_true')
        if name=='doctor':continue
        if name=='audit':
            p.add_argument('pdf')
            p.add_argument('--as-of',type=lambda v:datetime.date.fromisoformat(v).isoformat())
        else:p.add_argument('run_id')
        p.add_argument('--out',default='finlean-runs')
        p.add_argument('--wait',type=int,default=0 if name=='status' else 300)
        p.add_argument('--receipt-only',action='store_true',help='只给宿主返回状态、摘要与文件路径')
    for name in ['read','compile','compare']:
        p=subs.add_parser(name);p.add_argument('--json',action='store_true');p.add_argument('--out',default='finlean-runs')
        if name=='compare':p.add_argument('runs',nargs='+')
        else:p.add_argument('source')
        if name=='compile':
            mode=p.add_mutually_exclusive_group(required=True)
            mode.add_argument('--plan');mode.add_argument('--claims')
        else:p.add_argument('--legacy',action='store_true')
        if name!='read':p.add_argument('--as-of',type=lambda x:datetime.date.fromisoformat(x).isoformat())
    import runpy
    sealed=runpy.run_path(str(HOME/'sealed.py'))
    sealed['add_cli'](subs)
    a=ap.parse_args()
    try:
        if a.command in ('design','freeze','revise','prove','frozen-status','render'):
            result=sealed['execute'](a,config())
            result['version']=VERSION
        elif a.command in ['read','compile','compare']:result=dynamic(a)
        elif a.command=='doctor':
            result=rpc(dict(op='doctor'))
            result['protocol']=result['version']
            result.update(version=VERSION,alias=config()['alias'],pdf_assets=all((HOME/'pdfjs'/k).is_file() for k in ['pdf.min.mjs','pdf.worker.min.mjs','LICENSE']))
            check(result['pdf_assets'] and (HOME/'audit.html').is_file(),'缺少渲染资源')
        else:
            check(0<=a.wait<=1800,'--wait 应在 0 到 1800 之间')
            result=report(a)
            if a.receipt_only:result={k:v for k,v in result.items() if k in ('run_id','status','report','source','contract','out','error')}
    except Exception as ex:
        result=dict(status='tool_error',error=str(ex)[:270])
    print(json.dumps(result,ensure_ascii=False,indent=None if a.json else 2))
    return {'open':0,'proved':0,'counterexample':0,'inconsistent':2,'witness_invalid':2,'compiled':0,'read':0,'ready':0,'verified':0,'running':0,'review':2,'interrupted':3}.get(result['status'],1)

if __name__=='__main__':sys.exit(main())
