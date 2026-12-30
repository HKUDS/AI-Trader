"""Generate a complete conditional investment path and its source/assumption graph."""
from fractions import Fraction as F
from pathlib import Path
import json,hashlib,re
from .store import Store,PROJECT,write_json
from .investment_chain_reading import build,digest,SID,PREFIX,ASSUMPTIONS
from .interpret_pdf_bundle import q
MP=PREFIX+'model:'
def frac(x):return F(x['numerator'],x['denominator']) if isinstance(x,dict) else F(x)
def rat(x):
 x=F(x);return f'({x.numerator} : ℚ)' if x.denominator==1 else f'({x.numerator}/{x.denominator} : ℚ)'
def js(x):return json.dumps(x,ensure_ascii=False)
FIELDS=['opportunity','capacity','funding','readiness','pricing','netMargin','cashConversion','capex','priorProfit','priorWeight','dilutedShares','pe','referencePrice','dividend']
TRACE_FIELDS=['sales','earnings','cfo','fcf','alignedEarnings','earningsPerShare','target','expectedReturn']
def values(reading,protocol,changes):
 expected_units={**{k:'USD_million' for k in ['revenue27','revenue28','profit27','profit28','fcf28','capex28']},'marketCap':'USD_billion','price':'USD_per_share','reportedTarget':'USD_per_share','multiple':'multiple',**{k:'percent' for k in ['printedMargin28','managementGrowth','largeThreshold','smallThreshold']}}
 for item in reading['inputs']:
  if item['key'] not in expected_units or item['unit']!=expected_units[item['key']]:raise ValueError('Input unit mismatch: '+item['key'])
 if {x['key'] for x in reading['inputs']}!=set(expected_units):raise ValueError('Input population mismatch')
 x={v['key']:frac(v['value']) for v in reading['inputs']}
 m={'opportunity':x['revenue28'],'capacity':x['revenue28'],'funding':F(1),'readiness':F(1),'pricing':F(1),'netMargin':x['profit28']/x['revenue28'],'cashConversion':(x['fcf28']+x['capex28'])/x['profit28'],'capex':x['capex28'],'priorProfit':x['profit27'],'priorWeight':F(protocol['calendar_weight']),'dilutedShares':x['marketCap']*1000/x['price'],'pe':x['multiple'],'referencePrice':x['price'],'dividend':F(protocol['dividend'])}
 for k,v in changes.items():
  if k not in ['funding','readiness','pricing','netMargin','pe','dilution','opportunityMultiplier','managementGrowth']:raise ValueError('Unsupported scenario override '+k)
  if k in FIELDS:m[k]=F(v)
  elif k=='dilution':m['dilutedShares']*=F(v)
  elif k=='opportunityMultiplier':m['opportunity']*=F(v)
  elif k=='managementGrowth':m['opportunity']=m['capacity']=x['revenue27']*(1+x['managementGrowth']/100)
  else:raise ValueError('Unknown scenario change '+k)
 return m
def evaluate(m):
 r=min(m['opportunity'],m['capacity'])*m['funding']*m['readiness']*m['pricing'];n=r*m['netMargin'];c=n*m['cashConversion'];aligned=m['priorWeight']*m['priorProfit']+(1-m['priorWeight'])*n;e=aligned/m['dilutedShares'];t=e*m['pe'];ret=100*((t+m['dividend'])/m['referencePrice']-1)
 return dict(zip(TRACE_FIELDS,[r,n,c,c-m['capex'],aligned,e,t,ret]))
