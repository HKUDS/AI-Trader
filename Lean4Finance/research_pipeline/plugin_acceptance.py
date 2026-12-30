"""Replay real host outputs without sending them back to a model or repeating billing.
Optional log import keeps launch receipts and identifiers only; no host transcript is published.
"""
from pathlib import Path
import argparse,json,hashlib,base64,re
from .probe_replay import compare,check,read
from .store import PROJECT,write_json

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sanitize(folder,host):
    path=folder/(host+'5.jsonl')
    messages=[json.loads(line) for line in path.read_text().splitlines()]
    if host=='codex':
        commands=[m['item'] for m in messages if m['type']=='item.completed' and m['item']['type']=='command_execution']
        skill=any('/finlean/1.0.1/skills/audit/SKILL.md' in i['command'] and i['exit_code']==0 for i in commands)
        cmds=[x['command'] for x in commands if 'finlean audit ' in x['command'] and x['exit_code']==0]
        final=[m['item']['text'] for m in messages if m['type']=='item.completed' and m['item']['type']=='agent_message'][-1]
    else:
        skill=any('finlean:audit' in m.get('skills',[]) and any(p['name']=='finlean' and p['path'].endswith('/1.0.1') for p in m.get('plugins',[])) for m in messages)
        cmds=[a['input']['command'] for m in messages if m['type']=='assistant' for a in m['message']['content'] if a.get('name')=='Bash' and a.get('type')=='tool_use']
        final=next(m['result'] for m in messages if m['type']=='result' and not m['is_error'])
    check(skill and 'finlean-audit/1.0.1' in final,'skill not loaded')
    check(len(cmds)==2 and all('finlean audit ' in x and '--receipt-only' in x for x in cmds),'command count')
    return dict(skillsLoaded=True,version='1.0.1',receiptOnly=True,commandCount=len(cmds),
                transcriptDigest=sha(path),ids=sorted(set(re.findall(r'\b[a-f0-9]{32}\b',final))))

def verify(root,events):
    runs={};rows={}
    for h in ['codex','claude','cli']:
        folder=root/h
        data=compare(folder)
        for r in data['reports']:
            p=folder/r['pdf'];s=read(p/'summary.json')
            check(s['status']=='verified' and not s['whole_report_verified'],'scope')
            check(s['html_sha256']==sha(p/'audit.html'),'html digest')
            raw=(p/'audit.html').read_text()
            doc=json.loads(re.search(r'<script id="bundle" type="application/json">(.*?)</script>',raw,re.S)[1])
            check(base64.b64decode(doc['pdf'])==(p/'source.pdf').read_bytes(),'PDF changed')
            check(doc['lean']==(p/'Probe.lean').read_text(),'Lean changed')
            check(doc['doc']==read(p/'contract.json')['doc'] and doc['contract']==s['contract']==r['contract'],'display drift')
            check(sha(p/'Probe.lean')==s['lean'] and sha(p/'source.pdf')==r['pdf'],'hash')
            if h=='cli' and r['quoteAfterHeader']:
                check(s['eligible_by_dates']==False and 'buy_given_target' not in s,'as-of guard')
            runs.setdefault(h,{})[r['date']]=s['run_id']
            if h!='cli':
                check(s['run_id'] in events[h]['ids'],'model did not identify job')
                if r['date'] in rows:
                    ref=rows[r['date']]
                    for k in ('source','contract','lean','engine','financial_checks','conflicts','buy_given_target','proofs'):
                        check(s[k]==ref[k],k+' differs')
                else:rows[r['date']]=s
    check(len(set(x for t in runs.values() for x in t.values()))==6,'job ids not independent')
    check(sum(r['proofs'] for r in rows.values())==66,'proof count')
    return dict(success=True,scope='Development replay only. Two published English DBS NVDA PDFs.',
                hostReceipts=events,runIds=runs,results=data['reports'],
                leanHashes={day:r['lean'] for day,r in rows.items()},anchorReferences=sum(r['amountAnchors'] for r in data['reports']),
                sameChecksAcrossHosts=True,asOfBlocked=True,blind=False)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--import-log-dir',type=Path)
    args=ap.parse_args();root=PROJECT/'artifacts/plugin-test';path=root/'acceptance.json'
    events=({host:sanitize(args.import_log_dir,host) for host in ['codex','claude']}
        if args.import_log_dir else read(path)['hostReceipts'])
    result=verify(root,events)
    if args.import_log_dir:write_json(path,result)
    else:check(result==read(path),'acceptance mismatch')
    print('Verified CLI + both hosts',result['anchorReferences'],'anchors')

