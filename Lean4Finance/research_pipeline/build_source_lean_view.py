"""Build a standalone PDF/Lean reader from frozen source anchors and actual Lean files."""
from pathlib import Path
import base64,hashlib,json,re
from .store import Store,PROJECT,write_json
from .investment_chain_reading import build as read_chain,SID,PREFIX
from .generate_investment_chain import generate,MP
from .coverage import certificate

SOURCE_LABELS={'revenue27':'2027 财年收入预测','revenue28':'2028 财年收入预测','profit27':'2027 财年净利润预测','profit28':'2028 财年净利润预测','fcf28':'2028 财年自由现金流','capex28':'2028 财年资本支出','printedMargin28':'原表净利率','price':'报告中的参考股价','multiple':'CY27F 市盈率倍数','reportedTarget':'报告目标价（比较项）','managementGrowth':'管理层增长指引','largeThreshold':'大盘股 BUY 门槛','smallThreshold':'小盘股 BUY 门槛','marketCap':'报告中的市值'}
STAGE_LABELS={'sales':'收入实现','earnings':'净利润','cfo':'经营现金流','fcf':'自由现金流（并行分支）','alignedEarnings':'财年利润映射到日历年','earningsPerShare':'预测每股盈利','target':'正向目标价','expectedReturn':'条件总回报','buy':'BUY 条件'}
SPECIAL={'calibratedNetMargin':'净利率校准','calibratedCashConversion':'现金转化率校准','shareCountProxy':'股数代理','printedMarginGapPP':'原表净利率与校准值的差异','forwardTargetGap':'正向目标价与原报告的差异','quotedTargetUpside':'原报告目标价隐含的涨幅','naiveFiscalTarget':'不作期间转换的诊断','fundingCutoff':'资金实现率阈值','funding_cutoff_exact':'资金阈值的全称证明','forwardEPS':'带期间与股本口径的 EPS','reportPE':'带期间口径的估值倍数','inverseEPS':'反推 EPS（不能作为正向输入）','typed_forward_target':'类型化目标价与模型一致','quoted_target_not_dependency':'报告目标价不参与正向推导','capacityCounterexample':'需求增长不保证收入增长','marginCounterexample':'收入增长不保证利润增长','valuationCounterexample':'利润增长不保证目标价增长','cashCounterexample':'利润为正不保证现金流为正','ratingContextCounterexample':'相同回报、不同评级门槛'}
CORE_CONTEXT={
 'revenue':['structural_demand','capacity','conversion_condition'],
 'profit':['margin_recovery'], 'operatingCash':[], 'freeCash':[],
 'periodProfit':['pe_basis'], 'eps':['pe_basis'], 'priceTarget':['pe_basis'],
 'totalReturn':['total_return','price'], 'buyThreshold':['buy_threshold'],
 'buyCriterion':['buy_threshold','total_return'],
 'funding_zero':['conversion_condition'], 'readiness_zero':['conversion_condition'],
 'capacity_binds':['capacity'], 'revenue_nonnegative':['structural_demand'],
 'opportunity_monotone':['structural_demand','capacity','conversion_condition'],
 'funding_monotone':['conversion_condition'],
 'profit_monotone_fixed_margin':['margin_recovery'],
 'calendar_bridge_monotone':['pe_basis'],'fiscal_calendar_difference':['pe_basis'],
 'target_monotone_profit':['pe_basis'], 'return_monotone_target':['total_return'],
 'buy_iff_price_hurdle':['buy_threshold','total_return'],
 'opportunity_to_return_monotone':['structural_demand','capacity','conversion_condition','pe_basis','buy_threshold'],
 'funding_to_return_monotone':['conversion_condition','pe_basis','buy_threshold'],
 'funding_buy_iff':['conversion_condition','buy_threshold'],
 'rating_threshold_strict':['buy_threshold'],'other_horizon_unknown':['buy_threshold']}

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def declarations(path,module):
 lines=path.read_text().splitlines();starts=[]
 for i,line in enumerate(lines):
  match=re.match(r'^(def|theorem|structure|inductive)\s+([A-Za-z0-9_]+)',line)
  if match:starts.append((i,match.group(1),match.group(2)))
 result=[]
 for j,(start,kind,name) in enumerate(starts):
  end=starts[j+1][0] if j+1<len(starts) else len(lines)
  # Stop before the next declaration's documentation; preserve the exact code slice.
  for k in range(start+1,end):
   if lines[k].startswith(('/--','/-','end '+module)):end=k;break
  while end>start and not lines[end-1].strip():end-=1
  result.append({'id':module+'.'+name,'name':name,'declaration_kind':kind,'start_line':start+1,'end_line':end,'code':'\n'.join(lines[start:end]),'module':module})
 return result

