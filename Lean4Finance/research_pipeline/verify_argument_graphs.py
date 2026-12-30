"""Verify the encoded relation/closure contract; do not certify semantic completeness."""
import hashlib,json,re,subprocess,time
from .store import Store,PROJECT,write_json,now
from .argument_graphs import generate

CORE=['checkEdges_sound','dependency_increases','no_computational_cycle','checkClosure_sound','closure_contains_dependencies',
      'checked_closure_row_count','checked_closure_row_bounds','closure_bad_row_count_rejected','closure_out_of_range_ancestor_rejected',
      'missing_ancestor_excludes_dependency','semantics_require_independent_review','proof_alone_does_not_accept_semantics',
      'support_cycle_is_not_computation','computational_cycle_rejected','deriving_a_reported_fact_rejected']
EXAMPLES=['inverse_graph_is_acyclic','inverse_closure_checked','inverse_forward_uses_supplied_target','supplied_target_in_footprint',
          'inverse_forward_returns_given_target','missing_transitive_ancestor_rejected','citation_does_not_supply_calculation','dangling_endpoint_rejected']

def main():
    s=Store();out=s.root/'verification';result_path=out/'argument_graph_result.json';start=time.monotonic()
    if result_path.exists():
        raw=result_path.read_bytes();dest=s.root/'history'/('argument-graph-result-'+hashlib.sha256(raw).hexdigest()+'.json');dest.parent.mkdir(exist_ok=True);dest.write_bytes(raw);result_path.unlink()
    def run(cmd,name):
        r=subprocess.run(cmd,cwd=PROJECT,capture_output=True,text=True);text=r.stdout+r.stderr;(out/name).write_text(text)
        if r.returncode:raise RuntimeError(name+': '+text[-6000:])
        return text
    try:
        m=generate(s,True)
        run(['lake','build','ResearchCore.ArgumentGraph','ReportModels.ArgumentGraphs','ReportModels.ArgumentGraphExamples'],'argument_graph_build.log')
        names=m['source_theorems']+['ResearchCore.ArgumentGraph.'+n for n in CORE]+['ReportModels.ArgumentGraphExamples.'+n for n in EXAMPLES]
        audit=out/'ArgumentGraphAudit.lean';audit.write_text('module\nimport ReportModels.ArgumentGraphs\nimport ReportModels.ArgumentGraphExamples\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
        text=run(['lake','env','lean',str(audit)],'argument_graph_axioms.log');proofs={}
        for name in names:
            match=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",text)
            if match:axioms={x.strip() for x in match.group(1).split(',') if x.strip()}
            elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",text):axioms=set()
            else:raise ValueError('Missing theorem audit '+name)
            if not axioms<={'propext','Classical.choice','Quot.sound'}:raise ValueError('Unapproved axiom')
            proofs[name]=sorted(axioms)
        core_files=['ResearchCore/ArgumentGraph.lean','ResearchCore/Structure.lean','FinLean.lean','ReportModels/ArgumentGraphExamples.lean']
        result={'success':True,'verified_at':now(),'manifest_sha256':hashlib.sha256((s.root/'argument_graph_manifest.json').read_bytes()).hexdigest(),
          'core_hashes':{f:hashlib.sha256((PROJECT/f).read_bytes()).hexdigest() for f in core_files},'proof_axioms':proofs,
          'graph_snapshots':len(m['records']),**{key:sum(r[key] for r in m['records']) for key in ['nodes','edges','computational_edges','unlinked_blocks','binding_gaps']},
          'mirror_graphs':sum(r['mirror_reuse'] for r in m['records']),'acquired_without_first_reading':m['acquired_without_first_reading'],
          'guarantees':['Encoded relation endpoints and computation-target types are valid.','Computational dependency edges increase in rank; no computational cycles.','Certified closure contains every transitive computational ancestor.','A missing ancestor excludes such an encoded dependency; it does not prove economically independent evidence.'],
          'does_not_certify':['Every real-world argument or key claim has been extracted.','A citation or support candidate semantically supports a claim.','Reading labels, actual/forecast assignments or financial assertions are true.','Declared assumptions are the actual dependencies of the compiled financial proof term.'],
          'independent_semantic_review':'pending','full_report_acceptance':0,'heldout':False,'seconds':round(time.monotonic()-start,2)}
        write_json(result_path,result);print({k:result[k] for k in ['success','graph_snapshots','nodes','edges','computational_edges','unlinked_blocks','binding_gaps','seconds']});print({'audited_theorems':len(proofs)})
    finally:s.close()

if __name__=='__main__':main()
