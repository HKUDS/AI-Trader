// Same-file evidence only. New and frozen extractions have independent line numbering.
export function basisTab(d,{p,fold,code,esc,tag,refs}){
 const r=d.basis;if(!r)return []
 let items=[],c=r.counts,reg=r.regression
 const status={excluded:'误报已排除',ambiguous:'口径待核',direct:'直接差异',propagated:'连带差异',unresolved:'未定',alternative:'每股口径可复现',sourceCandidate:'来源待核',roundingBoundary:'舍入边界',ambiguousBase:'基期待核',compatible:'相容'}
 const map=ids=>[...new Set((ids||[]).map(i=>r.originalKey?r.sourceMapping[i]:i).filter(i=>Number.isInteger(i)&&d.input.blocks[i]))]
 const num=x=>Number(x).toLocaleString('en-US',{maximumFractionDigits:6})
 const note={margin:'利润率的分子、分母和调整项应同口径。金额与百分比同时按表示精度核对。',growthPeriod:'分别核对财年末到财年末、首个增长年度两种解释。',forwardBasis:'目标价的经济精度未被明确披露。保留按整美元发布与按美分定价的差别。',shareBasis:'每股指标与市值可能采用不同股数。发行人季报提供独立对照，不代表已获得数据商算法。'}
 const summary='重新读取原件 · '+c.claims+' 条陈述，'+c.vars+' 个变量，'+c.rules+' 条已接纳规则，'+c.tests+' 项检验。'+c.conditional+' 条仅作条件检查，'+c.blocked+' 条绑定或格式拦截。'
 items.push({title:'本轮核验范围与结论',meta:'独立重跑 · Claude Code',status:reg?'含历史回归':'新提取',ids:map(r.probes.flatMap(x=>x.ids)).slice(0,10),html:()=>p(summary)+p('本页为新一轮结果。其他标签中的数字和证明保留原始提交。')+(reg?p('原有 '+reg.rows.length+' 组冲突中 '+reg.rows.filter(z=>z.status==='excluded').length+' 组通过复算排除。没提取到的项目不计为排除。'):'')+p('新模型的独立前提与全体披露')+tag(c.premises)+' '+tag(c.joint)+'<h3>独立阅读意见</h3>'+p(r.review.summary)+fold('范围限制',code(r.review.limitations))+fold('本轮回执与成本',code(r.receipt)+code(r.evidence)+code(r.reviewSessions))})
 if(reg)for(const x of reg.rows){
 const core=x.core.map(n=>d.solver.catalog[n]).filter(Boolean)
 const links=r.probes.filter(z=>x.ids.includes(z.valueLine))
 const captions=links.map(v=>({ps:'市销率',pfcf:'价格 / 自由现金流',net:'净利率',ebitda:'EBITDA 利润率'}[v.metric]||'远期每股盈利'))
 const cells=(x.precision||[]).map(y=>y.address.split('!').pop()).sort()
 const title=(cells.length?cells.join(' · '):captions.join(' / '))||x.note
 items.push({title,status:status[x.status],meta:'历史回归 · K'+x.index,ids:[...new Set(core.flatMap(t=>t.ids))],html:()=>p(x.note)+p(x.cause.length?'关联根因 · '+x.cause.join(' / '):'缺少充分归因')+p('可能触及的价格或回报变量 · '+(x.impact.join('、')||'未建立到价格的传导'))+p('有依赖路径不代表已证实结论会改变。')+(x.replacement?code(x.replacement):'')+(x.recalc?p('沿实际分支追溯 '+x.recalc.formulas.length+' 个公式，未通过 '+x.recalc.unverified.length+' 个。')+fold('缓存、格式和显示区间',code(x.precision)):'')+fold('最小冲突集合',code(x.core)+code(core))+(x.witness?fold('独立与合并可行解',code(x.witness)+code(reg.combined)+code(reg.jointProof)):'')})
 }
 for(const x of r.probes){
 const title={margin:x.period+' · '+(x.metric==='net'?'净利率':'EBITDA 利润率'),shareBasis:x.metric==='ps'?'市销率与股数口径':'价格 / 自由现金流与股数口径',growthPeriod:'复合增速与起算年度',forwardBasis:'远期 EPS 与目标报价精度'}[x.kind]
 items.push({title,meta:'原文直接核对',ids:map([x.valueLine,...x.ids]),status:status[x.status],html:()=>p(note[x.kind])+p(x.guard)+(x.kind==='margin'?p('表列 '+num(x.reported)+'%，按金额复算 '+num(x.computed)+'%。'+(x.doubleRounding?'中间舍入可以解释差异。':'需确认分子和口径。')):x.kind==='shareBasis'?p('表列 '+num(x.quoted)+' 倍，按总额 '+num(x.aggregate)+' 倍。'+(x.issuerTie?'采用公告股数均值后为 '+num(x.perShare)+' 倍。':'')):x.kind==='growthPeriod'?p('按 '+x.years+' 个间隔复算 '+num(x.computed)+'%，原文 '+x.reported+'%。'):p('按同一 EPS 反推 '+num(x.recalculation)+'，原文 '+x.fine+'。'))+fold('完整条件与证据',code(x))+(x.prop?fold('Lean 形式命题','<pre>'+esc(x.prop)+'</pre>'):'')})
 }
 if(r.workbook)for(const z of [...r.workbook.labels,...r.workbook.references]){
 let i=d.input.blocks.findIndex(t=>t[2].startsWith(z.address+' '))
 items.push({title:z.address,meta:z.label?'标签与依赖':'引用检查',status:z.label?'分部疑点':z.status==='阻断'?'公式阻断':'未激活',ids:i<0?[]:[i],html:()=>p(z.label?'行名 '+z.label+'，上游分部为 '+z.segment+'。':z.status)+code(z)})
 }
 for(const z of r.history.rows)items.push({title:z.note,status:status[z.status],meta:'新模型冲突 · '+z.index,ids:map(z.ids),html:()=>code(z)})
 if(reg)for(const [name,x] of Object.entries(reg.roots)){
    if(!x.linked.length)continue
    items.push({title:({'cache-as-exact':'缓存被当作精确常量',shareBasis:'时点股数与期间股数',forwardBasis:'定价精度和盈利时点',margin:'同一期间的利润率口径'}[x.type]||name)+' · '+x.linked.map(j=>'K'+j).join('、'),status:'归因',meta:'历史根因',ids:map(x.direct),html:()=>p('共涉及 '+x.linked.length+' 组。共享一条依据或计算路径可能触发多组冲突。')+code(x)})
 }
 for(const [k,x] of Object.entries(r.uniqueCauses))items.push({title:k,status:'归因',meta:'新模型关联项',ids:map(x.direct),html:()=>p('直接证据与关联冲突按来源归并。没有充分依据的项目独立保留。')+code(x)})
 for(const x of r.conditional)items.push({title:x.title,status:'条件未满足',meta:x.id,ids:map(x.ids),html:()=>code(x.a+' '+x.op+' '+x.b)+p(r.guards[x.id].requires.join('、'))+fold('原始标签与条件',code(r.guards[x.id]))})
 for(const a of r.review.findings||[]){
    if(!Array.isArray(a)||!Array.isArray(a[1]))continue
    items.push({title:a[0],meta:'独立复核意见',status:'待核对',ids:map(a[1]),html:()=>p(a[2])+p(a[3])+p('本项为独立会话的解读，需结合原文和计算回执判断。')})
 }
 return items
}
