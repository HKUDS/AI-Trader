"""Read only actual reports, official data and the published cohort. Never execute stress grids."""
import json
from fractions import Fraction as F
from .store import Store,PROJECT,write_json,now
from .revision_readings import sha
from .verify_investment_chain import public_theorems
from .verification_helpers import Runner,ALLOWED_AXIOMS

CODE='ReportModels/PublishedFindings.lean'
REPORT='verification/real_only.json'
MODULE='ReportModels.PublishedFindings'
LOGS=['PublishedAxioms.lean','published_build.log','published_axioms.log']
POLICY='research_v2/real_only.json'
OFFICIAL='research_v2/quarter_controls.json'

def require(x,msg):
    if not x:raise ValueError('source check failed: '+msg)

def observations(s):
    read=lambda k:json.loads((s.root/k).read_text())
    rules=json.loads((PROJECT/POLICY).read_text())
    require(rules['active']=='published' and not any(rules[k] for k in ['allowSynthetic','allowStressAsQuestions','allowMutants']),'real only')
    h=read('verification/hidden_H1_freeze.json')
    c=read('verification/hidden_H1_commit.json')
    z=read('verification/hidden_H1_result.json')
    require(z['retired'] and z['freezeSha256']==c['frozen']==sha(s.root/'verification/hidden_H1_freeze.json') and z['submission']==c['sha256'],'receipt')
    g=z['groups']['published']
    require(g['total']==h['real']['eligible']==h['groups']['published'] and 0<=g['correct']<=g['total']-g['missing']<=g['total'],'published denominator')
    require(not (s.root/'verification/hidden_R1_result.json').exists(),'inactive reserve')
    require(not ({r['digest'] for r in h['real']['reports']}&{e.get('active_sha256') for e in s.registry['sources'].values()}),'source overlap')
    data=json.loads((PROJECT/OFFICIAL).read_text());x=data['observations']
    require([k['revenue'] for k in x]==[68127,81615,96221,115844] and [(q['guide'],q['tolerance']) for q in x[::3]]==[(78000,2),(130000,3)],'company figures')
    reports=read('joint_validation.json');audit=read('source_audit.json')
    for f,res in [('source_audit','ledger_sha256'),('joint_validation','digest')]:
        cert=read('verification/'+('source_audit' if f=='source_audit' else 'joint')+'_result.json')
        require(cert['success'] and sha(s.root/(f+'.json'))==cert[res],f)
    blocks={}
    for r in reports['phillip']+reports['dbs']:
        sid=r['id'];src=s.registry['sources'][sid];path=src['logical']['file']
        require(sha(s.root/s.active_snapshot(sid)['file'])==src['active_sha256']==r['sha'] and
                src.get('language')=='en' and src.get('subject_scope')=='nvidia_company','snapshot '+sid)
        require(sha(s.root/path)==src['logical']['sha256'],'text')
        blocks[sid]=[k['text'] for k in read(path)['blocks']]
    may,nov=[blocks[r['id']] for r in reports['dbs']]
    require('USD78bn' in may[42] and 'USD13bn' in may[45] and may[3]=='25 May 2026' and '21 May 2026' in may[60],'May')
    require('USD130bn' in nov[50] and 'record q/q change' in nov[50] and '20 Nov 2026' in nov[57] and nov[2]=='18 November 2026','November')
    require(may[88]=='FY Apr' and nov[80]=='FY Jan','basis')
    require('6685.00' in blocks[reports['phillip'][3]['id']][1] and 'US$685' in blocks[reports['phillip'][3]['id']][6]
            and 'prev. US$685' in blocks[reports['phillip'][4]['id']][5],'header')
    flags=[]
    for r in sorted(audit['reports'],key=lambda d:d['date']):
        if r['publisher']!='DBS':continue
        for item in r['nodes']:
            if item['status']!='conflict':continue
            raw=[r['claims'][k]['quote'] for k in item['inputs']]
            a,b,pct=[F(v.replace(',','')) for v in raw]
            offset=100 if item['id'].startswith('yoy') else 0
            low,high=(100*(b-F(1,2))/(a+F(1,2))-offset,100*(b+F(1,2))/(a-F(1,2))-offset)
            require(pct+F(1,20)<low or pct-F(1,20)>high,'rounding')
            flags.append(dict(issue=r['slug'],key=item['id'],title=item['title'],amounts=raw,value=str(100*b/a-offset)))
    require(len(flags)==24 and len(blocks)==19,'coverage')
    return dict(policy=rules['effective'],tasks=g,eligible=h['real']['eligible'],families=h['real']['heldoutFamilies'],
     sources=len(h['real']['reports']),audited=len(blocks),flags=flags,inputs=data,mayText=may[42]+' '+may[45],novText=nov[49].split('.')[-1].strip()+' '+nov[50]+' '+nov[53].split(')')[0]+')',
     publishedAt=z['scored_at'],reportAccuracy=None,quarterChanges=[x[0]['guide']-x[0]['revenue'],x[1]['revenue']-x[0]['revenue'],
       x[3]['revenue']-x[2]['revenue'],x[3]['guide']-x[3]['revenue'],x[3]['guide']*103//100-x[3]['revenue']])

def current(s):
    c=json.loads((s.root/REPORT).read_text())
    require(c['success'] and c['record']==observations(s),'actual records')
    require(c['source']==sha(PROJECT/CODE) and c['logs']=={p:sha(s.root/'verification'/p) for p in LOGS},'Lean integrity')
    require(list(c['proofs'])==public_theorems(PROJECT/CODE,MODULE) and all(set(a)<=ALLOWED_AXIOMS for a in c['proofs'].values()),'proof coverage')
    return c

if __name__=='__main__':
    s=Store()
    try:
        out=s.root/'verification';runner=Runner(PROJECT,out,'published')
        record=observations(s)
        runner.run(['lake','build',MODULE],'build')
        proofs=runner.audit(MODULE,public_theorems(PROJECT/CODE,MODULE),out/LOGS[0])
        write_json(s.root/REPORT,dict(success=True,time=now(),source=sha(PROJECT/CODE),record=record,proofs=proofs,logs={p:sha(out/p) for p in LOGS}))
        current(s)
        print(len(proofs),record['quarterChanges'],record['tasks'])
    finally:s.close()
