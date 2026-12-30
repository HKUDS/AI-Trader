from audit import *
import re
def review():
 import proof,issues,meta,sourcecheck,evidence_check,view
 records={}
 for log in ['e_select','e_sources2','factsB','globalG','p0preview','srcChecks','Qthree','frozenEH','kernelEH','contextEH','timelineEH','ledgerEH','viewsEH']:
    events=list(map(json.loads,Path('../fleLogs/'+log+'.jsonl').read_text().splitlines()))
    ran=[]
    for x in events:
        if x['type']!='assistant':continue
        for c in x['message']['content']:
            if c.get('type')=='tool_use' and c.get('name')=='Bash':
                cmd=c['input'].get('command','')
                if re.fullmatch(r'[^ ]*python3 audit.py [a-z]+',cmd):
                    ran.append(c['id']);records[log]=dict(stage=cmd.split()[-1],sessionHash=hashlib.sha256(x['session_id'].encode()).hexdigest(),model=x['message']['model'])
    assert len(ran)==1,(log,ran)
    assert any(y['type']=='tool_result' and y['tool_use_id']==ran[0] and not y.get('is_error') and 'Traceback (' not in str(y.get('content')) for ev in events if ev['type']=='user' for y in ev['message']['content']),log
 docs=read(R/'registered.json')
 old=[FUN/'sources.json',MA/'evidence/sources.json',MA/'replay.json']
 hold=[x for x in docs if x['key'].endswith('.htm')];assert len(hold)==28
 seen={x['sha256'] for x in hold}
 previous='\n'.join(p.read_text() for p in old)
 assert not any(x['sha256'] in previous or x['key'] in previous for x in hold)
 checked=[]
 for root in [Path('../fle5/raw'),Path('../fle-data/source'),Path('../maotai/source'),Path('../../corpus/nvidia')]:
    for path in root.rglob('*'):
        if path.is_file() and path.suffix.lower() in ['.htm','.html'] and not any(k in path.parts for k in ['tests','rubrics','solutions']):
            assert sha(path) not in seen;checked.append(str(path))
 assert len({x['blob'] for x in hold})==28
 print('Holdout provenance checks',len(old),len(checked))
 prior={p:sha(p) for p in [R/'lineage.json',R/'groups.json',R/'groups.csv',R/'sources.json',R/'meta.json',R/'cash.json',R/'holdout.json',R/'quarter.json',R/'period.json',Path('index.html')]}
 import period
 for name in ['w_old','w_new','w_exchange','w_revised','w_notice','w_annual','mt25','mt24','mt_2025','mt_2026','fiber','fii','cicc','mt_early']:
    from pypdf import PdfReader
    file=S/(name+'.pdf')
    expected='\f'.join((p.extract_text() or ' ') for p in PdfReader(file).pages)
    assert (R/(name+'.txt')).read_text().replace('\r','')==expected.replace('\r',''),name
 sourcecheck.checks();sourcecheck.quarter();period.dates()
 meta.check();proof.build();issues.registry()
 evidence_check.check();view.build()
 for p,h in prior.items():assert sha(p)==h,str(p)
 save('review.json',dict(host='Claude Code',stages=records,novelty=dict(priorManifests=[str(p) for p in old],priorHTML=len(checked),duplicateHash=0,holdout=28),immutable={str(p):h for p,h in prior.items()},kernel=sha('verified.json'),blind=sha(A/'blind.json')))
 print('Full source replay and verification successful')
