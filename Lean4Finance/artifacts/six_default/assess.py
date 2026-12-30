"""Post-seal workspaces only. No rubric or evaluation in authoring prompts."""
from accept import *
def prompts():
 sub=read(O/'submission.json');assert sub['spec']==sha(O/'freeze.json')
 text,names=lean();assert text==Path('Verified.lean').read_text() and names==sub['verified']
 assert sha(H/'gold.commit.json')==read('protocol.json')['gold']
 former=(ROOT/'research_pipeline/e4_host.py').read_text()
 loc='You are an independent source citation examiner.'+former.split('anchors="""You are an independent source citation examiner.')[1].split('"""')[0]
 aux=former.split('packet="""Act as independent evaluator')[1].split('For clarity the ABCG')[0]
 formal='Act as independent evaluator'+aux
 rules="""Use actual final statuses. A proved negation (refuted) refutes only the specified relation on the bound figures, never automatically an error in the original report. '~' is half the last displayed digit of RHS only, not joint rounding. Each narrative row is [id, claim, cited blocks, role, predecessor ids, scope note]. Grade the claim in column 2. Scope notes are the model's unresolved questions, not additional source claims. Even when numerical equality is true, check alignment to the exact direction of the author's argument. Conditional scaling assumptions, cited column, period and label must be justified separately. Never transfer a D grade upward. Use only IDs present in the submission. Output compact JSON, all IDs exactly once, short Chinese reasons without embedded quotes. No other prose.\n"""
 for k in CASES:
    doc=read(O/(k+'.json'));m=doc['math'];assert sha(V/(k+'.key'))==read(H/'gold.commit.json')['keys'][k]['reference']
    truth=compact(read(V/(k+'.key')))
    assert sha(V/(k+'.pages'))==read('protocol.json')['reports'][k]['independent']
    pdf='\n'.join('\nPHYSICAL PAGE '+str(j)+'\n'+' '.join(p.split()) for j,p in enumerate(read(V/(k+'.pages')),1))
    narr=[[r['id'],r['claim'],r['citations'],r['kind'],r['parents'],r['limit']] for r in doc['text']['rows']]
    goals={}
    for n,x in m['goals'].items():
        name=k+'.'+('verify_' if x['direction']=='prove' else 'reject_')+n;assert name in names
        goals[n]=dict(meaning=x['meaning'],expression=x['expr'],statement=x['statement'],limits=x['limits'],status='proved' if x['direction']=='prove' else 'refuted',dependencies=x['depends'],reported=x['reportedInputs'])
    obj=dict(narrative=narr,model=dict(inputs=m['inputs']),goals=goals)
    refs=topics()+'\nSEALED REFERENCE TOPICS\n'+truth
    view=refs+'\nSUBMISSION\n'+compact(obj)+pdf
    emit(k,'judge',JUDGE+rules+view)
    extra=former.split('extra="""Read only the final kernel states.')[1].split('"""')[0]
    emit(k,'check',JUDGE+'Read only the final kernel states.'+extra+rules+view)
    emit(k,'loc',loc+rules+compact(dict(narrative=[r[:3] for r in narr],model=obj['model']))+'\nORIGINAL NUMBERED BLOCKS\n'+source(k))
    emit(k,'formal',formal+rules+refs+'\nACTUAL FROZEN GOALS AND INPUTS ONLY\n'+compact(dict(model=obj['model'],goals=goals))+pdf)
 print('Assessment packets prepared after seal',sha(O/'submission.json'))

