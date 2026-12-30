"""Private, same-origin audit API. Never serve source HTML/Excel or untrusted code."""
import os,sys,threading,re,json,time,hashlib,tempfile,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent/'artifacts/full'
D=ROOT/'cases';guard=threading.Lock();active={}
def info():
 items=[]
 for f in sorted(D.glob('*/final.json')):
    key=f.parent.name
    if key=='sigma' and (D/'sigma2/final.json').exists():continue
    r=json.loads(f.read_text())
    items.append(dict(id=key,name=r['ir']['identity'],hash=r['ir']['source'],metrics=r['metrics'],format=r['format']))
 return dict(cases=items,jobs=list(active.values()),experiment=(ROOT/'comparison.json').is_file())
def send(app,route):
 if route=='/api/full':return app.json(info())
 if route=='/api/full/results' and (ROOT/'comparison.json').is_file():return app.json(json.loads((ROOT/'comparison.json').read_text()))
 m=re.fullmatch('/api/full/([a-z0-9]{1,72})/(report.json|Audit.lean|Audit.log|Bridges.lean|Bridges.log|Bounds.lean|Bounds.log|original.json|source.pdf|progress.json)',route)
 if not m:return app.send_error(404)
 f=D/m[1]/m[2]
 if f.name=='report.json' and f.with_name('final.json').is_file():f=f.with_name('final.json')
 if f.name in ('Audit.lean','Audit.log','Bounds.lean','Bounds.log') and (f.parent/'final.json').is_file():f=f.parent/'replay'/f.name
 if f.name=='original.json':f=f.parent/'report.json'
 if f.name!='progress.json' and not (D/m[1]/'final.json').is_file():return app.send_error(404)
 if not f.is_file() or not f.resolve().is_relative_to(D):return app.send_error(404)
 b=f.read_bytes()
 if f.name=='final.json':
    packet=json.loads(b)
    basis=ROOT/'v8/reports'/(packet['ir']['source']+'.json')
    if basis.is_file():
        extra=json.loads(basis.read_text())
        if extra['source']==packet['ir']['source']:packet['basis']=extra
    for attachment in ['periods','omissions']:
        extra=f.parent/(attachment+'.json')
        if extra.exists():packet[attachment]=json.loads(extra.read_text())
    b=json.dumps(packet,ensure_ascii=False,separators=(',',':')).encode()
 app.send_response(200)
 app.send_header('Content-Type',{'pdf':'application/pdf','json':'application/json'}.get(f.suffix[1:],'text/plain; charset=utf-8'))
 app.send_header('Content-Length',str(len(b)));app.end_headers()
 try:app.wfile.write(b)
 except (BrokenPipeError,ConnectionResetError):pass
def launch(app):
 suffix=app.path.split('/')[-1]
 if suffix not in ['pdf','html','xlsx'] or app.headers.get('Transfer-Encoding'):return app.send_error(400)
 try:size=int(app.headers.get('Content-Length','0'))
 except ValueError:return app.send_error(400)
 if not 0<size<=24*1024**2:return app.send_error(413)
 data=app.rfile.read(size)
 if len(data)!=size:return app.send_error(400)
 key='u'+hashlib.sha256(data).hexdigest()
 with guard:
    match=next((p.parent.name for p in D.glob('*/final.json') if json.loads(p.read_text())['ir']['source']==key[1:]),None)
    if match:return app.json({'id':('sigma2' if match=='sigma' and (D/'sigma2/report.json').is_file() else match),'status':'done','cached':True})
    if any(x['status']=='running' for x in active.values()):return app.json({'message':'已有全局审计正在运行'},409)
    active[key]=dict(id=key,status='running',at=time.time())
    threading.Thread(target=worker,args=(key,suffix,data),daemon=True).start()
    app.json(active[key],202)
def worker(key,suffix,data):
 try:
    with tempfile.TemporaryDirectory() as wd:
        p=Path(wd)/('input.'+suffix);p.write_bytes(data)
        with (ROOT/'logs'/('web-'+key+'.txt')).open('a') as log:
            subprocess.run([str(Path.home()/'.local/bin/finlean'),'global','--dsl',str(p)],stdout=log,stderr=subprocess.STDOUT,check=True)
        assert (D/key/'report.json').is_file()
    active[key].update(status='done')
 except Exception:active[key].update(status='error',message='任务未完成。请检查来源范围、Claude Code 会话和内核回执。可再次导入原件续跑。')
