"""Generate frozen, per-report P0 model artifacts. See thesis_protocol.json for all assumptions."""
from pathlib import Path
from fractions import Fraction as F
import json
from .store import Store,PROJECT
from .generate_company_revisions import generate_one,sha,emit,save
from .generate_investment_chain import generate as investment,frac
from .investment_chain_reading import build as chain_reading
from .thesis_search import PROTOCOL,specs,search
from .thesis_lean import compile_case,evaluation

CORE='ResearchCore/Thesis.lean'
def read_case(s,slug,spec):
    sid=spec['sid']
    if slug=='dbs-nov':
        investment(s,True)
        i,d=chain_reading(s,True)
        x={v['key']:frac(v['value']) for v in d['inputs']}
        nodes={v['key']:v['node'] for v in d['inputs']}
        nodes.update({'claim:'+v['id'].split(':claim:')[-1]:v['id'] for v in d['source_claims']})
        parent=dict(module='ReportModels.NVDAInvestment',reading_sha256=i['parent_reading_sha256'],
                    source_id=d['source_id'],source_sha256=d['source_sha256'])
    else:
        parent,_=generate_one(s,slug,True)
        x={k:F(v['value']) for k,v in parent['inputs'].items() if v['value'] is not None}
        nodes={k:sid+':revision:src_'+k for k in parent['inputs']}
    if (sid,spec['source'],spec['parent'])!=(parent['source_id'],parent['source_sha256'],parent['reading_sha256']):
        raise ValueError('Source drift '+slug)
    for key in spec['context']:
        if key not in nodes:raise ValueError('Missing contextual anchor '+key)
    if slug=='dbs-may' and F(spec['axes'][5][2][0])!=x['peg']:raise ValueError('P/B peg drift')
    if slug=='dbs-nov' and F(spec['axes'][4][2][0])!=x['multiple']:raise ValueError('P/E peg drift')
    return parent,x,nodes

def bindings(slug):
    if slug=='dbs-nov':
        return dict(delivered=['revenue27','revenue28','managementGrowth'],sales=['revenue27'],
            costChange=['revenue27','revenue28','profit27','profit28'],net=['profit27'],
            cfo=['profit28','fcf28','capex28'],fcf=['capex28'],
            target=['price','marketCap','multiple','profit27'],hurdle=['price','largeThreshold'])
    if slug=='dbs-may':
        return dict(delivered=['salesBase','growth'],sales=['salesBase'],costChange=['margin'],
            net=['salesBase','margin'],target=['quote','marketCap','openingPB','dps','peg'],
            hurdle=['quote','dps','large'])
    keys={'ai-guidance':['wacc','growth'],'blackwell':['wacc'],'inventory':['wacc'],
          'roll-forward':['wacc','growth']}[slug]
    old={'ai-guidance':['wacc','growth'],'blackwell':['oldWacc'],'inventory':['oldWacc'],
         'roll-forward':['wacc','oldGrowth']}[slug]
    return dict(delivered=['salesDelta'],costChange=['charge'] if slug=='inventory' else [],
        cfo=['charge'] if slug=='inventory' else [],target=keys,hurdle=old)