def build_data(s):
 i,d=read_chain(s,True);m,ext=generate(s,True);cert=certificate(s,'investment_chain')
 if cert['status']!='current':raise ValueError('Investment certificate is not current')
 source=s.registry['sources'][SID];canonical=json.loads((s.root/source['canonical']['file']).read_text());logical=json.loads((s.root/source['logical']['file']).read_text());parent=json.loads((s.root/d['parent_file']).read_text());blocks={x['id']:x for x in logical['blocks']};claims={x['id'].split(':claim:')[-1]:x for x in parent['claims']};pages={p['number']:p for p in canonical['pages']};tokens={n:{t['index']:t for t in p['tokens']} for n,p in pages.items()}
 def rects(anchor):
  page=anchor['page'];indices=anchor.get('token_indices',[])
  if not indices and anchor.get('value_block'):indices=blocks[anchor['value_block']]['source_anchor'].get('token_indices',[])
  ts=[tokens[page][n] for n in indices]
  if not ts:return [anchor['bbox']] if anchor.get('bbox') else []
  groups=[]
  for t in sorted(ts,key=lambda t:(round(t['bbox'][1]/3),t['bbox'][0])):
   b=t['bbox']
   if not groups or abs(b[1]-groups[-1][1])>3 or b[0]-groups[-1][2]>16:groups.append(list(b))
   else:groups[-1]=[min(groups[-1][0],b[0]),min(groups[-1][1],b[1]),max(groups[-1][2],b[2]),max(groups[-1][3],b[3])]
  return groups
 def location(anchor,label,role):
  rs=rects(anchor);n=anchor['page'];p=pages[n]
  if not rs:raise ValueError('No source rectangle '+label)
  for x0,y0,x1,y1 in rs:
   if not (0<=x0<x1<=p['width'] and 0<=y0<y1<=p['height']):raise ValueError('Out-of-page source rectangle '+label)
  return {'page':n,'rects':rs,'label':label,'role':role}
 evidence={}
 for x in d['inputs']:
  key=x['key'];a=x['anchor'];loc=[location(a,SOURCE_LABELS[key],'value')]
  for field,label in [('row_block','指标行'),('column_block','年度列'),('fiscal_header_block','财年口径')]:
   if a.get(field):
    b=blocks[a[field]];loc.append(location(b['source_anchor'],label+' · '+b['text'],'context'))
  context_key={'multiple':'pe_basis','reportedTarget':'buy','managementGrowth':'growth_revision','largeThreshold':'buy_threshold','smallThreshold':'buy_threshold','price':'price_date'}.get(key)
  if context_key:loc.append(location(claims[context_key]['anchor'],'原句 · '+claims[context_key]['anchor']['source_quote'],'context'))
  evidence[key]={'id':key,'node':x['node'],'label':SOURCE_LABELS[key],'period':x['period'],'unit':x['unit'],'value':x['value'],'quote':a.get('raw_excerpt',a.get('source_quote',str(x['value']))),'locations':loc,'source_kind':'source_input'}
 for key,claim in claims.items():
  evidence['claim:'+key]={'id':'claim:'+key,'label':claim['anchor']['source_quote'],'quote':claim['anchor']['source_quote'],'period':None,'unit':None,'value':None,'source_kind':'narrative_context','locations':[location(claim['anchor'],claim['anchor']['source_quote'],'context')]}
 source_nodes={x['node']:x['key'] for x in d['inputs']};stepmap={x['id']:x for x in ext['steps']};assumptions={x['id']:x for x in ext['scenarios']}
 def footprint(node,seen=None):
  seen=set() if seen is None else seen
  if node in seen:raise ValueError('Cycle in viewer provenance '+node)
  if node in source_nodes:return {source_nodes[node]},set()
  if node in assumptions:return set(),{node}
  if node not in stepmap:raise ValueError('Unknown provenance node '+node)
  src=set();ass=set();seen=seen|{node}
  for parent_id in stepmap[node]['input_ids']:
   a,b=footprint(parent_id,seen);src|=a;ass|=b
  return src,ass
 modules=[('ReportModels.NVDAInvestment','ReportModels/NVDAInvestment.lean','研报实例'),('ResearchCore.InvestmentChain','ResearchCore/InvestmentChain.lean','共享规则')];entries=[];scenario_keys={x['key']:x['label'] for x in m['scenarios']}
 for module,path,title in modules:
  for e in declarations(PROJECT/path,module):
   name=e['name'];base=name.removesuffix('_checked');e.update(file=path,source_keys=[],assumption_ids=[],category='model',scenario='global',label=SPECIAL.get(base,name),note='项目定义或证明，没有逐字对应的研报原文。',mapping='none',curated=False)
   if module.startswith('ReportModels'):
    node=MP+base
    if name.startswith('src_') and name[4:] in evidence:
     key=name[4:];e.update(source_keys=[key],category='data',label=SOURCE_LABELS[key],mapping='direct',note='直接定位原文输入。数值存在不等于预测已被事实验证。',curated=True)
    elif node in stepmap:
     ss,aa=footprint(node);e.update(source_keys=sorted(ss),assumption_ids=sorted(aa),category='proof' if e['declaration_kind']=='theorem' else 'derived',mapping='inputs',note='高亮显示该计算使用的来源输入；计算结果和证明本身不是原文片段。',curated=not e['declaration_kind']=='theorem')
    elif name in ['forwardEPS','typed_forward_target','inverseEPS','reportPE']:
     ss,aa=footprint(MP+'baseline_earningsPerShare') if name in ['forwardEPS','typed_forward_target'] else ({'reportedTarget','multiple'},set()) if name=='inverseEPS' else ({'multiple'},set())
     e.update(source_keys=sorted(ss),assumption_ids=sorted(aa),category='proof' if e['declaration_kind']=='theorem' else 'derived',mapping='inputs',note='类型化模型或反推诊断。未来 EPS/稀释股数的补充口径不属于原文独立输入。',curated=True)
    elif name=='funding_cutoff_exact' or re.match(r'(robustBuy|crossing|robustNotBuy)_(all_funding_enclosed|classification)$',name):
     ss,aa=footprint(MP+'fundingCutoff');e.update(source_keys=sorted(ss),assumption_ids=sorted(aa),category='proof',mapping='inputs',note='全称性质引用模型输入。研报没有写出这个定理；区间和补充前提是声明的情景。',curated=True)
    elif name.endswith('Counterexample') or name=='quoted_target_not_dependency':
     e.update(category='constructed',curated=True,note='构造反例或项目性质。例子中的数字和命题不来自 PDF，因而不伪造原文高亮。')
    for key,label in scenario_keys.items():
     if name.startswith(key+'_') or name in [key+'Inputs',key+'Trace']:
      e['scenario']=key
      suffix=base[len(key)+1:] if base.startswith(key+'_') else ''
      e['label']=STAGE_LABELS.get(suffix, '情景输入' if name.endswith('Inputs') else '完整计算链' if name.endswith('Trace') else '情景前提与执行证明')
      if e['declaration_kind']=='theorem':e['label']+=' · 证明'
      if not e['source_keys']:
       ss=set();aa=set()
       for stage in next(x for x in m['scenarios'] if x['key']==key)['stages']:
        a,b=footprint(stage['node']);ss|=a;aa|=b
       e.update(source_keys=sorted(ss),assumption_ids=sorted(aa),category='proof' if e['declaration_kind']=='theorem' else 'derived',mapping='inputs',note='情景由原文输入与补充假设共同构成；高亮仅指向可定位的来源输入。',curated=e['declaration_kind']!='theorem')
      break
   else:
    keys=CORE_CONTEXT.get(name,[]);e.update(source_keys=['claim:'+k for k in keys],category='proof' if e['declaration_kind']=='theorem' else 'model',mapping='context' if keys else 'none',note='共享数学规则或性质由项目建模并证明。若有高亮，只表示相关原文语境，不表示公式是研报逐字给出的。',curated=True)
   e['source_pages']=sorted({l['page'] for k in e['source_keys'] for l in evidence[k]['locations']});entries.append(e)
 checks=cert['result'];result={'schema_version':'1.0','source_id':SID,'title':'NVIDIA Corp','subtitle':source['title'],'publisher':'DBS Group Research','source_date':'2026-11-18','pdf_sha256':source['active_sha256'],'pages':[{'number':p['number'],'width':p['width'],'height':p['height']} for p in canonical['pages']],'modules':[{'id':a,'file':b,'title':c,'sha256':sha(PROJECT/b),'source':(PROJECT/b).read_text()} for a,b,c in modules],'entries':entries,'evidence':evidence,'assumptions':assumptions,'scenario_labels':scenario_keys,'input_count':len(d['inputs']),'proof_count':len(checks['proof_axioms']),'verification_current':True,'reading_sha256':i['sha256'],'binding_policy':'Direct values use source anchors; derived results use declared transitive inputs; rules and constructed examples do not invent literal source matches.'}
 return result,s.root/s.active_snapshot(SID)['file']

