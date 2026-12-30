"""Audit every new public theorem, execute complete paths, and compare numerical primitives."""
from pathlib import Path
import json,re,time
from .store import Store,PROJECT,write_json,now
from .investment_chain_reading import build,digest,SID,PREFIX
from .generate_investment_chain import generate,frac,values,FIELDS,TRACE_FIELDS,MP
from .verification_helpers import Runner,compare_outputs

def public_theorems(path,module):
 text=path.read_text()
 # These two generated/handwritten modules have a single top-level namespace.
 cleaned=re.sub(r'/\-.*?\-/|--[^\n]*|"(?:\\.|[^"\\])*"','',text,flags=re.S)
 if re.search(r'\b(sorry|admit|native_decide|axiom)\b',cleaned):raise ValueError('Untrusted proof placeholder/declaration in '+str(path))
 return [module+'.'+m for m in re.findall(r'^\s*theorem\s+(\w+)',cleaned,re.M)]

def reference_path(m,np,npf):
 a={k:float(v) for k,v in m.items()};r=float(np.prod([np.minimum(a['opportunity'],a['capacity']),a['funding'],a['readiness'],a['pricing']]));n=float(np.multiply(r,a['netMargin']));c=float(np.multiply(n,a['cashConversion']));aligned=float(np.dot([a['priorWeight'],1-a['priorWeight']],[a['priorProfit'],n]));e=float(np.divide(aligned,a['dilutedShares']));t=float(np.multiply(e,a['pe']));ret=float(npf.rate(1,0,-a['referencePrice'],t+a['dividend'])*100)
 return dict(zip(TRACE_FIELDS,[r,n,c,c-a['capex'],aligned,e,t,ret]))
def references(manifest,d,p,np,npf):
 x={v['key']:float(frac(v['value'])) for v in d['inputs']};r={'calibratedNetMargin':float(np.divide(x['profit28'],x['revenue28'])),'calibratedCashConversion':float(np.divide(x['fcf28']+x['capex28'],x['profit28'])),'shareCountProxy':float(np.divide(x['marketCap']*1000,x['price']))};r['printedMarginGapPP']=r['calibratedNetMargin']*100-x['printedMargin28'];base=values(d,p,{});b=reference_path(base,np,npf)
 for row in p['scenarios']:
  m=values(d,p,row['changes']);z=reference_path(m,np,npf)
  for k,v in z.items():r[row['key']+'_'+k]=v
  r[row['key']+'_buy']=z['expectedReturn']>x['largeThreshold']
 r.update(sourceOnlyAvailable=False,missingSharesAvailable=False,missingCalendarAvailable=False,unattestedAvailable=False,headerDateAvailable=False,declaredScenarioAvailable=True)
 r['quotedTargetUpside']=float(npf.rate(1,0,-x['price'],x['reportedTarget'])*100);r['forwardTargetGap']=b['target']-x['reportedTarget'];r['naiveFiscalTarget']=x['profit28']/r['shareCountProxy']*x['multiple']
 m0={**base,'funding':frac(0)};m1={**base,'funding':frac(1)};a=reference_path(m0,np,npf)['target'];slope=reference_path(m1,np,npf)['target']-a;rhs=float(base['referencePrice'])*(1+x['largeThreshold']/100)-float(base['dividend'])-a;r['fundingCutoff']=float(np.linalg.solve(np.array([[slope]]),np.array([rhs]))[0])
 for row in p['funding_ranges']:
  z=[]
  for suffix,k in [('Lower','lower'),('Upper','upper')]:
   v=reference_path({**base,'funding':frac(row[k])},np,npf)['expectedReturn'];r[row['key']+suffix]=v;z.append(v)
  r[row['key']+'BuyCertified']=z[0]>x['largeThreshold'] and z[1]>=z[0]
 return r

