{
 const {reports,stages,common}=D.p0,cert=D.coverage.certificates.thesis.result;
 const titles=['AI 新增交付与 P/E','利润留存与 P/B','增长、节费与潜在涨幅','放量成本与 WACC','库存减记与现金流','展期与长期增长'];
 const names=['新增交付（基准价等值）','收入','销售成本增量','毛利增量','税前利润增量','税额增量','净利润','经营现金流','自由现金流','模型每股价值','主判断门槛','高于门槛的差额','报告目标比较线'];
 const fromQ=q=>{const [a,b='1']=String(q).split('/');return Number(a)/Number(b)};
 const number=q=>fromQ(q).toLocaleString('en-US',{maximumFractionDigits:5});
 const asPct=q=>(100*fromQ(q)).toLocaleString('en-US',{maximumFractionDigits:4})+'%';
 const display=(k,v)=>['tax','funding','deployment','g'].includes(k)?asPct(v):number(v)+(k==='other'?' 美元/股':(['working','ramp','capex','saving'].includes(k)?' '+doc.model.unit:''));
 const currentSlug=new URLSearchParams(location.search).get('report');
 let doc,indices,preset;
 const optionNames=['reference','nearest','joint','matched','reportWitness'];
 const slugURL=(symbol)=>'source_lean.html?report='+doc.slug+'#'+symbol;
 const link=(symbol,title)=>'<a href="'+slugURL(symbol)+'">'+esc(title)+'</a>';
 E('p0Totals').innerHTML=[reports.length+' 份报告',Object.keys(cert.proof_axioms).length+' 条新增定理',cert.totals.total.toLocaleString()+' 组网格情景',cert.totals.matched_count+' 组同业绩反例'].map(x=>'<span>'+x+'</span>').join('');
 E('p0Cases').innerHTML=reports.map((d,j)=>'<button data-case="'+j+'"><small>'+(j<2?'DBS':'Phillip')+' · '+d.model.date+'</small><b>'+titles[j]+'</b></button>').join('');
 function choose(j){
  doc=reports[j];const m=doc.model,s=doc.summary,c=s.cutoff,a=m.axes[c.axis];
  E('p0Cases').querySelectorAll('button').forEach((b,i)=>{b.classList.toggle('active',j===i);b.setAttribute('aria-pressed',String(j===i))});
  const url=new URL(location.href);url.searchParams.set('report',doc.slug);history.replaceState(null,'',url.pathname+url.search+'#thesis');
  E('p0Title').innerHTML='<small>'+esc(m.period)+' · '+doc.proof_count+' 条实例定理</small><h3>'+esc(m.thesis)+'</h3>';
  E('p0Mechanism').textContent=m.mechanism;
  E('p0Limits').innerHTML='<p>'+esc(m.assumptions)+'</p>'+(m.method==='DCF'?'<p>'+esc(common)+'</p>':'')+'<p>尚缺 '+esc(m.missing)+'</p>';
  const slice=doc.slug==='dbs-nov'?'此处只对新增业务施加资金折扣。此前约 65.03% 的结果对全部收入施加折扣，二者分母不同。':'';
  E('p0Criterion').innerHTML='<b>'+esc(m.rule)+'</b><p>其余参数取基准值且输入有效时，主判断成立的充要条件为 <b>'+esc(a[1])+' '+esc(c.operator)+' '+display(a[0],c.root)+'</b>。</p><small>显示值经舍入，精确临界值为 '+esc(c.root)+'。'+slice+' 多个参数共同变化时须重新计算。</small>';
  E('p0Links').innerHTML=['<a href="source_audit.html?report='+encodeURIComponent(doc.slug)+'">保留原文前提的审计 ↗</a>',link('make','业务模型及原文'),link('profitTest','利润增长判据'),link('guardedThreshold','临界值证明'),link('decision_iff','一般充要条件'),link(m.method==='DCF'?(doc.slug==='roll-forward'?'conditionalBuyIff':'conditionalBandIff'):'sourceBuyIff','评级条件'),link('searchSpecification','搜索正确性'),link('reportIff','目标比较条件')].join('');
  const lo=Math.min(...[s.reference,s.matched].map(z=>fromQ(z.trace.target)));
  const hi=Math.max(...[s.reference,s.matched].map(z=>fromQ(z.trace.target)));
  const band=m.method==='DCF' && doc.slug!=='roll-forward';
  E('p0Policy').innerHTML='<h4>收入、利润不变时，评级判断何时翻转？</h4><p>两个情景的模型值分别为 '+number(s.reference.trace.target)+' 与 '+number(s.matched.trace.target)+'。'+(band?'若评级采用下限开放、上限闭合的区间，翻转当且仅当两者中恰好一个落在该区间内。':'若采用严格收益门槛，翻转当且仅当“参考价 ×（1 + 门槛收益率）− 股息”落在 ['+number(lo)+', '+number(hi)+') 内。')+'</p><small>固定同一可比参考价和股息。'+(m.method==='DCF'?'这里使用归一股本下的模型单位，券商实际评级边界仍待取得。':'单位为美元 / 股。')+' 端点为近似值。</small>　'+link('ratingFlipIff','查看反转条件证明');
  E('p0Counts').innerHTML='<p>共 '+s.total+' 组，'+s.premise_count+' 组保留业务方向，其中 '+s.preserved_flips+' 组翻转主判断。'+s.matched_count+' 组保持收入和净利润数值不变，'+s.joint_count+' 组需要联合冲击。另有 '+s.report_flips+' 组翻转报告目标比较。</p><small>保留条件为'+(doc.slug==='inventory'?'收入不变':'收入增加')+'、'+(['blackwell','inventory'].includes(doc.slug)?'净利润下降':'净利润增加')+'。均相对原基期。</small>';
  E('p0Selectors').innerHTML=m.axes.map(([key,label,levels],i)=>'<label>'+esc(label)+'<select data-axis="'+i+'" aria-label="'+esc(label)+'">'+levels.map((v,j)=>'<option value="'+j+'">'+display(key,v)+(j===0?' · 基准':'')+'</option>').join('')+'</select></label>').join('');
  setPreset('matched');
 }
 function setPreset(k){if(!optionNames.includes(k))return;preset=k;indices=doc.summary[k].index.slice();refresh()}
 function changes(idx){return idx.flatMap((j,i)=>{const [key,label,values]=doc.model.axes[i];return j?[esc(label)+' '+display(key,values[0])+' → '+display(key,values[j])]:[]}).join('，')||'所有参数保持基准'}
 function refresh(){
  const spec=doc.model,s=doc.summary,t=doc.rows[indices.join('')],base=doc.rows['000000'];
  if(!t)throw Error('Unknown grid coordinate');
  const [meets,held,comparison]=t.slice(-3),flip=base.at(-3)!==meets;
  E('p0Presets').querySelectorAll('button').forEach(b=>{const chosen=b.dataset.preset===preset;b.classList.toggle('active',chosen);b.setAttribute('aria-pressed',String(chosen))});
  E('p0Selectors').querySelectorAll('select').forEach((b,i)=>{b.value=indices[i];b.parentElement.classList.toggle('changed',!!indices[i])});
  const judgment=spec.method==='DCF'?(doc.slug==='ai-guidance'?'潜在涨幅改善':'模型每股价值严格上升'):'大盘 BUY 数值条件';
  const currency=spec.method==='DCF'?'归一股本下的模型单位':'美元 / 股';
  const symbol=({nearest:'nearestReverses',joint:'jointReverses',matched:'matchedReverses',reportWitness:'reportComparisonReverses',reference:'baseValid'})[preset]||'conditions';
  E('p0Outcome').classList.toggle('flip',flip);
  E('p0Outcome').innerHTML='<b>'+esc(judgment)+' · '+(meets?'成立':'不成立')+'</b>　'+(flip?'较基准翻转':'与基准判断相同')+'<p>'+changes(indices)+'</p><p>'+(held?'保留收入、利润方向。':'已改变收入或利润方向，不计入约束反例。')+(spec.method==='DCF'?'原文评级已记录，缺少独立评级标准，此处只判断模型价值关系。':'股息和股数采用前述情景口径。')+'</p><p>报告目标比较线 '+(base.at(-1)?'基准达到':'基准未达到')+'，'+(comparison?'本情景达到':'本情景未达到')+'。</p>'+link(symbol,preset?'查看本例证明':'查看一般判据')+'　'+link('properSubsetsDoNotReverse','查看联合冲击对照证明');
  E('p0Trace').innerHTML='<small>经营金额按'+esc(spec.unit)+'计。估值、门槛和差额按'+currency+'计。'+(spec.method==='DCF'?'报告比较线等于旧模型价值乘以原文新旧目标价之比。':'现金流是并行分支。报告比较线为原文目标价。')+'</small><table><thead><tr><th>计算环节</th><th>基准情景</th><th>所选情景</th></tr></thead><tbody>'+
    stages.map((name,i)=>'<tr class="'+([6,8,9,11].includes(i)?'p0-focus':'')+'"><td>'+names[i]+'</td><td>'+number(base[i])+'</td><td>'+number(t[i])+'</td></tr>').join('')+
    '<tr><td>严格超过主门槛</td><td>'+(base.at(-3)?'是':'否')+'</td><td>'+(meets?'是':'否')+'</td></tr><tr><td>达到报告目标比较线</td><td>'+(base.at(-1)?'是':'否')+'</td><td>'+(comparison?'是':'否')+'</td></tr></tbody></table>';
  E('p0Subset').innerHTML=preset==='joint'?'<h3>移除部分冲击后的对照</h3>'+table(['保留的冲击','主判断','差额'],s.joint_controls.map(c=>[changes(c.index),c.trace.pass?'成立':'不成立',number(c.trace.gap)])):'';
  E('p0Exact').textContent=pretty({grid:spec.axes,selected:indices,results:Object.fromEntries(stages.map((k,i)=>[k,t[i]])),cutoff:s.cutoff});
 }
 E('p0Cases').addEventListener('click',e=>{const b=e.target.closest('[data-case]');if(b)choose(Number(b.dataset.case))});
 E('p0Presets').addEventListener('click',e=>{const b=e.target.closest('[data-preset]');if(b)setPreset(b.dataset.preset)});
 E('p0Selectors').addEventListener('change',e=>{if(!e.target.matches('select'))return;preset=null;indices[Number(e.target.dataset.axis)]=Number(e.target.value);refresh()});
 const first=reports.findIndex(r=>r.slug===currentSlug);
 const originalHash=location.hash;
 choose(first<0?4:first);
 if(originalHash!=='#thesis')history.replaceState(null,'',location.pathname+(currentSlug?'?report='+encodeURIComponent(currentSlug):'')+originalHash);
}
