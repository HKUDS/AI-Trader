"""Build the local marketplace distribution without private profiles or reports."""
import hashlib,json,zipfile,stat
from .store import PROJECT

def build():
    root=PROJECT/'finlean-plugin-1.3';dest=PROJECT/'releases'
    dest.mkdir(exist_ok=True)
    p='plugins/finlean/'
    items=['.agents/plugins/marketplace.json','.claude-plugin/marketplace.json','install.py',
       'README.md','backend/finlean_worker.py']+[p+q for q in ['.codex-plugin/plugin.json',
       '.claude-plugin/plugin.json','skills/audit/SKILL.md','scripts/finlean','scripts/finlean_cli.py',
       'scripts/audit.html','scripts/dynamic.html','scripts/pdfjs/pdf.min.mjs','scripts/pdfjs/pdf.worker.min.mjs','scripts/pdfjs/LICENSE']]
    def read(k):return json.loads((root/k).read_text())
    meta=read(p+'.claude-plugin/plugin.json');version=meta['version']
    if not (read(p+'.codex-plugin/plugin.json')['version']==read('.claude-plugin/marketplace.json')['plugins'][0]['version']==version):
        raise ValueError('inconsistent plugin version')
    if (root/items[4]).read_bytes()!=(PROJECT/'research_pipeline/finlean_worker.py').read_bytes():
        raise ValueError('worker drift')
    items += ['backend/'+n for n in ['plan_input.py','plan_model.py','plan_worker.py']]
    items+=[p+'scripts/'+f for f in ('d4_prompt.py','sealed.py','sealed.html')]
    items+=['backend/'+f for f in ('d4_worker.py','d4_language.py','d4_runtime.py','d4_spec.py','d4_design.py')]
    zipfile_path=dest/('finlean-'+version+'.zip')
    with zipfile.ZipFile(zipfile_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as bundle:
        for key in items:
            f=root/key
            if f.is_symlink():raise ValueError('unexpected link')
            data=f.read_bytes()
            if any(v in data for v in [b'PRIVATE KEY-----',b'/Users/',b'/root/nas_',b'HostName ',b'%PDF-1.7\n%\xe2']):raise ValueError('private data '+key)
            info=zipfile.ZipInfo('finlean-'+version+'/'+key)
            info.create_system=3;info.external_attr=(stat.S_IFREG|(0o755 if key.endswith('/finlean') else 0o644))<<16
            bundle.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(zipfile_path) as r:
        if r.testzip() or len(r.infolist())!=len(items):raise ValueError('package integrity')
    checksum=hashlib.sha256(zipfile_path.read_bytes()).hexdigest()
    zipfile_path.with_suffix('.zip.sha256').write_text(checksum+'  '+zipfile_path.name+'\n')
    print(zipfile_path,checksum)

if __name__=='__main__':build()
