"""Bind the NVIDIA investment chain to one English company report and explicit assumptions."""
from pathlib import Path
import json,hashlib
from .store import Store,PROJECT,write_json
from .freshness import reading_is_current
from .interpret_remaining_dbs import build as parent_reading
from .interpret_pdf_bundle import anchor,q
SID='dbs-nvidia-2026-11-18';PREFIX=SID+':investment:'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ASSUMPTIONS={
'realization':'收入机会与产能均以基准价格下的百万美元衡量。资金、部署、价格因子是显式聚合情景参数，不是原文已估计的因果系数。',
'forecast_anchor':'基准采用报告FY2028收入预测733933。基准情景机会与产能相等、实现因子为1；这是对报告预测的条件展开，不是从定性需求论断独立预测收入。',
'profit_bridge':'用报告净利润/收入校准净利率，并假设情景内该比率不变。原表另列54.3%，与此比率有差异，单独保留。净利润还须假设归属于所用普通股口径。',
'cash_bridge':'假设报告FCF采用CFO−CAPEX定义，用(FCF+CAPEX)/净利润校准现金转化率；情景中固定该比例。未独立取得分析师现金流底稿。FCF并行展示，不伪装成原报告的DCF估值。',
'calendar_bridge':'明确选择FY Jan日历桥：CY2027包含FY2027的1个月和FY2028的11个月；假定各财年利润逐月均匀，因此权重1/12和11/12。这不是原文已给出的CY27F EPS。',
'share_bridge':'以同页市值3031.17十亿美元/股价125.53推导当期股数代理，并显式假设它可作为目标期间加权稀释股数，另设稀释因子。该代理不是独立披露的未来稀释股数。',
'multiple':'基准使用原文13x CY27F P/E。倍数压缩情景另行声明；报告目标价200只用于比较，不能进入正向预测输入。',
'rating':'采用原文12个月BUY条件，明确选择large-cap分支(严格大于10%)；small-cap分支为严格大于15%。不满足BUY不自动等于SELL或HOLD。',
'dividend':'示例股息设为0，是构造假设而非原文实际股息预测。若要视作总回报下界，须额外假设该期间现金股息非负且口径匹配。',
'time':'该文件首次抓取日期晚于标题日期。历史时点计算必须通过抓取可用日期和报价日期门禁；当前条件演示使用已取得快照及原文旧报价，不表示当前市场建议或当时可得信息。',
'uncertainty':'区间是声明的情景范围，不是统计置信区间。固定其他参数时对整个资金因子区间证明包络与评级稳定性；跨参数变化须另行验算。'}
def build(s,check=False):
 idx=parent_reading(s,SID,True)
 if not reading_is_current(s,idx):raise ValueError('Stale company report reading')
 d=json.loads((s.root/idx['file']).read_text());src=s.registry['sources'][SID]
 if src.get('language')!='en' or src.get('subject_scope')!='nvidia_company':raise ValueError('Outside English NVIDIA company scope')
 claims={x['id'].split(':claim:')[-1]:x for x in d['claims']};regions={x['name']:x for x in d['regions']};by={x['id']:x for x in d['cells']};inputs=[];cells=[]
 for key,metric,year in [('revenue27','revenue',2027),('revenue28','revenue',2028),('profit27','net_profit',2027),('profit28','net_profit',2028),('fcf28','free_cash_flow',2028),('capex28','capital_expenditure',2028),('printedMargin28','net_margin',2028)]:
  c=by[f'{SID}:cell:{metric}:{year}']
  if c['fiscal_header']!='FY Jan' or not c['period'].endswith('(F)'):raise ValueError('Forecast/fiscal context changed')
  inputs.append({'key':key,'node':c['id'],'value':c['value'],'unit':c['unit'],'role':c['role'],'period':c['period'],'anchor':c['anchor'],'basis':'source_forecast_not_verified_actual'})
 for key,claim,quote,value,unit,period in [('price','price','125.53','125.53','USD_per_share','2026-11-20 quote'),('multiple','pe_basis','13x','13','multiple','CY27F'),('reportedTarget','buy','USD200','200','USD_per_share','12-month target'),('managementGrowth','growth_revision','c.75%','75','percent','FY28 reported management guidance'),('largeThreshold','buy_threshold','>10%','10','percent','12 months'),('smallThreshold','buy_threshold','>15%','15','percent','12 months')]:
  claim_obj=claims[claim];region=next(x for x in d['regions'] if x['id']==claim_obj['anchor']['region_id']);a=anchor(region,quote);cell={'id':PREFIX+'cell:'+key,'raw_value':quote,'value':q(value),'unit':unit,'period':period,'role':'source_literal_not_truth_certificate','anchor':a};cells.append(cell);inputs.append({'key':key,'node':cell['id'],'value':cell['value'],'unit':unit,'period':period,'role':cell['role'],'anchor':a,'basis':'source_literal','approximate':key=='managementGrowth'})
 a=anchor(regions['sidebar'],'Market Cap (USDbn) 3031.17');cell={'id':PREFIX+'cell:marketCap','raw_value':a['raw_excerpt'],'value':q('3031.17'),'unit':'USD_billion','period':'same-page quote context','role':'source_market_quote_not_independently_verified','anchor':a};cells.append(cell);inputs.append({'key':'marketCap','node':cell['id'],'value':cell['value'],'unit':cell['unit'],'period':cell['period'],'role':cell['role'],'anchor':a,'basis':'source_literal'})
 snap=s.active_snapshot(SID);observed=int(snap['retrieved_at'][:10].replace('-',''))
 originals=[{'id':'demand_to_revenue','source_claims':['structural_demand','capacity','backlog','conversion_condition'],'formalization':'Opportunity and capacity provide a conditional upper opportunity, while funding and readiness can reduce realization.','status':'conditional_support_not_logical_implication'}, {'id':'revenue_to_profit','source_claims':['margin_recovery'],'formalization':'Gross-margin recovery does not specify net profit response; net margin, expenses, tax and attribution must be supplied.','status':'missing_causal_profit_bridge'}, {'id':'profit_to_target','source_claims':['pe_basis','buy','methodology'],'formalization':'Target = CY27F EPS ×13; CY27F EPS, future diluted shares and calendar bridge are not independently supplied.','status':'original_forward_reproduction_incomplete'}, {'id':'target_to_rating','source_claims':['buy_threshold','total_return','price','price_date','header_date'],'formalization':'BUY is a strict total-return hurdle with cap class, horizon, dividends and information timing.','status':'conditional_rating_not_realised_return'}]
 data={'source_id':SID,'source_sha256':src['active_sha256'],'reading_sha256':idx['sha256'],'parent_file':idx['file'],'inputs':inputs,'cells':cells,'source_claims':[claims[k] for k in ['structural_demand','capacity','backlog','conversion_condition','execution_condition','pe_basis','buy','margin_recovery','neocloud_risk','competition','price_date','header_date','total_return','buy_threshold','methodology','forecast_uncertainty']],'original_chain':originals,'assumptions':ASSUMPTIONS,'time':{'header_date':20261118,'quote_date':20261120,'first_observed_date':observed,'analysis_date':20261210,'historical_availability_authenticated':False,'date_granularity':'day; intraday ordering not claimed'},'visual_inputs':d['visual_reading_inputs'],'source_only_missing':['independently supplied CY27F EPS','forecast weighted-average diluted shares','fiscal/calendar mapping and within-year seasonality','quantified business realization and profit response','matched dividend horizon and cap classification','authenticated report-date availability'],'source_target_reproduced':False,'independent_semantic_review':'pending','heldout':False,'reader_sha256':digest(Path(__file__))}
 blob=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode();h=hashlib.sha256(blob).hexdigest();rel=f'investment_chain/reading-{h}.json';i={'source_id':SID,'file':rel,'sha256':h,'parent_reading_sha256':idx['sha256'],'input_count':len(inputs),'assumption_count':len(ASSUMPTIONS)};ip=s.root/'investment_chain_reading_index.json'
 if check:
  if (s.root/rel).read_bytes()!=blob or json.loads(ip.read_text())!=i:raise ValueError('Investment reading drift')
 else:write_json(s.root/rel,data);write_json(ip,i)
 return i,data
if __name__=='__main__':
 s=Store()
 try:print(build(s)[0])
 finally:s.close()
