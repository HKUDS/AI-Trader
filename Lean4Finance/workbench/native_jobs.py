"""Native audits do not share report caches or upload queues with the optional DSL."""
import json,os,re,threading,time,tempfile,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent/'artifacts/full'
D=ROOT/'cases'
jobs={};guard=threading.Lock()
def read(p):return json.loads(p.read_text())
def active():
 path=ROOT/'library/active.json'
 if not path.exists():return None
 version=read(path)['key']
 if not re.fullmatch('[0-9a-f]{64}',version):raise ValueError('version')
 return version
def items():
 result=[]
 for done in sorted(D.glob('n*/delivery.json'),key=lambda p:p.stat().st_mtime,reverse=True):
    d=done.parent
    try:
        r=read(d/'native.json')
        if r['engine']!='native' or r['key']!=d.name:continue
        lines=[x[2] for x in r['input']['blocks'][:24]]
        title=next((s for s in lines if re.search(r'NVIDIA|NVDA',s,re.I)),lines[0])
        src=r['source']
        for catalog in [ROOT/'urls.json', ROOT.parent/'e4/sources/urls.json']:
            if not catalog.exists():continue
            for label,url in read(catalog).items():
                f=catalog.parent if catalog.parent.name=='sources' else ROOT/'sources'
                x=f/(label+'.pdf')
                if x.is_file() and hashlib.sha256(x.read_bytes()).hexdigest()==src:
                    title=label.title()+' · '+title
        result.append(dict(id=d.name,title=title[:72],source=r['source'],manual=r['selected']=='Submitted',version=(r.get('library') or {}).get('key'),status=r['status'],format=r['format']))
    except (ValueError,OSError,KeyError,IndexError):continue
 return result
def send(app,path):
 if path=='/api/native':return app.json(dict(items=items(),jobs=list(jobs.values()),version=active()))
 if path=='/api/native/library':
    key=active()
    if not key:return app.json({'message':'请先运行 finlean library build'},404)
    return app.json(read(ROOT/'library/versions'/key/'catalog.json'))
 m=re.fullmatch(r'/api/native/(n[0-9a-f]{64}(?:l[0-9a-f]{16})?(?:m[0-9a-f]{16})?)/(source\.pdf|native\.json|Audit\.lean|Audit\.log|progress\.json)',path)
 if not m:return app.send_error(404)
 d=D/m[1];f=d/m[2]
 if m[2]!='progress.json' and not (d/'delivery.json').is_file():return app.send_error(404)
 if not f.is_file() or not f.resolve().is_relative_to(D):return app.send_error(404)
 b=f.read_bytes()
 if m[2]!='progress.json':
    hashes=read(d/'delivery.json')
    if hashlib.sha256(b).hexdigest()!=hashes[{'source.pdf':'source','native.json':'report','Audit.lean':'lean','Audit.log':'kernel'}[m[2]]]:return app.send_error(409)
 if m[2]=='native.json' and (d/'instances.json').is_file():
    extra=read(d/'instances.json');packet=json.loads(b)
    if extra['receipt']['sha']==packet['receipt']['sha']:
        packet['summary']['instances']=extra['instances'];packet['recheck']=extra['receipt']
        b=json.dumps(packet,ensure_ascii=False).encode()
 app.send_response(200);app.send_header('Content-Type',{'pdf':'application/pdf','json':'application/json'}.get(f.suffix[1:],'text/plain; charset=utf-8'))
 app.send_header('Content-Length',str(len(b)));app.end_headers()
 try:app.wfile.write(b)
 except (BrokenPipeError,ConnectionResetError):pass
def upload(app):
 ext=app.path.rsplit('/',1)[-1]
 if ext not in ('pdf','html','xlsx') or app.headers.get('Transfer-Encoding'):return app.send_error(400)
 try:size=int(app.headers.get('Content-Length',0))
 except ValueError:return app.send_error(400)
 if not 0<size<=24*1024**2:return app.send_error(413)
 b=app.rfile.read(size)
 if len(b)!=size:return app.send_error(400)
 version=None if app.headers.get('X-FinLean-Mode')=='stdlib' else active()
 k='n'+hashlib.sha256(b).hexdigest()+('l'+version[:16] if version else '')
 with guard:
    if (D/k/'delivery.json').exists():return app.json(dict(id=k,status='done',cached=True))
    if any(x['status']=='running' for x in jobs.values()):return app.json({'message':'已有任务在运行，请等待完成。'},409)
    jobs[k]=dict(id=k,status='running',at=time.time())
    threading.Thread(target=worker,args=(k,ext,b,version),daemon=True).start()
    return app.json(jobs[k],202)
def worker(k,ext,b,version):
 try:
    with tempfile.TemporaryDirectory() as wd:
        p=Path(wd)/('source.'+ext);p.write_bytes(b)
        (ROOT/'logs').mkdir(exist_ok=True)
        with (ROOT/'logs'/('web-'+k+'.txt')).open('a') as stream:
            r=subprocess.run([str(Path.home()/'.local/bin/finlean'),'global',str(p)]+(['--library-version',version] if version else ['--stdlib']),stdout=stream,stderr=subprocess.STDOUT)
            if r.returncode not in (0,2) or not (D/k/'delivery.json').is_file():raise RuntimeError('no receipt')
    jobs[k].update(status='done')
 except Exception:jobs[k].update(status='error',message='本次未取得结果。检查 Claude Code 与内网连接后可用同一原件续跑。')