def build_one(s,slug,check=False):
    spec=specs()[slug];sid=spec['sid']
    parent,x,nodes=read_case(s,slug,spec)
    stats,rows=search(slug,x,spec)
    module='ReportModels.Thesis.'+spec['name'];path=module.replace('.','/')+'.lean'
    emit(PROJECT/path,compile_case(slug,spec,parent,stats),check)
    prefix=sid+':thesis:'
    parents=dict(delivered=[],sales=['delivered'],costChange=['delivered'],
        grossChange=['sales','costChange'],pretaxChange=['grossChange'],taxChange=['pretaxChange'],
        net=['pretaxChange','taxChange'],cfo=['net'],fcf=['cfo'],
        target=['fcf'] if spec['method']=='DCF' else ['net'],hurdle=[],decision=['target','hurdle'])
    if slug=='inventory':parents['target'].append('taxChange')
    direct=bindings(slug);evidence={};steps=[];edges=[];ass=[]
    for k in ['mechanism','assumptions','rule','axes']:
        ass.append(dict(id=prefix+k,role='scenario_assumption',text=spec[k]))
    for k,ps in parents.items():
        own=direct.get(k,[])
        evidence[k]=list(dict.fromkeys(own+[source for a in ps for source in evidence[a]]))
        steps.append(dict(id=prefix+k,kind='conditional_operating_path',
            input_ids=[nodes[z] for z in own]+[prefix+a for a in ps],module=module))
        for a in (['rule'] if k=='decision' else ['mechanism','axes'] if k=='delivered' else ['assumptions']):
            edges.append({'kind':'assumes','from':prefix+a,'to':prefix+k})
    for k in spec['context']:
        dest='decision' if k in ('rating','priorRating','divRule','claim:total_return') else 'delivered'
        edges.append({'kind':'qualifies_candidate' if 'risk' in k or 'condition' in k else 'supports_candidate',
                      'from':nodes[k],'to':prefix+dest})
    compared='reportedTarget' if slug=='dbs-nov' else 'target'
    if spec['method']!='DCF':
        edges.append({'kind':'compares_with','from':prefix+'target','to':nodes[compared]})
    else:
        edges.append({'kind':'compares_with','from':prefix+'net','to':nodes['profitDelta']})
    comparators=[compared] if spec['method']!='DCF' else [compared,'oldTarget']
    steps.append(dict(id=prefix+'reportComparison',kind='ex_post_comparator',input_ids=[prefix+'target']+([prefix+'hurdle'] if spec['method']=='DCF' and slug!='ai-guidance' else [])+[nodes[k] for k in comparators],module=module))
    evidence['reportComparison']=list(dict.fromkeys(evidence['target']+evidence['hurdle']+comparators)) if spec['method']=='DCF' else evidence['target']+comparators
    if compared in evidence['decision'] or 'oldTarget' in evidence['decision']:
        raise ValueError('Published price leaked into forward valuation')
    record=dict(slug=slug,spec=spec,source_id=sid,module=module,parent_module=parent['module'],file=path,
                file_sha256=sha(PROJECT/path),protocol_sha256=sha(PROTOCOL),summary=stats,
                evidence=evidence,source_nodes=nodes,baseline_from_source_only=False,
                observed_rating_reproduced=False,heldout=False,independent_semantic_review='pending')
    loc='thesis/'+slug+'.json'
    save(s.root/loc,record,check)
    ext=dict(kind='thesis_extension',source_id=sid,reading_sha256=spec['parent'],slug=slug,
             scope='Conditional operating mechanics, valuation hurdle, constrained grid witnesses.',
             input_dependencies={loc:sha(s.root/loc)},scenarios=ass,steps=steps,edges=edges)
    save(s.root/'interpretation_extensions'/('thesis_'+slug+'.json'),ext,check)
    return record,ext,rows

def generate(s,check=False):
    records=[];grids={}
    for slug in specs():
        d,_,rows=build_one(s,slug,check);records.append(d);grids[slug]=rows
    files=['ReportModels/ThesisBatch.lean','corpus/nvidia/verification/ThesisEval.lean']
    emit(PROJECT/files[0],'module\n'+''.join('public import '+r['module']+'\n' for r in records),check)
    emit(PROJECT/files[1],evaluation(records),check)
    files += [d['file'] for d in records]+[d['parent_module'].replace('.','/')+'.lean' for d in records]
    files += ['corpus/nvidia/thesis/'+d['slug']+'.json' for d in records]
    files += ['corpus/nvidia/interpretation_extensions/thesis_'+d['slug']+'.json' for d in records]
    m=dict(files={path:sha(PROJECT/path) for path in files},protocol_sha256=sha(PROTOCOL),
           source_ids=[d['source_id'] for d in records],core_sha256=sha(PROJECT/CORE))
    save(s.root/'thesis_manifest.json',m,check)
    return m,records,grids

if __name__=='__main__':
    s=Store()
    try:
        _,ds,_=generate(s)
        print([(d['slug'],d['summary']['total'],d['summary']['preserved_flips']) for d in ds])
    finally:s.close()
