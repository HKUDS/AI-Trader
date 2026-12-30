"""Checked extension overlay. No editing an earlier release, no generated Lean code accepted."""
from .ontology import catalogue,ensure,norm,digest,PROJECT
from .c4_document import key
from .verification_helpers import Runner,ALLOWED_AXIOMS
from .store import write_json
def public_theorems(path,module):
 text=path.read_text()
 # These two generated/handwritten modules have a single top-level namespace.
 cleaned=re.sub(r'/\-.*?\-/|--[^\n]*|"(?:\\.|[^"\\])*"','',text,flags=re.S)
 if re.search(r'\b(sorry|admit|native_decide|axiom)\b',cleaned):raise ValueError('Untrusted proof placeholder/declaration in '+str(path))
 return [module+'.'+m for m in re.findall(r'^\s*theorem\s+(\w+)',cleaned,re.M)]

import json,re
EXT=PROJECT/'research_v2/extensions/wacc'
def module_for(p):
    op=p['operator']
    ensure(re.fullmatch(r'ResearchCore\.[A-Za-z][A-Za-z0-9_]*\.[A-Za-z][A-Za-z0-9_]*',op['lean']),'unsafe symbol')
    module,fn=op['lean'].rsplit('.',1)
    src=PROJECT/(module.replace('.','/')+'.lean')
    ensure(src==PROJECT/op['path'] and src.is_file() and not src.is_symlink(),'missing module')
    return module,src,fn
def read(p):return json.loads(p.read_text())
def propose(folder=EXT):
    p=read(folder/'proposal.json');v=read(folder/'review.json')
    ensure(all(re.fullmatch(r'\d+\.\d+\.\d+',p[x]) for x in ['base','version']),'bad version')
    ensure(tuple(map(int,p['version'].split('.')))>tuple(map(int,p['base'].split('.'))),'version order')
    base=registry(p['base'])
    MODULE,SRC,fn=module_for(p)
    ensure(p['properties'] and p['operator']['inputs'] and p['operator']['aliases'],'missing extension requirements')
    text=(folder/'review.txt').read_text()
    ensure(v['host']=='Claude Code' and v['verdict']=='approve' and v['input']==digest(folder/'review.txt') and (folder/'proposal.json').read_text() in text and ('def '+fn) in SRC.read_text() and ('def '+fn+SRC.read_text().split('def '+fn,1)[1]).strip() in text,'review required')
    ensure(p['base']==base['version'] and tuple(map(int,p['version'].split('.')))>tuple(map(int,p['base'].split('.'))),'version')
    c,o=p['concept'],p['operator']
    related=[]
    for x,items,aliases in [(c,base['concepts'],base['aliases']),(o,base['operators'],base['operatorAliases'])]:
        ensure(re.fullmatch('[a-z]+[.][a-z_]+',x['id']) and x['id'] not in items,'ID collision')
        for a in [x['id'],x['label'],*x['aliases']]:
            ensure(norm(a) not in aliases and not any(norm(y['label'])==norm(a) for y in items.values()),'duplicate alias '+a)
        related+=sorted(k for k in items if set(k.split('.')[1].split('_')) & set(x['id'].split('.')[1].split('_')))
    ensure(all(i['type'] in base['concepts'] for i in o['inputs']) and o['output']==c['id'] and o['lean'].startswith(MODULE+'.') and PROJECT/o['path']==SRC,'invalid signature')
    ensure(not any(x['lean']==o['lean'] for x in base['operators'].values()),'implementation duplicate')
    return dict(proposal=p,review=v,related=related,baseHash=key(base),implementation=digest(SRC))
def publish(directory=EXT):
    q=propose(directory);p=q['proposal'];o=p['operator']
    MODULE,SRC,_=module_for(p)
    folder=directory/p['version']
    if (folder/'release.json').is_file():
        registry(p['version'])
        print('existing immutable version',p['version']);return
    folder.mkdir(exist_ok=True)
    rr=Runner(PROJECT,folder,'extension');rr.run(['lake','build',MODULE],'build')
    names=public_theorems(SRC,MODULE)
    ensure(all(MODULE+'.'+i in names for i in p['properties']),'missing properties')
    fn=folder/'Signature.lean'
    fn.write_text('import '+MODULE+'\n#check ('+o['lean']+' : '+('ℚ → '*len(o['inputs']))+'ℚ)\n')
    rr.run(['lake','env','lean',str(fn)],'signature')
    proofs=rr.audit(MODULE,names,folder/'Properties.lean')
    release=dict(**q,proofs=proofs,logs={f.name:digest(f) for f in folder.glob('*.log') if f.stem!='extension_build'})
    path=folder/'release.json'
    if path.exists():ensure(read(path)==release,'immutable version')
    else:write_json(path,release)
    print('released',p['version'],len(proofs),'general properties')
def registry(version='1.1.0'):
    d=catalogue()
    if version==d['version']:return d
    ensure(re.fullmatch(r'\d+\.\d+\.\d+',version),'invalid registry version')
    matches=list(EXT.parent.glob('*/'+version+'/release.json'))
    ensure(len(matches)==1,'missing or ambiguous release')
    folder=matches[0].parent;r=read(matches[0]);p=r['proposal']
    MODULE,SRC,_=module_for(p)
    ensure(p['version']==version and tuple(map(int,p['base'].split('.')))<tuple(map(int,version.split('.'))),'invalid ancestry')
    d=registry(p['base'])
    ensure(all(r[k]==v for k,v in propose(folder.parent).items()) and p['version']==version,'stale release')
    ensure(all(digest(folder/k)==v for k,v in r['logs'].items()),'logs')
    ensure(list(r['proofs'])==public_theorems(SRC,MODULE) and all(set(x)<=ALLOWED_AXIOMS for x in r['proofs'].values()),'proofs')
    c,o=p['concept'],p['operator'];d['concepts'][c['id']]=c
    for a in [c['id'],c['label'],*c['aliases']]:d['aliases'][norm(a)]=[c['id']]
    d['operators'][o['id']]=dict(**o,version=version,mode='numeric',leanHash=r['implementation'])
    for a in [o['id'],*o['aliases']]:d['operatorAliases'][norm(a)]=o['id']
    d['version']=version
    return d