def generate(s,check=False):
 i,d=build(s,True);pp=PROJECT/'research_v2/investment_chain_protocol.json';p=json.loads(pp.read_text())
 if p['reading_sha256']!=i['sha256']:raise ValueError('Protocol input hash drift')
 inputs={x['key']:x for x in d['inputs']};number=lambda k:frac(inputs[k]['value']);nodes=[];steps=[];edges=[];cases=[];outputs=[];thms=[];defs=[]
 lines=['module','public import ResearchCore.InvestmentChain','@[expose] public section','set_option autoImplicit false','namespace ReportModels.NVDAInvestment','open ResearchCore.InvestmentChain ResearchCore.Finance']
 for key,x in inputs.items():lines.append(f'def src_{key} : ℚ := {rat(frac(x["value"]))}');defs.append('src_'+key)
 def theorem(name,body):lines.append('theorem '+name+' '+body);thms.append('ReportModels.NVDAInvestment.'+name)
 def output(name,kind,expr,value,parents,assumptions,unfold=()):
  lines.append(f'def {name} : '+('ℚ' if kind=='rat' else 'Bool')+' := '+expr);expected=q(value) if kind=='rat' else bool(value);theorem(name+'_checked',': '+name+' = '+(rat(value) if kind=='rat' else str(bool(value)).lower())+' := by norm_num ['+','.join([name]+defs+list(unfold))+']');outputs.append({'id':name,'type':kind,'expression':name,'expected':expected,'basis':'conditional_model_or_explicit_counterexample'});steps.append({'id':MP+name,'kind':'computed_'+kind,'input_ids':parents,'value':expected,'assumptions':[ASSUMPTIONS[k] for k in assumptions],'lean_declaration':'ReportModels.NVDAInvestment.'+name,'lean_theorem':'ReportModels.NVDAInvestment.'+name+'_checked','source_truth':'not_certified'})
 def src(*keys):return [inputs[k]['node'] for k in keys]
 def assumption(key,text,value=None):
  node=PREFIX+'assumption:'+key;nodes.append({'id':node,'role':'explicit_model_assumption','text':text,'value':q(value) if value is not None else None,'empirical_verification':'not_performed'});return node
 a_weight=assumption('calendarWeight',ASSUMPTIONS['calendar_bridge'],F(p['calendar_weight']));a_div=assumption('dividend',ASSUMPTIONS['dividend'],F(p['dividend']));a_shares=assumption('shareProxy',ASSUMPTIONS['share_bridge']);a_cap=assumption('capClass',ASSUMPTIONS['rating']);a_cash=assumption('cashDefinition',ASSUMPTIONS['cash_bridge']);a_profit=assumption('profitResponse',ASSUMPTIONS['profit_bridge'])
 output('calibratedNetMargin','rat','src_profit28/src_revenue28',number('profit28')/number('revenue28'),src('profit28','revenue28'),['profit_bridge'])
 output('calibratedCashConversion','rat','(src_fcf28+src_capex28)/src_profit28',(number('fcf28')+number('capex28'))/number('profit28'),src('fcf28','capex28','profit28'),['cash_bridge'])
 output('shareCountProxy','rat','src_marketCap*1000/src_price',number('marketCap')*1000/number('price'),src('marketCap','price')+[a_shares],['share_bridge'])
 output('printedMarginGapPP','rat','100*calibratedNetMargin-src_printedMargin28',100*number('profit28')/number('revenue28')-number('printedMargin28'),[MP+'calibratedNetMargin']+src('printedMargin28'),['profit_bridge'],['calibratedNetMargin_checked'])
 common_unfold=['compute','revenue','profit','operatingCash','freeCash','periodProfit','eps','priceTarget','totalReturn','buyCriterion','buyThreshold','Valid','checked','calibratedNetMargin_checked','calibratedCashConversion_checked','shareCountProxy_checked']
 for scenario in p['scenarios']:
  key=scenario['key'];changes=scenario['changes'];m=values(d,p,changes);v=evaluate(m);nm=key+'Inputs';trace=key+'Trace';ass=assumption(key,scenario['label']+'；'+json.dumps(changes,ensure_ascii=False)+'。'+ASSUMPTIONS['realization'])
  refs={'opportunity':'src_revenue28','capacity':'src_revenue28','funding':'1','readiness':'1','pricing':'1','netMargin':'calibratedNetMargin','cashConversion':'calibratedCashConversion','capex':'src_capex28','priorProfit':'src_profit27','priorWeight':rat(F(p['calendar_weight'])),'dilutedShares':'shareCountProxy','pe':'src_multiple','referencePrice':'src_price','dividend':rat(F(p['dividend']))}
  for k,z in changes.items():
   if k in FIELDS:refs[k]=rat(F(z))
   elif k=='dilution':refs['dilutedShares']='shareCountProxy*'+rat(F(z))
   elif k=='opportunityMultiplier':refs['opportunity']='src_revenue28*'+rat(F(z))
   elif k=='managementGrowth':refs['opportunity']=refs['capacity']='src_revenue27*(1+src_managementGrowth/100)'
  lines.append('def '+nm+' : Inputs := {'+','.join(k+':='+refs[k] for k in FIELDS)+'}');defs.append(nm);lines.append('def '+trace+' : Trace := compute '+nm+' .large 12');defs.append(trace)
  theorem(key+'_well_formed',': Valid '+nm+' := by norm_num ['+','.join(defs+common_unfold)+']')
  theorem(key+'_checked_path',': checked '+nm+' .large 12 = some '+trace+' := by simp [checked,'+key+'_well_formed,'+trace+']')
  prefix=key+'_' ;stage_ids={f:MP+prefix+f for f in TRACE_FIELDS}
  source_opp=src('revenue27','managementGrowth') if changes.get('managementGrowth') else src('revenue28')
  dep={
   'sales':source_opp+[ass],
   'earnings':[stage_ids['sales'],a_profit,ass]+([] if 'netMargin' in changes else [MP+'calibratedNetMargin']),
   'cfo':[stage_ids['earnings'],MP+'calibratedCashConversion',a_cash],
   'fcf':[stage_ids['cfo']]+src('capex28'),
   'alignedEarnings':[stage_ids['earnings'],a_weight]+src('profit27'),
   'earningsPerShare':[stage_ids['alignedEarnings'],MP+'shareCountProxy',a_shares,ass],
   'target':[stage_ids['earningsPerShare'],ass]+([] if 'pe' in changes else src('multiple')),
   'expectedReturn':[stage_ids['target'],a_div]+src('price')}
  stages=[]
  for field in TRACE_FIELDS:
   output(prefix+field,'rat',trace+'.'+field,v[field],dep[field],['realization','forecast_anchor','profit_bridge','cash_bridge','calendar_bridge','share_bridge','multiple','dividend'],common_unfold);stages.append({'stage':field,'node':stage_ids[field],'value':q(v[field]),'inputs':dep[field]})
  output(prefix+'buy','bool',trace+'.buy == some true',v['expectedReturn']>number('largeThreshold'),[stage_ids['expectedReturn'],a_cap]+src('largeThreshold'),['rating','time','dividend'],common_unfold)
  cases.append({'key':key,'label':scenario['label'],'changes':changes,'inputs':{k:q(z) for k,z in m.items()},'stages':stages,'conditional_buy':v['expectedReturn']>number('largeThreshold'),'published_rating_reproduced':False})
  for claim in ['structural_demand','capacity','conversion_condition']:edges.append({'kind':'supports_candidate','from':SID+':claim:'+claim,'to':ass})
  edges.append({'kind':'compares_with','from':stage_ids['target'],'to':inputs['reportedTarget']['node']})
 base=values(d,p,{});basev=evaluate(base);tim=d['time'];obs=tim['first_observed_date'];qd=tim['quote_date'];ad=p['analysis_date'];hd=tim['header_date']
 for name,shares,weight,ack,date,expected in [('sourceOnly', 'none','none','false',ad,False),('missingShares','none','some (1/12)','true',ad,False),('missingCalendar','some shareCountProxy','none','true',ad,False),('unattested','some shareCountProxy','some (1/12)','false',ad,False),('headerDate','some shareCountProxy','some (1/12)','true',hd,False),('declaredScenario','some shareCountProxy','some (1/12)','true',ad,True)]:
  output(name+'Available','bool',f'(resolve baselineInputs ({shares}) ({weight}) {ack} {obs} {qd} {date} .large 12).isSome',expected,src('price')+[a_weight,a_shares],['calendar_bridge','share_bridge','time'],common_unfold+['resolve'])
 output('quotedTargetUpside','rat','totalReturn src_reportedTarget src_price 0',100*(number('reportedTarget')/number('price')-1),src('reportedTarget','price'),['rating','dividend','time'],['totalReturn'])
 output('forwardTargetGap','rat','baseline_target-src_reportedTarget',basev['target']-number('reportedTarget'),[MP+'baseline_target']+src('reportedTarget'),['calendar_bridge','share_bridge','multiple'],['baseline_target_checked'])
 output('naiveFiscalTarget','rat','src_profit28/shareCountProxy*src_multiple',number('profit28')/base['dilutedShares']*number('multiple'),src('profit28','multiple')+[MP+'shareCountProxy'],['calendar_bridge','share_bridge'],['shareCountProxy_checked'])
 slope=(1-base['priorWeight'])*base['opportunity']*base['readiness']*base['pricing']*base['netMargin']/base['dilutedShares']*base['pe'];fixed=base['priorWeight']*base['priorProfit']/base['dilutedShares']*base['pe'];hurdle=(base['referencePrice']*(1+number('largeThreshold')/100)-base['dividend']-fixed)/slope
 output('fundingCutoff','rat','(baselineInputs.referencePrice*(1+src_largeThreshold/100)-baselineInputs.dividend-fixedTargetPart baselineInputs)/fundingTargetSlope baselineInputs',hurdle,src('largeThreshold','price','profit27','profit28','revenue28','multiple')+[MP+'shareCountProxy',a_weight,a_shares],['realization','profit_bridge','calendar_bridge','share_bridge','rating'],common_unfold+['fixedTargetPart','fundingTargetSlope'])
 theorem('funding_cutoff_exact','(f : ℚ) : src_largeThreshold < (compute {baselineInputs with funding:=f} .large 12).expectedReturn ↔ fundingCutoff < f := by\n  exact funding_buy_iff baselineInputs f src_largeThreshold .large 12 (by norm_num ['+','.join(defs+common_unfold)+']) (by norm_num ['+','.join(defs+common_unfold+['fundingTargetSlope'])+'])')
 ranges=[]
 for row in p['funding_ranges']:
  key=row['key'];lo=F(row['lower']);hi=F(row['upper']);lv=evaluate({**base,'funding':lo})['expectedReturn'];hv=evaluate({**base,'funding':hi})['expectedReturn'];threshold=number('largeThreshold');cls='buy' if lv>threshold else 'notBuy' if hv<=threshold else 'unresolved'
  for suffix,f,vv in [('Lower',lo,lv),('Upper',hi,hv)]:output(key+suffix,'rat',f'(compute {{baselineInputs with funding:={rat(f)}}} .large 12).expectedReturn',vv,[MP+'baseline_expectedReturn',assumption(key+suffix,ASSUMPTIONS['uncertainty'],f)],['uncertainty'],common_unfold)
  theorem(key+'_all_funding_enclosed',f'(f : ℚ) (hl : {rat(lo)}≤f) (hu : f≤{rat(hi)}) : {key}Lower≤(compute {{baselineInputs with funding:=f}} .large 12).expectedReturn ∧ (compute {{baselineInputs with funding:=f}} .large 12).expectedReturn≤{key}Upper := by\n  constructor\n  · apply funding_to_return_monotone baselineInputs {rat(lo)} f <;> (first | exact hl | norm_num ['+','.join(defs+common_unfold)+f'])\n  · apply funding_to_return_monotone baselineInputs f {rat(hi)} <;> (first | exact hu | norm_num ['+','.join(defs+common_unfold)+'])')
  theorem(key+'_classification',f': classifyRange {key}Lower {key}Upper src_largeThreshold = RobustRating.{cls} := by norm_num [classifyRange,{key}Lower_checked,{key}Upper_checked,src_largeThreshold]')
  output(key+'BuyCertified','bool',f'classifyRange {key}Lower {key}Upper src_largeThreshold == RobustRating.buy',cls=='buy',[MP+key+'Lower',MP+key+'Upper']+src('largeThreshold'),['uncertainty','rating'],['classifyRange',key+'Lower_checked',key+'Upper_checked'])
  ranges.append({'key':key,'funding_bounds':[q(lo),q(hi)],'return_bounds':[q(lv),q(hv)],'classification':cls,'universal_enclosure_theorem':'ReportModels.NVDAInvestment.'+key+'_all_funding_enclosed'})
 # Counterexamples refute omitted-premise translations, not a claim that the report made them.
 controls=[('capacityCounterexample','(100:ℚ)<200 ∧ revenue 100 100 1 1 1 = revenue 200 100 1 1 1',['revenue']),('marginCounterexample','(100:ℚ)<120 ∧ profit 120 (3/10) < profit 100 (1/2)',['profit']),('valuationCounterexample','(100:ℚ)<120 ∧ priceTarget (eps 120 20) 10 < priceTarget (eps 100 10) 20',['priceTarget','eps']),('cashCounterexample','(0:ℚ)<100 ∧ freeCash (operatingCash 100 (1/2)) 60 < 0',['freeCash','operatingCash']),('ratingContextCounterexample','buyCriterion .large 12 12 = some true ∧ buyCriterion .small 12 12 = some false',['buyCriterion','buyThreshold'])]
 for name,prop,unfold in controls:theorem(name,': '+prop+' := by norm_num ['+','.join(unfold)+']')
 lines += ['def forwardEPS : EPS "NVDA" "CY2027" "declared diluted-share proxy" .usd .businessDerived := ⟨baselineTrace.earningsPerShare⟩','def reportPE : Multiple "NVDA" "CY2027" "declared diluted-share proxy" .usd := ⟨src_multiple⟩','def inverseEPS : EPS "NVDA" "CY2027" "declared diluted-share proxy" .usd .targetInversion := ⟨src_reportedTarget/src_multiple⟩']
 theorem('typed_forward_target',': typedTarget forwardEPS reportPE = baselineTrace.target := by rfl')
 theorem('quoted_target_not_dependency','(a b : ℚ) : (compareReported baselineInputs .large 12 a).computed = (compareReported baselineInputs .large 12 b).computed := reported_target_cannot_change_forward_model _ _ _ _ _')
 lines.append('end ReportModels.NVDAInvestment')
 ev=['module','import ReportModels.NVDAInvestment','public meta import ReportModels.NVDAInvestment','public meta import ResearchCore.InvestmentChain','public meta import ResearchCore.Finance','open ReportModels.NVDAInvestment','def emitRat (k : String) (v : ℚ) : IO Unit := IO.println s!"RAT|{k}|{v.num}|{v.den}"','def emitBool (k : String) (v : Bool) : IO Unit := IO.println s!"BOOL|{k}|{v}"']+['#eval '+('emitRat' if o['type']=='rat' else 'emitBool')+' '+js(o['id'])+' ('+o['expression']+')' for o in outputs]
 files={'ReportModels/NVDAInvestment.lean':'\n'.join(lines)+'\n','corpus/nvidia/verification/NVDAInvestmentEval.lean':'\n'.join(ev)+'\n'}
 for file,txt in files.items():
  if check:
   if (PROJECT/file).read_text()!=txt:raise ValueError('Generated investment code drift '+file)
  else:(PROJECT/file).write_text(txt)
 m={'source_id':SID,'reading_sha256':i['sha256'],'parent_reading_sha256':i['parent_reading_sha256'],'protocol_sha256':digest(pp),'source_theorems':thms,'outputs':outputs,'scenarios':cases,'funding_ranges':ranges,'funding_cutoff':q(hurdle),'files':{k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()},'all_declared_scenario_stages_executable':True,'source_target_reproduced':False,'independent_semantic_review':'pending','heldout':False,'source_only_complete':False,'repair_kind':'explicit conditional model and guarded interpretation, not a correction of original source values'};path=s.root/'investment_chain_model_manifest.json'
 if check:
  if json.loads(path.read_text())!=m:raise ValueError('Investment model manifest drift')
 else:write_json(path,m)
 ext={'kind':'investment_chain_extension','source_id':SID,'reading_sha256':i['parent_reading_sha256'],'cells':d['cells'],'scenarios':nodes,'steps':steps,'edges':edges,'scope':'Complete conditional business/earnings/calendar/EPS/PE/BUY path with a parallel FCF branch; original input gaps remain explicit.','input_dependencies':{'investment_chain_model_manifest.json':digest(path),'investment_chain_reading_index.json':digest(s.root/'investment_chain_reading_index.json'),i['file']:i['sha256']}}
 ep=s.root/'interpretation_extensions/investment_chain.json'
 if check:
  if json.loads(ep.read_text())!=ext:raise ValueError('Investment graph extension drift')
 else:write_json(ep,ext)
 return m,ext
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();s=Store()
 try:
  m,_=generate(s,a.check);print({'theorems':len(m['source_theorems']),'outputs':len(m['outputs']),'scenarios':len(m['scenarios'])})
 finally:s.close()
