from audit import *
def render():
 m=read(O/'comparison.json');d=read(O/'scores.json');p=read(O/'prior-review.json');quality=read(O/'quality.json')
 initial=m['initial'];old=m['old'];now=m['now']
 def ratio(x,f,den):
    den=x[den] if type(den)==str else den
    return f"{x[f]}/{den} ({x[f]/den:.1%})" if den else '—'
 def row(t,f,den):return '| '+t+' | '+' | '.join(ratio(x,f,den) for x in (initial,old,now))+' |'
 lines=['# FinLean · 英伟达四份研报默认模型复测','',
 '[交互工作台](index.html) · [同模型复评 48 个主题](output/matched.csv) · [80 条陈述](output/claims.csv) · [数值命题](output/formal.csv) · [Lean](Verified.lean) · [内核日志](Verified.log)','',
 f"本轮由 Claude Code 按默认设置运行，实际后端为 {m['backend']}。未在运行命令里指定模型。沿用 4 份退役 PDF、140 页、相同初始输入和 12 个固定主题。旧稿为 M2.7-highspeed 上一轮封存的输出。原有四份文件已经参与过开发，结果仅用于回放。",'',
 '## 把换评审与换生成模型的影响分开','',
 '先看中列和右列，二者使用相同后端和评价协议，在不同会话中独立复核。左列保留旧记录，用来了解换评审产生的波动。单次复测不能排除随机性和同模型评审偏好。另有一处工程差异，初稿格式修复和数字拆字处理在本轮从第一轮修订起即启用。','',
 '| 指标 | 旧稿旧评审 | 旧稿本轮评审 | 新稿本轮评审 |','|---|---:|---:|---:|']
 for spec in [('两轮均认为忠实','both',80),('引文支持整条陈述','loc',80),('语义与引文同时通过','joint',80),('完整主题','topics',48),('数学评审直接核验','direct',48),('第二轮也认可同一条直接关系','confirmed',48),('三方一致且输入充分','strict',48),('Lean 核验 / 候选','kernel','tests'),('命题语义三审通过','aligned','kernel'),('命题语义和全部输入通过','grounded','kernel'),('整篇投资论证通过','complete',4)]:lines.append(row(*spec))
 lines+=['',f"按固定主题逐项比较，新稿有 {m['gain']} 项由不完整变为完整，{m['loss']} 项由完整变为不完整。每篇均生成 20 条陈述，两轮句子和公式不一一对应。新稿 {now['kernel']} 条内核结果包含 {now['proved']} 条正向证明和 {now['refuted']} 条反证，另有 {now['tests']-now['kernel']} 条未进入内核。反证仅适用于实际提交的公式和解释条件。",'',
 '| 报告 | 语义和引用 / 20 | 完整主题 / 12 | 二次确认直接覆盖 / 12 | 核验 / 候选 |','|---|---:|---:|---:|---:|']
 for name,b,a in m['reports']:
    lines.append('| '+name+' | '+' | '.join(str(b[k])+' → '+str(a[k]) for k in ['joint','topics','confirmed'])+f" | {a['kernel']}/{a['tests']} |")
 lines+=['','## 逐篇回查','']
 for c in d['cases']:
    k=c['key'];prior=next(a for a in p['cases'] if a['key']==k)
    more=[];less=[]
    for t,u in zip(c['topics'],prior['topics']):
        if t['current'] and not u['current']:more.append(t['topic'])
        if u['current'] and not t['current']:less.append(t['topic'])
    lines+=['### ['+c['name']+']('+c['url']+')','', '新增完整主题为'+('、'.join(more) or '零项')+'。失去完整支持的主题为'+('、'.join(less) or '零项')+'。','',
     '独立数学复核意见摘录','', '> '+c['notes'][-1].replace('\n',' '),'']
    for name,reason in c['blocked'].items():
        if name.startswith('test '):lines.append('- 未关闭的命题 '+name[5:]+'，诊断为 '+reason[:125])
    lines+=['']
 rows=read(O/'residual.json')['candidates']
 lines+=['## 范围与复现','',f"新旧数值模型均按各自的输入与检验对象计数。新稿中数学评审给目标价独立推导、评级规则直接核验的篇数分别为 {quality['total']['formalTargets']}/4 和 {quality['total']['formalRatings']}/4。按照既有封存后诊断流程重新查漏，提出 {len(rows)} 项候选，{sum(r['match'] for r in rows)} 项短引文可按指定块定位。没有用于修改正式成绩。",'',
 '采用 FinLean 1.3.0 读取与独立实验编译器。在提交之前只使用每篇原始报告和生成说明，冻结后才打开历史主题参照。评审输出缺少必需字段或编号时，以相同材料补取缺项，已能匹配的原判断保留。语义、引文和数学评审均为 Claude Code 独立会话，无人工专家签字。有限摘录与文本块无法替代完整图表的视觉审核。','',
 '同口径新旧对照见 matched.csv。topics.csv 保留与更早 P0-4e 初始基准的兼容性分析。用 Claude Code 运行 python3 -B offline.py 可以复核主要计数和内核回执。使用 Lean 4.36.0 运行 lean Verified.lean 可以重新检查命题。完整复测依赖已有 FinLean 工作区和服务器，证据包未附完整报告、原始会话或账号配置。']
 Path('README.md').write_text('\n'.join(lines)+'\n')

