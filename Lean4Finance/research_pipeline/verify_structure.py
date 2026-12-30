"""Audit generated structural certificates without upgrading semantic status."""
import json
import hashlib
import re
import subprocess
import time
from .generate_structure import generate, eligible_sources
from .store import Store, PROJECT, now, write_json


def main():
    started = time.monotonic()
    store = Store()
    out = store.root / 'verification'
    out.mkdir(exist_ok=True)
    (out/'structure_result.json').unlink(missing_ok=True)
    manifest = json.loads((store.root/'structure_manifest.json').read_text())
    if {r['source_id'] for r in manifest['records']} != set(eligible_sources(store)):
        raise ValueError('Certificate manifest does not cover every eligible canonical source')
    generate(store, [r['source_id'] for r in manifest['records']], check=True)

    def run(command, name):
        p = subprocess.run(command, cwd=PROJECT, capture_output=True, text=True)
        log = p.stdout+p.stderr
        (out/name).write_text(log)
        print(log, end='', flush=True)
        if p.returncode:raise RuntimeError('Failed: '+' '.join(command))
        return log

    try:
        run(['lake','build','ResearchCore','ReportCorpus'], 'structure_build.log')
        names=['ResearchCore.checkUnits_sound','ResearchCore.checkReferences_sound',
               'ResearchCore.rejects_forward_parent','ResearchCore.rejects_out_of_document_reference']
        for r in manifest['records']:
            names += [r['module']+'.'+n for n in ['units_checked','units_well_formed','references_checked','reference_indices_well_formed']]
        audit=out/'StructureAudit.lean'
        audit.write_text('module\nimport ReportCorpus\n'+'\n'.join('#print axioms '+n for n in names)+'\n')
        log=run(['lake','env','lean',str(audit)],'structure_axioms.log')
        allowed={'propext','Classical.choice','Quot.sound'};checked={}
        for name in names:
            m=re.search(re.escape(name)+r"['’]? depends on axioms:\s*\[([^\]]*)\]",log)
            if m:axioms={x.strip() for x in m.group(1).split(',') if x.strip()}
            elif re.search(re.escape(name)+r"['’]? does not depend on any axioms",log):axioms=set()
            else:raise ValueError('Missing certificate audit: '+name)
            if not axioms <= allowed:raise ValueError('Unexpected axiom: '+name)
            checked[name]=sorted(axioms)
        for r in manifest['records']:
            source=store.registry['sources'][r['source_id']]
            source['formalization_status']='encoded_structure_certified_semantics_pending'
            source['structure_certificate']={'canonical_sha256':r['canonical_sha256'],'module':r['module'],
                                             'guarantees':r['guarantees'],'does_not_certify':r['does_not_certify']}
        store.save()
        result={'success':True,'verified_at':now(),'source_records':len(manifest['records']),
                'encoded_units':sum(r['unit_count'] for r in manifest['records']),
                'manifest_sha256':hashlib.sha256((store.root/'structure_manifest.json').read_bytes()).hexdigest(),
                'core_hashes':{f:hashlib.sha256((PROJECT/f).read_bytes()).hexdigest() for f in ['ResearchCore/Structure.lean','FinLean.lean']},
                'proof_axioms':checked,'elapsed_seconds':round(time.monotonic()-started,2),
                'scope':'Encoded root/parent ordering, page ranges, and reference endpoint indices only.',
                'semantic_claims_newly_verified':0,'complete_goal':False}
        write_json(out/'structure_result.json',result)
        print(json.dumps({k:v for k,v in result.items() if k!='proof_axioms'},ensure_ascii=False))
    finally:store.close()


if __name__=='__main__':main()