def build(s):
 data,pdf=build_data(s);ui=PROJECT/'research_pipeline/source_lean_ui';vendor=PROJECT/'vendor/pdfjs-4.10.38';b64=lambda path:base64.b64encode(path.read_bytes()).decode()
 payload={'data':data,'pdf':b64(pdf),'pdfjs':b64(vendor/'pdf.min.mjs'),'worker':b64(vendor/'pdf.worker.min.mjs'),'pdfjsVersion':'4.10.38','pdfjsLicense':(vendor/'LICENSE').read_text()}
 from .revision_view import build_cases
 payload['cases']=build_cases(s,declarations)
 from .thesis_view import attach_reader
 attach_reader(payload,s,declarations)
 from .source_audit_view import attach_reader as attach_source_audit
 attach_source_audit(payload,s,declarations)
 from .november_view import attach as attach_november
 attach_november(payload,s,declarations)
 html=(ui/'index.html').read_text().replace('__CSS__',(ui/'viewer.css').read_text()).replace('__APP__',(ui/'viewer.js').read_text()).replace('__PAYLOAD__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
 out=s.root/'source_lean.html';out.write_text(html);mapping=s.root/'source_lean_map.json';write_json(mapping,data)
 write_json(s.root/'verification/source_lean_build.json',{'success':True,'source_id':SID,'pdf_sha256':sha(pdf),'html_sha256':sha(out),'map_sha256':sha(mapping),'entries':len(data['entries']),'source_inputs':data['input_count'],'page_count':len(data['pages']),'pdf_embedded_byte_for_byte':True,'runtime_external_dependencies':False,'source_Lean_files_modified':False,'standalone':True,'report_count':1+len(payload['cases']),'additional_cases':{k:dict(module=v['data']['modules'][0]['id'],entries=len(v['data']['entries']),source=v['data']['source_sha256']) for k,v in payload['cases'].items()}})
 return {'file':str(out),'bytes':out.stat().st_size,'entries':len(data['entries'])}
if __name__=='__main__':
 s=Store()
 try:print(build(s))
 finally:s.close()
