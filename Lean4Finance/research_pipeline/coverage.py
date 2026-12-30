"""Coverage restricted to reviewed English NVIDIA company-report identities."""
import hashlib,json
from .store import Store,PROJECT,write_json,now
from .freshness import reading_is_current,batch_is_current,argument_certificate_is_current

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def optional(s,path):
 p=s.root/path
 return json.loads(p.read_text()) if p.exists() else None

def certificate(s,name):
 result=optional(s,'verification/'+name+'_result.json');current=False
 try:
  if not result or not result.get('success'):return {'file':'verification/'+name+'_result.json','status':'not_available','result':result}
  maps=['files','generated_files','generated_file_hashes','core_hashes','core_file_hashes','kernel_file_hashes'];current=all(digest(PROJECT/f)==h for key in maps for f,h in result.get(key,{}).items())
  if name=='finance':
   idx=optional(s,'interpretations/DBS26/index.json');current=current and reading_is_current(s,idx) and result['interpretation_sha256']==idx['sha256'] and digest(PROJECT/'ReportModels/DBS26.lean')==result['code_sha256'] and digest(PROJECT/'ResearchCore/Finance.lean')==result['shared_core_sha256']
  elif name=='engine':
   idx=optional(s,'interpretations/psr-9f3c11be892d/index.json');current=current and reading_is_current(s,idx) and result['reading_sha256']==idx['sha256'] and result['protocol_sha256']==digest(PROJECT/'research_v2/engine_protocol.json')
  elif name in ['phillip','strategy']:
   idx=optional(s,name+'_reading_index.json');key='reading_batch_sha256' if name=='phillip' else 'reading_index_sha256';current=current and batch_is_current(s,idx) and result[key]==digest(s.root/(name+'_reading_index.json')) and result['protocol_sha256']==digest(PROJECT/('research_v2/'+name+'_protocol.json'))
  elif name=='argument_graph':current=argument_certificate_is_current(s,result)
  elif name=='investment_chain':
   from .generate_investment_chain import generate
   m,_=generate(s,True)
   current=current and result['reading_sha256']==m['reading_sha256'] and result['protocol_sha256']==m['protocol_sha256'] and result['manifest_sha256']==digest(s.root/'investment_chain_model_manifest.json') and result['verifier_sha256']==digest(PROJECT/'research_pipeline/verify_investment_chain.py')
  elif name=='company_revisions':
   from .verify_company_revisions import current as revision_current
   current=current and revision_current(s,result)
  elif name=='thesis':
   from .verify_thesis import current as thesis_current
   current=current and thesis_current(s,result)
  elif name=='structure':
   from .generate_structure import generate,eligible_sources
   generate(s,eligible_sources(s),True);current=current and result.get('manifest_sha256')==digest(s.root/'structure_manifest.json')
 except (KeyError,OSError,ValueError,TypeError,StopIteration):current=False
 return {'file':'verification/'+name+'_result.json','status':'current' if current else 'stale','result':result}

def build(s):
 rows=[];units=pages=blocks=0
 for sid,src in s.registry['sources'].items():
  if src.get('kind')!='report':continue
  if (src.get('canonical') and src.get('language')!='en') or src.get('subject_scope')!='nvidia_company':raise ValueError('Unreviewed report identity in active corpus: '+sid)
  can=optional(s,src['canonical']['file']) if src.get('canonical') else None;log=optional(s,src['logical']['file']) if src.get('logical') else None;idx=optional(s,'interpretations/'+sid+'/index.json');snap=s.active_snapshot(sid) if src.get('active_sha256') else None
  n=len(can['units']) if can else 0;b=len(log['blocks']) if log else 0;p=can.get('coverage',{}).get('pages_total',0) if can else 0;units+=n;blocks+=b;pages+=p
  rows.append({'id':sid,'title':src.get('catalog_metadata',{}).get('title_candidate') or src.get('title') or sid,'publisher':src['publisher'],'published':src.get('catalog_metadata',{}).get('published_candidate') or src.get('published'),'url':src['url'],'availability':src['availability'],'snapshot_file':snap['file'] if snap else None,'snapshot_kind':snap['kind'] if snap else None,'parsed':can is not None,'encoded_units':n,'blocks':b,'pages':p,'first_reading':idx,'first_reading_current':reading_is_current(s,idx) if idx else False,'report_family':src.get('report_family'),'full_report_semantic_acceptance':False,'heldout':False})
 certs={n:certificate(s,n) for n in ['finance','engine','phillip','strategy','structure','argument_graph','investment_chain','company_revisions','thesis']}
 return {'generated_at':now(),'scope':s.registry['scope'],'goal_complete':False,'goal_status':'paused','candidate_source_records':len(rows),'parsed_source_records':sum(x['parsed'] for x in rows),'valid_snapshots':sum(x['snapshot_kind'] in ['pdf','html'] for x in rows),'acquired_pdf_files':sum(x['parsed'] and x['snapshot_kind']=='pdf' for x in rows),'acquired_html_snapshots':sum(x['parsed'] and x['snapshot_kind']=='html' for x in rows),'pdf_pages':pages,'encoded_units':units,'logical_candidates':{'blocks':blocks},'new_full_report_semantic_verifications':0,'independent_heldout_evaluations':0,'sources':rows,'certificates':certs,'counting_limit':'Records include mirrors, public excerpts and unavailable full-report candidates; neither unique complete reports nor completed semantic validations.'}

def main():
 s=Store()
 try:
  d=build(s);write_json(s.root/'coverage.json',d);lines=['# 英伟达公司研报覆盖账本','','仅纳入以英伟达公司业务、财务、竞争、风险及估值为主要研究对象的英文报告。中文界面与说明保留。','',f"- 研报记录：{d['candidate_source_records']}；已解析：{d['parsed_source_records']}。",f"- 已解析 PDF：{d['acquired_pdf_files']} 份，共 {d['pdf_pages']} 页；公开 HTML：{d['acquired_html_snapshots']} 份。",'- 记录含镜像、公开摘要与全文未取得候选，不代表独立完整报告数。','- 独立完整语义验收和最终留出：均为 0。','- [原文与 Lean 联读](source_lean.html)已覆盖两份 DBS 公司报告和四份 Phillip 公开正文。单项证明和情景计算不等于复现完整估值。','','| 验证套件 | 当前状态 |','|---|---|']
  for k,x in d['certificates'].items():lines.append(f"| {k} | {x['status']} |")
  (s.root/'COVERAGE.md').write_text('\n'.join(lines)+'\n');print({k:d[k] for k in ['candidate_source_records','parsed_source_records','acquired_pdf_files','acquired_html_snapshots','pdf_pages']})
 finally:s.close()
if __name__=='__main__':main()
