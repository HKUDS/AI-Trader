"""FinLean localhost workstation. No shell, path or Lean input accepted from the browser."""
import os,json,re,sys,threading,time,shutil,subprocess,secrets,hashlib,argparse
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/'public'
STATE=ROOT/'build'
STATE.mkdir(exist_ok=True)
TOKEN=secrets.token_urlsafe(28)
guard=threading.Lock()
status={'status':'idle'}
if (STATE/'kernel.json').exists():
 try:
    last=json.loads((STATE/'kernel.json').read_text())
    if last['sha']==hashlib.sha256((PUBLIC/'data/Verified.lean').read_bytes()).hexdigest():
        status=dict(status='ok',**last)
 except (OSError,KeyError,ValueError):pass
def ready():
 return bool(shutil.which('claude') and (Path.home()/'.config/finlean/config.json').exists())
def run():
 global status
 stamp=int(time.time());run_id=status['id']
 try:
    from run_default import host
    host('kernel')
    result=json.loads((STATE/'kernel.json').read_text())
    if result['started']<stamp or result['count']!=103:raise ValueError('receipt')
    status=dict(status='ok',id=run_id,**result)
 except Exception as ex:
    print('Recheck error',str(ex)[:200],file=sys.stderr)
    status=dict(status='error',id=run_id,message='核验未完成，请检查 Claude Code 与 FinLean 服务器连接。原始回执仍可查看。')
class App(SimpleHTTPRequestHandler):
 extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.mjs':'text/javascript','.lean':'text/plain; charset=utf-8','.log':'text/plain; charset=utf-8'}
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(PUBLIC),**kw)
 def log_message(self,*a):pass
 def end_headers(self):
    self.send_header('Cache-Control','no-store' if self.path.startswith('/api/') else 'no-cache')
    self.send_header('X-Content-Type-Options','nosniff')
    self.send_header('X-Frame-Options','DENY')
    self.send_header('Referrer-Policy','no-referrer')
    self.send_header('Content-Security-Policy',"default-src 'self'; connect-src 'self' blob:; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; font-src 'self' data: blob:; worker-src 'self' blob:; script-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
    super().end_headers()
 def valid(self):
    return self.headers.get('Host') in ('127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port))
 def json(self,obj,code=200):
    b=json.dumps(obj,ensure_ascii=False).encode()
    self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def list_directory(self,path):self.send_error(404)
 def do_GET(self):
    if not self.valid():return self.send_error(403)
    if urlsplit(self.path).path in ('/', '/index.html') and not (PUBLIC/'data/index.json').is_file():
        self.send_response(302)
        self.send_header('Location','/native.html')
        self.end_headers()
        return
    if urlsplit(self.path).path=='/api/status':return self.json(dict(status,token=TOKEN,available=ready()))
    if self.path.startswith('/api/native'):
        if self.headers.get('X-FinLean')!=TOKEN:return self.send_error(403)
        import native_jobs
        return native_jobs.send(self,urlsplit(self.path).path)
    if self.path.startswith('/api/full'):
        if self.headers.get('X-FinLean')!=TOKEN:return self.send_error(403)
        import global_jobs
        return global_jobs.send(self,urlsplit(self.path).path)
    if self.path.startswith('/api/draft/'):
        if self.headers.get('X-FinLean')!=TOKEN:return self.send_error(403)
        import jobs
        job=jobs.load(self.path.split('/')[-1])
        return self.json(job or {'message':'该任务记录已失效'},200 if job else 404)
    if not Path(self.translate_path(self.path)).resolve().is_relative_to(PUBLIC):return self.send_error(403)
    super().do_GET()
 def do_POST(self):
    global status
    if not self.valid() or self.headers.get('Origin')!='http://'+self.headers.get('Host','') or self.headers.get('X-FinLean')!=TOKEN:return self.send_error(403)
    if self.path.startswith(('/api/native/upload/','/api/full/upload/')):
        if not ready():return self.json({'message':'未配置本机验证端'},503)
        import native_jobs
        return native_jobs.upload(self)
    if self.path.startswith('/api/full/dsl-upload/'):
        if not ready():return self.json({'message':'未配置本机验证端'},503)
        import global_jobs
        return global_jobs.launch(self)
    if self.path=='/api/draft':
        if not ready():return self.json({'message':'请先配置 Claude Code 与 FinLean 验证端。'},503)
        try:
            import jobs
            size=int(self.headers.get('Content-Length',0))
            if self.headers.get('Transfer-Encoding') or not 1<size<950000:raise ValueError()
            job=jobs.launch(json.loads(self.rfile.read(size)))
            return self.json(job or {'message':'已有拆解正在运行，请等待完成。'},202 if job else 409)
        except Exception:return self.json({'message':'格式错误或材料过大，请缩小范围。'},400)
    if self.path!='/api/verify' or self.headers.get('Content-Length','0')!='0' or self.headers.get('Transfer-Encoding'):return self.send_error(400)
    with guard:
        if not ready():return self.json({'message':'未配置本机核验端'},503)
        if status['status']!='running':
            status=dict(status='running',id=secrets.token_hex(6),started=int(time.time()))
            threading.Thread(target=run,daemon=True).start()
        self.json(status,202)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--port',default=8787,type=int)
 app=ThreadingHTTPServer(('127.0.0.1',p.parse_args().port),App)
 print('FinLean http://127.0.0.1:'+str(app.server_port)+'/',flush=True)
 app.serve_forever()