def main():
 start=time.monotonic();s=Store();out=s.root/'verification';dest=out/'investment_chain_result.json';runner=Runner(PROJECT,out,'investment_chain')
 try:
  if dest.exists():write_json(s.root/'history'/('investment-chain-'+digest(dest)+'.json'),json.loads(dest.read_text()));dest.unlink()
  m,ext=generate(s,True);i,d=build(s,True);p=json.loads((PROJECT/'research_v2/investment_chain_protocol.json').read_text())
  core_names=public_theorems(PROJECT/'ResearchCore/InvestmentChain.lean','ResearchCore.InvestmentChain');case_names=public_theorems(PROJECT/'ReportModels/NVDAInvestment.lean','ReportModels.NVDAInvestment')
  if set(case_names)!=set(m['source_theorems']):raise ValueError('Public case theorem audit coverage mismatch')
  runner.run(['lake','build','ResearchCore.InvestmentChain','ReportModels.NVDAInvestment'],'build');proofs=runner.audit('ReportModels.NVDAInvestment',core_names+case_names,out/'NVDAInvestmentAudit.lean');actual=runner.execute(out/'NVDAInvestmentEval.lean',m['outputs'])
  import numpy as np
  import numpy_financial as npf
  if {'numpy':np.__version__,'numpy_financial':npf.__version__}!=p['reference_libraries']:raise ValueError('Library version drift')
  comparisons=compare_outputs(m['outputs'],actual,references(m,d,p,np,npf),p['absolute_tolerance'],p['relative_tolerance'])
  prefix='module\nimport ReportModels.NVDAInvestment\nopen ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment\n'
  control=out/'InvestmentTypesPositive.lean';control.write_text(prefix+'#check typedTarget forwardEPS reportPE\n#check funding_to_return_monotone\n#check funding_buy_iff\n');runner.run(['lake','env','lean',str(control)],'types_positive')
  cases={
   'target_backsolve_as_forward_input':('#check typedTarget inverseEPS reportPE\n','type mismatch',False),
   'fiscal_calendar_mix':('def fiscal : EPS "NVDA" "FY2028" "declared diluted-share proxy" .usd .businessDerived := ⟨1⟩\n#check typedTarget fiscal reportPE\n','type mismatch',False),
   'basic_diluted_mix':('def basic : EPS "NVDA" "CY2027" "basic shares" .usd .businessDerived := ⟨1⟩\n#check typedTarget basic reportPE\n','type mismatch',False),
   'currency_mix':('def other : EPS "NVDA" "CY2027" "declared diluted-share proxy" .cny .businessDerived := ⟨1⟩\n#check typedTarget other reportPE\n','type mismatch',False),
   'company_mix':('def other : EPS "OTHER" "CY2027" "declared diluted-share proxy" .usd .businessDerived := ⟨1⟩\n#check typedTarget other reportPE\n','type mismatch',False),
   'missing_inputs_filled':('example : sourceOnlyAvailable=true := by rw [sourceOnlyAvailable_checked]; decide\n','decide',False),
   'historical_lookahead':('example : headerDateAvailable=true := by rw [headerDateAvailable_checked]; decide\n','decide',False),
   'missing_period_bridge':('example : missingCalendarAvailable=true := by rw [missingCalendarAvailable_checked]; decide\n','decide',False),
   'reproduced_report_target':('example : baseline_target=src_reportedTarget := by norm_num [baseline_target_checked,src_reportedTarget]\n','unsolved goals',True),
   'demand_guarantees_buy':('example : executionStress_buy=true := by rw [executionStress_buy_checked]; decide\n','decide',False),
   'wrong_rating_horizon':('example : buyCriterion .large 3 100=some true := by norm_num [buyCriterion]\n','unsolved goals',True),
   'fiscal_profit_is_calendar_profit':('example : baseline_alignedEarnings=src_profit28 := by norm_num [baseline_alignedEarnings_checked,src_profit28]\n','unsolved goals',True)}
  rejects=[runner.reject(k,prefix+body,out/('InvestmentReject_'+k+'.lean'),diagnostic,arithmetic) for k,(body,diagnostic,arithmetic) in cases.items()]
  # Independently inspect the declared dependency closure, including every intermediate stage.
  from .argument_graphs import build_graph
  parent=json.loads((s.root/'interpretations'/SID/'index.json').read_text());graph=build_graph(s,parent);pos={x['id']:j for j,x in enumerate(graph['nodes'])};target=PREFIX+'cell:reportedTarget';closures=[]
  for row in m['scenarios']:
   node=MP+row['key']+'_buy';anc={graph['nodes'][j]['id'] for j in graph['closure_rows'][pos[node]]};required={MP+row['key']+'_'+k for k in ['sales','earnings','alignedEarnings','earningsPerShare','target','expectedReturn']}
   if target in anc or not required<=anc:raise ValueError('Circular or incomplete investment path '+row['key'])
   if MP+row['key']+'_fcf' in anc:raise ValueError('P/E target incorrectly depends on side-branch FCF')
   closures.append({'scenario':row['key'],'all_primary_stages_present':True,'reported_target_in_ancestors':False,'parallel_FCF_not_misrepresented_as_DCF_input':True})
  files=['ResearchCore/InvestmentChain.lean','ResearchCore/CashFlow.lean','ResearchCore/Finance.lean','research_pipeline/investment_chain_reading.py','research_pipeline/generate_investment_chain.py','research_pipeline/verification_helpers.py'];ok=all(x['agrees'] for x in comparisons)
  result={'success':ok,'verified_at':now(),'reading_sha256':i['sha256'],'protocol_sha256':m['protocol_sha256'],'manifest_sha256':digest(s.root/'investment_chain_model_manifest.json'),'verifier_sha256':digest(Path(__file__)),'files':m['files'],'core_hashes':{f:digest(PROJECT/f) for f in files},'proof_axioms':proofs,'new_core_public_theorems':len(core_names),'report_public_theorems':len(case_names),'all_new_public_theorems_audited':True,'comparisons':comparisons,'negative_checks':rejects,'path_checks':closures,'reference_libraries':p['reference_libraries'],'complete_executable_conditional_paths':len(m['scenarios']),'universal_funding_enclosures':len(m['funding_ranges']),'source_target_reproduced':False,'full_report_semantic_acceptance':False,'independent_semantic_review':'pending','heldout':False,'empirical_business_response_verified':False,'seconds':round(time.monotonic()-start,2)};write_json(dest,result);print({'success':ok,'theorems':len(proofs),'comparisons':len(comparisons),'rejections':len(rejects),'paths':len(closures),'seconds':result['seconds']})
  if not ok:raise ValueError('Investment differential comparisons failed')
 finally:s.close()
if __name__=='__main__':main()
