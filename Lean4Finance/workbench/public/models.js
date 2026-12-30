// A reading map is an editorial selection of real claim IDs. It does not add premises.
import {S,val,roles,unit,num} from './common.js'
const maps={
 alba:{
  market:['quote','pt','upside','BUY','upside_audit'],
  drivers:[[14,'云厂商资本开支','数据中心需求','Cloud'],[15,'Blackwell 放量','企业 AI 需求','Cpu'],[26,'CUDA 生态壁垒','500 万+ 开发者','Boxes']],
  financial:[[35,'营业收入','rev2026E','fy26_growth_claim','ChartNoAxesCombined',[26.974,60.922,130.497,221.41,285.683,355.461],2023],[61,'净利润','ni2026E','fy26_cfo_bridge','Wallet',[4.368,29.76,72.88,107.465,143.597,181.681],2023],[63,'稀释每股收益','eps2026E','fy26_eps_shares','Coins',[1.2,2.94,4.33,5.79,7.32],2024]],
  valuations:[[118,'DCF 估值','dcfPrice','dcf_price_per_share','Calculator','折现现金流法'],[119,'P/E 估值','pePrice','pe_method_price','ChartColumn','50× EPS']],
  terminal:[144,149], boundary:'研报并列 DCF 与 P/E 估值，未披露两者的确切权重。目标价为报告原值。',
  extra:[5,34,35],quote:[80,87,94],growth:'FY2026E',risk:153,publicPrice:'12 个月目标价，另见 YE26',
 },
 henry:{
  market:['curPrice','target','upside','BUY','upside_cur'],
  drivers:[[1,'数据中心增长','AI 与云计算需求','Cloud'],[6,'Blackwell 交付','新一代加速平台','Cpu'],[34,'CUDA 生态','约 600 万开发者','Boxes']],
  financial:[[45,'营业收入','rev26','rev_growth_2026','ChartNoAxesCombined',[26.974,60.922,130.497,241.854,384.833,534.996],2023],[124,'净利润','ni26','nm_2026','Wallet',[4.368,29.76,72.88,100.373,178.222,272.697],2023],[76,'每股收益','eps26','eps_2026','Coins',[4.08,7.20,11.03],2026]],
  valuations:[[281,'DCF 估值','dcfPrice','dcf_per_share','Calculator','估值日每股价值'],[229,'同业估值','impliedMag26','rel_mag_26','ChartColumn','Mag 7 相对估值']],
  terminal:[236,296],boundary:'报告优先采用 DCF。同业估值仅作比较，上一财年末价值与估值日价值需单独衔接。',extra:[44,45],growth:'FY2026E',risk:300,publicPrice:'封面目标价，模型估值日为 $152.27',
 },
 iowa:{
  market:['cur_price','target','upside','BUY','upside_audit'],
  drivers:[[24,'云厂商投资','AI 基建支出','Cloud'],[19,'Blackwell Ultra','FY2026 Q2 出货','Cpu'],[5,'CUDA 平台','模型开发与训练','Boxes']],
  financial:[[71,'营业收入','rev2026','rev_growth_2026','ChartNoAxesCombined',[130.497,225.597,353.388,553.261,843.123],2025],[184,'净利润','ni2026','npm_2026','Wallet',[85.787,156.424,246.812,362.69,542.131],2026],[131,'每股收益','nvda_eps26','rel_value_2026','Coins',[2.97,3.52,6.49,10.36,15.41],2025]],
  valuations:[[251,'DCF 估值','price_today','today_price_vs_equity','Calculator','估值日每股价值'],[214,'P/E 估值','rel26','rel_value_2026','ChartColumn','2026E 相对估值']],
  terminal:[214,280],boundary:'DCF 和经济利润法给出相同目标价，其他方法有分歧。报告没有提供唯一的取舍权重。',extra:[63,71],growth:'FY2026E',risk:282,publicPrice:'标题目标价，正文另有不同数字',
 },
 sigma:{
  market:['px143','iv223','up52','BUY','upside_vs_55'],
  drivers:[[2,'云厂商资本开支','用作市场规模代理','Cloud'],[61,'数据中心增长','AI 加速芯片需求','Cpu'],[52,'CUDA 生态壁垒','软件锁定与转换成本','Boxes']],
  financial:[[271,'营业收入','rev26','rev_growth_fy26','ChartNoAxesCombined',[60.92,130.5,212.5,279.262],2024],[311,'净利润','np26','tax_rate_fy26','Wallet',[29.76,72.88,114.477,155.725],2024],[312,'稀释每股收益','eps469','eps_fd_fy26','Coins',[1.19,2.94,4.69,6.5],2024]],
  valuations:[[430,'退出 PEG',null,null,'Calculator','估值假设','0.80×'],[422,'预期 P/E','pe307','pe_fy26f','ChartColumn','同业比较']],
  terminal:[457,491],boundary:'报告有 $218、$223 等不同估值。首页 $223 与 $143.85 对应的涨幅约为 55%，首页另列 52%。',extra:[270,271],growth:'1/26F',risk:495,publicPrice:'首页退出价值，另见 $218',
 }
}
export const titleOf=k=>({alba:'ABCG Research',henry:'Henry Fund',iowa:'Krause Fund',sigma:'6Σ Research'})[k]
export const logoOf=k=>({alba:'AB',henry:'H',iowa:'K',sigma:'6Σ'})[k]
export const price=n=>'$'+Number(n).toFixed(2)
export function format(c,n){
 const a=c.inputs[n],v=val(a.value)
 if(a.unit==='USDm')return price(Math.round((v/1000+1e-9)*100)/100)+'B'
 if(a.unit==='USD')return price(v)
 return num(v)+(a.unit==='multiple'?'×':a.unit==='pct'?'%':' '+unit[a.unit])
}
export function configure(c){
 const d=maps[c.key], [q,t,u,rating,up]=d.market
 c.market={quote:format(c,q),target:format(c,t),upside:'+'+format(c,u),rating,goal:up};c.spec=d
 c.nodes={}
 const ids=['cloud','chip','moat','rev','income','eps','dcf','pe','target']
 const add=(idx,title,text,icon,tone,row,extra={})=>{
    let id=ids[idx];c.nodes[id]={type:'node',idx,id,title,text,icon,tone,row,related:[row],...extra}
 }
 d.drivers.forEach(([r,name,text,ic],i)=>add(i,name,text,ic,'violet',r))
 d.financial.forEach(([r,name,key,g,ic,series,year],i)=>add(i+3,name,format(c,key),ic,'teal',r,{key,g,series,year,related:i===0?d.extra:[r],period:d.growth}))
 d.valuations.forEach(([r,name,key,g,ic,sub,txt],i)=>add(i+6,name,txt||format(c,key),ic,'blue',r,{key,g,sub}))
 add(8,'目标价',c.market.target,'Target','orange',d.terminal[0],{key:t,g:up,related:d.terminal,sub:d.boundary})
 c.byId=Object.fromEntries(c.rows.map(r=>[r.id,r]))
 c.formulaNames=Object.keys(c.goals)
 c.uses={}
 for(const [id,g] of Object.entries(c.goals)){
    g.short=g.meaning.split(/[，。；？]/)[0].slice(0,28)
    g.allInputs=[...g.depends,...g.against]
    for(const n of g.allInputs)(c.uses[n]??=[]).push(id)
    g.siblings=[...new Set(g.allInputs.flatMap(n=>c.uses[n]))].filter(x=>x!==id)
 }
 for(const g of Object.values(c.goals))g.siblings=[...new Set(g.allInputs.flatMap(n=>c.uses[n]))].filter(x=>x!==g.id)
 return c
}
export function getRefs(key=S.item){
 let [t,n]=key.split(':'),c=S.c
 if(t==='node'){
    const x=c.nodes[n],r=c.byId[x.row]
    if(n==='rev'&&c.spec.quote)return [...c.spec.quote,...r.citations.filter(i=>!c.spec.quote.includes(i))]
    return [...new Set([...(x.key?[c.inputs[x.key].block]:[]),...x.related.flatMap(k=>c.byId[k].citations)])]
 }
 if(t==='goal')return [...new Set(c.goals[n].allInputs.flatMap(k=>[c.inputs[k].block,...c.inputs[k].context.map(x=>x[0])]))]
 if(t==='row')return c.byId[n].citations
 if(t==='block')return [+n]
 if(t==='input')return [c.inputs[n].block,...c.inputs[n].context.map(t=>t[0])]
 if(t==='candidate')return c.index.candidates[n-1].refs
 if(t==='topic')return c.index.trace.filter(r=>r[1]===c.topics[n-1].page).map(r=>r[0]).slice(0,1)
 return []
}
export function goalOf(id=S.item){
 let [t,n]=id.split(':'),c=S.c
 if(t==='goal')return c.goals[n]
 if(t==='node')return c.goals[c.nodes[n].g]
 if(t==='input')return c.goals[c.uses[n]?.[0]]
 if(t==='row'){const x=Object.values(c.nodes).find(z=>z.row===+n&&z.g);return c.goals[x?.g||c.byId[n].formulaHints[0]]}
 if(t==='block')return c.goals[c.index.trace[n][4][0]]
}
export function titleItem(id){
 const [t,k]=id.split(':'),c=S.c
 if(t==='node')return c.nodes[k].title
 if(t==='input')return c.inputs[k].label
 if(t==='goal')return c.goals[k].meaning
 if(t==='row')return c.byId[k].claim
 if(t==='candidate')return c.index.candidates[k-1].claim
 if(t==='block')return c.blocks[k][2]
 if(t==='topic')return c.topics[k-1].topic
 return k
}
export const kinds={node:'主线节点',row:'研报陈述',input:'模型输入',goal:'Lean 命题',block:'原文块',topic:'论证主题',candidate:'原始候选'}

