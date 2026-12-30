"""One verified Lean build supplies both the audit index and the bilingual source reader."""
from .store import PROJECT, Store
from .source_audit import generate, CORE, KIND, sha
from .verify_source_audit import current
import json
UI=PROJECT/'research_pipeline/source_audit_ui'

def attach_reader(payload,s,declarations):
    doc=generate(s);cert=current(s,doc)
    for d in doc['reports']:
        slug=d['slug']
        data=(payload if slug=='dbs-nov' else payload['cases'][slug])['data']
        if d['source_id']!=data['source_id']:raise ValueError('Source mismatch')
        ev=data['evidence']
        for k,v in d['claims'].items():
            if 'locations' in v:
                ev[k]=dict(id=k,label=v['label'],locations=v['locations'],quote=v['quote'],source_kind='source_input')
        byproof={name:n for n in d['nodes'] for name in n['proofs']}
        data['audit_count']=len(byproof)
        data['audit_start']=next(iter(byproof))
        data['audit_ref']={}
        if slug=='dbs-may':
            for k,item in ev.items():
                if k.startswith('cell'):
                    key='ref-metric-'+k
                    data['audit_ref'][key]=dict(name=key,label=item['label'],source_keys=[k],
                        mapping='direct',assumption_ids=[],note='按 FY Apr 原表定位。未将原始显示值解释为其他期间。')
        for n in d['nodes']:
            if n['proofs']:continue
            keys=n['inputs']+n['context']+([n['goal']] if n['goal'] else [])
            key='ref-'+n['id']
            data['audit_ref'][key]=dict(name=key,audit_key=n['id'],source_keys=keys,mapping='context',assumption_ids=[],
                label=KIND[n['status']]+' · '+n['title'],note=n['result']+' 本项没有独立定理。')
        for module,path in [(d['module'],d['file']),('ResearchCore.SourceAudit',CORE)]:
            data['modules'].append(dict(id=module,file=path,source=(PROJECT/path).read_text(),sha256=sha(PROJECT/path)))
            for e in declarations(PROJECT/path,module):
                n=byproof.get(e['name']) if module==d['module'] else None
                isproof=e['declaration_kind']=='theorem'
                if isproof and e['id'] not in cert['proof_axioms']:raise ValueError(e['id'])
                keys=n['inputs'] or n['context'] if n else []
                mapping=('inputs' if n['inputs'] else 'context') if n else 'none'
                note='共享定义或数学性质。具体的原文约束和来源见各报告的审计定理。'
                label=e['name']
                if n:
                    label=KIND[n['status']]+' · '+n['title']
                    note=n['rule']+' '+n['result']
                    if e['name'].endswith('Restore'):
                        label='修正演示 · '+n['title']
                        note='只保留两项金额，以反算因子证明有解。原始披露保留不变。'
                if n:e['audit_key']=n['id']
                if e['name'].endswith('Minimal') and n:
                    label='最小充分条件 · '+n['title']
                    note='报价允许 ±0.005 美元，目标价允许 ±0.5 美元。固定门槛、股价为正和股息非负，去掉任一价格约束即可让总回报为零。'
                e.update(file=path,category='proof' if isproof else 'model',scenario='global',label=label,
                    note=note,mapping=mapping,source_keys=keys,assumption_ids=[],curated=True,
                    source_pages=sorted({l['page'] for k in keys for l in ev[k]['locations']}))
                data['entries'].append(e)

def build(s):
    from .build_source_lean_view import declarations,SOURCE_LABELS
    doc=generate(s);cert=current(s,doc)
    doc['verified']=dict(count=len(cert['proof_axioms']),checks=cert['checks'],at=cert['verified_at'],digest=cert['ledger_sha256'])
    common={e['name']:e['code'] for e in declarations(PROJECT/CORE,'ResearchCore.SourceAudit')}
    doc['common']=common
    for d in doc['reports']:
        d['code']={e['name']:e['code'] for e in declarations(PROJECT/d['file'],d['module'])}
        for k,v in d['claims'].items():
            if d['slug']=='dbs-nov':
                v['label']=SOURCE_LABELS.get(k,{'claim:buy':'报告评级','claim:total_return':'总回报构成',
                    'claim:header_date':'报告标题日期','claim:price_date':'参考价日期'}.get(k,'原文陈述' if k.startswith('claim:') else v['label']))
            if k=='reportedTarget':v['label']='报告目标价'
            if 'anchor' in v:v['page']=v['anchor'].get('page')
            if v.get('locations'):v['page']=v['locations'][0]['page']
        for n in d['nodes']:
            if not set(n['shared'])<=common.keys():raise ValueError('Missing shared lemma')
    raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(UI/'index.html').read_text().replace('__CSS__',(UI/'style.css').read_text()).replace('__JS__',(UI/'app.js').read_text()).replace('__DOC__',raw)
    (s.root/'source_audit.html').write_text(html)
    print('Source audit built',len(html))

if __name__=='__main__':
    s=Store()
    try:build(s)
    finally:s.close()
