from audit import *
import csv,zipfile
def ratio(values,key,den):
 den=values[den] if isinstance(den,str) else den
 return f'{values[key]}/{den} ({values[key]/den:.1%})' if den else '—'
def assembled():
 d=read(O/'scores.json');ctrl=read('control/output/review.json')
 import links
 d['linkStats']=links.link(d)
 d['log']=Path('Verified.log').read_text()
 assert ctrl['input']==sha(BASE.parent/'six_default/output/submission.json')
 assert set(tuple(z['model']) for z in ctrl['events'])=={tuple(d['model'])}
 assert len(set(z['session'] for z in ctrl['events'])&set(read(O/'sessions.json')))==0
 d['control']=ctrl['now'];d['macro']['control']={f:sum(r['now'][f]/(12 if f in ('topics','confirmed','strict') else r['now']['kernel'] if f in ('aligned','grounded') else r['now']['rows']) for r in ctrl['cases'])/4 for f in d['macro']['now']}
 raw=Path('Verified.lean').read_text();d['theorems']={}
 for name in read(O/'submission.json')['verified']:
    k,n=name.split('.')
    d['theorems'][name]=next(t for t in raw.split('namespace '+k+'\n')[1].split('end '+k)[0].splitlines() if t.startswith('theorem '+n+' '))
 comp=[]
 for c in d['cases']:
    k=c['key'];c['blocks']=blocks(k)
    old=next(z for z in ctrl['cases'] if z['key']==k)
    c['control']=old['now']
    for r in c['topics']:
        r['repeat']=next(x for x in old['topics'] if x['id']==r['id'])
        comp.append([c['name'],r['id'],r['topic'],r['old'],r['repeat']['current'],r['current'],r['previous']['confirmed'],r['repeat']['confirmed'],r['confirmed'],r['previous']['strict'],r['repeat']['strict'],r['strict'],r['math'][-1]])
 from compare import safe_csv
 safe_csv(O/'paired.csv',['报告','编号','主题','封存完整','旧稿复评完整','新稿完整','封存D','旧稿复评D','新稿D','封存严格D','复评严格D','新稿严格D','理由'],comp)
 stats={n:d[n] for n in ('control','old','now','macro','model')}
 stats['linkStats']=d['linkStats']
 stats['scores']=sha(O/'scores.json');stats['control_hash']=sha('control/output/review.json')
 stats['byCase']={c['key']:[c['before'],c['control'],c['now']] for c in d['cases']}
 seal(O/'paired.json',stats)
 return d
def ui(d):
 body=Path('report.html').read_text().replace('__SCORES__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 Path('index.html').write_text(body)
 play(BASE)
def play(cwd):
 subprocess.run(['node','inspect.cjs'],cwd=cwd,env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True,timeout=150)
def report(d):
 a=d['old'];z=d['control'];b=d['now'];m=d['macro']
 lines=['# P0-6b.1 · 按原文展开的研报验证','',
 '[工作台](index.html) · [固定主题对照](output/paired.csv) · [所有陈述](output/claims.csv) · [原文反查](output/coverage.csv) · [全部核验关系](output/formal.csv) · [Lean 源码](Verified.lean) · [核验日志](Verified.log)','',
 '四份英文 NVIDIA 公司研报，140 页，按页面、标题和文本密度组成 26 个阅读单元。来源和 48 个目标主题与上次相同，文件摘要保持一致。Claude Code 使用默认后端 '+', '.join(d['model'])+'，无模型覆盖参数。旧稿固定条数，保留旧分数，并用本轮分批协议复评同一旧稿。两列对照不能混合使用。','',
 '## 前后结果','',
 '| 指标 | 固定条数原分数 | 固定稿按本轮协议复评 | 自适应新稿 |','|---|---:|---:|---:|']
 for t,f,g in [('两轮语义同时通过','both','rows'),('引文支持整条','loc','rows'),('两轮语义和引文同时通过','joint','rows'),('共同完整主题','topics',48),('数学评审直接核验','direct',48),('二次确认直接核验','confirmed',48),('三方共同直接核验且输入充分','strict',48),('整篇投资论证','complete',4),('完成核心算式核验','kernel','tests'),('三审均认可命题含义','aligned','kernel'),('命题三审及输入证据都通过','grounded','kernel'),('数值输入引文支持','supported','inputs')]:
    lines.append('| '+t+' | '+' | '.join(ratio(x,f,g) for x in (a,z,b))+' |')
 lines+=['','每篇等权的语义与引文共同通过率依次为 '+'、'.join(f"{m[k]['joint']:.1%}" for k in ['old','control','now'])+'。总体行级比率按实际陈述数加权，容易受较长报告和表格拆分粒度影响。旧稿和新稿无法逐行匹配。固定的 48 个主题可逐一对照。','',
 f"相对封存基准，{b['gains']} 个主题新增完整支持，{b['losses']} 个失去完整支持。实际提交 {b['tests']} 个数值关系，其中 {b['proved']} 条正向成立，{b['refuted']} 条通过否定命题的核验，{b['tests']-b['kernel']} 条未进入 Lean。评级和目标价分别有 {b['ratingDirect']}/4、{b['targetDirect']}/4 获得二次确认的直接覆盖。",'',
 '## 按篇比较','',
 '| 报告 | 原始候选 | 未关联 | 陈述数 | 语义与引文通过率 | 完整主题 | 二次确认 D | 严格 D |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for c in d['cases']:
    prev,now=c['before'],c['now'];s=c['counts']
    lines.append('| '+' | '.join([c['name'],str(s['raw']),str(s['rawUnlinked']),f"{prev['rows']} → {now['rows']}",f"{prev['joint']/prev['rows']:.1%} → {now['joint']/now['rows']:.1%}"]+[str(prev[k])+' → '+str(now[k]) for k in ['topics','confirmed','strict']])+' |')
 for c in d['cases']:
    lines+=['','### ['+c['name']+']('+c['url']+')','']
    for t in ['新增完整','退步']:
        lines.append(t+'的主题包括'+'、'.join(s['topic'] for s in c['topics'] if s['change']==t)+'。' if any(s['change']==t for s in c['topics']) else '没有'+t+'的主题。')
    lines+=['',f"核验 {now['kernel']} 条数值关系，其中三方语义共同支持 {now['aligned']} 条，全部输入也有充分引文支持 {now['grounded']} 条。严格直接覆盖的主题为"+'、'.join(t['topic'] for t in c['topics'] if t['strict'])+'。','',f"解析或绑定异常 {c['counts']['invalidRaw']} 条，修订与依赖诊断 {c['counts']['unparsedFinal']} 条。数值阶段采用 {c['counts']['mathStage']} 的最后可解析提交。"]
    for t in c['topics']:
        if t['change']=='退步':lines+=['','- '+t['topic']+'。'+' '.join(v[-1] for v in (t['a'],t['b']) if v[1]!='F')]
 lines+=['','## 如何解释','',
 '1. 不限制正文条数。逐段登记候选，再按主题与文本量分配编辑任务。全文回看初稿和未关联候选，保留增补、合并、证据修订和上游依赖。图表不可读部分、文本解析异常与未关联候选均不能视为完整覆盖。候选多于或少于陈述均属可能，一对多和多对一对应均保留。',
 '2. 每条陈述由两个隔离会话对照完整物理页文本，另由独立会话仅核对陈述引用的证据。长输出按字符量拆批，所有声明均计入。单独的全文主题审核按冻结参照判断关键条件和依据。新旧的复评分数使用同一套新协议，原有成绩不覆盖。仅为补齐缺失编号追加格式请求，先前有效判断保留。',
 '3. 数值关系先以既有协议提出初稿，再将章节证据用于后续不限条数的审查。作者资料、算式、实际运算对象与模型解释需要分别核对。候选与公式仅共享来源数字时不计作直接核验。二次确认 D 要求数学复核与第二轮主题审核共同认可同一命题，严格 D 还要求两轮和数学复核均认可同一直接且语义和证据充分的命题。反证针对所选算式、假设和印刷精度，不自动证明作者有误。',
 '4. 原件已用于开发。增加了阅读和复核预算并改变了提示与分块，无法隔离取消行数限制的单独因果效应。会话共用同一个模型后端，未由独立专家裁定。未将新结果作为未见报告的泛化分数。','',
 '## 复核','',
 '在 Claude Code 中进入解压目录执行 python3 -B offline.py，复算摘要并核对文件绑定和日志。使用 Lean 4.36.0 执行 lean Verified.lean 可重新核验数学命题。完整原件和隔离评审工作区留在项目本地。无需更改已安装的 FinLean 插件。']
 info=d['linkStats']
 lines+=['','## 追踪记录与异常','',
 f"共保留 {info['total']} 条原始候选，{info['unmapped']} 条未直接映射正文，{info['disjoint']} 条虽有登记但与正文没有共同的引用块。另有 {info['matchedClaim']} 条正文与同主题命题共享原始数字块，属于检索提示。见[候选流向](output/candidates.csv)、[反向对应](output/reverse.csv)、[输入索引](output/inputs.csv)与[运行说明](RUNBOOK.md)。",'',
 '处理时保留了 Henry Fund 首次提取超时及同输入重试的记录。6Σ 有 70 条候选带额外的序号列，按原内容恢复并另行归并。该报告全文审读只给出缺口说明，补做独立的已提取陈述间支持关系定位，没有增加或更改主陈述。ABCG 与 Krause 数值末稿缺少开头，使用上一轮可解析的完整规格，不根据证明成败选择版本。未解析成功的版本保留摘要。','',
 '上轮评审附有完整编号原文。本轮把整条引文是否足够单列，只展示该陈述引用的块。两次对同一封存旧稿的引文判定波动较大。相同流程复评有助于比较，但评审是单次模型判断，不能当成人类专家标注。']
 lines+=['','## 结论与边界','',
 '固定主题的共同完整数由 34/48 提高至 46/48。按本轮方式复评旧稿为 30/48。新稿中 Krause 的评级理由及 6Σ 的核心驱动仍不完整。前者缺少对评级门槛缺证的交代，后者缺少对结构性和周期性的辨别。语义与引文三项同时通过为 1,121/1,401，按篇等权是 80.8%。单看两轮语义支持，新稿 96.1% 高于原始旧分数 92.5%，低于同协议复评的 97.5%。不宜认定纯语义理解能力有稳定提高。','',
 '正式命题中，语义与全部输入均获支持的比例从 29/40 升至 78/103，提高约 3.2 个百分点。严格直接覆盖也从 4/48 升至 9/48，仍主要是财务数字与局部估值关系。完整投资论证通过数仍是零。新方法增加了提取、审核与计算量，也改变了陈述粒度，不能把增益全归于取消条数限制。','',
 '评审摘要可能与同一会话的逐项记录冲突。6Σ 的数学摘要声称没有直接核验主题，但其第 10 项明确给出 D 并列出两条价格与回报关系，另两轮也认可。统计始终按可追溯的逐项 ID 判定。原始评语仅供诊断，不用来改分。','',
 '[候选与评审过程](RUNBOOK.md) · [三列对照](output/paired.csv) · [全部候选](output/candidates.csv) · [原文与命题对应](output/reverse.csv)']
 Path('README.md').write_text('\n'.join(lines)+'\n')


def bundle():
 import offline,compare
 d=assembled()
 ui(d);report(d);offline.run()
 assert d['baseline']==sha(BASE.parent/'six_default/output/scores.json')
 checks=[]
 for p in sorted(Path('logs').glob('*.jsonl')):
    stream=[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    done={t['tool_use_id'] for e in stream if e.get('type')=='user' for t in e['message']['content'] if t.get('type')=='tool_result' and not t.get('is_error') and 'Traceback (' not in str(t.get('content'))}
    for event in stream:
        if event['type']!='assistant':continue
        for t in event['message']['content']:
            if t.get('id') in done:
                cmd=t['input'].get('command','')
                if re.fullmatch(r'\S+python3 audit.py \w+',cmd):
                    checks.append(dict(stage=cmd.split()[-1],session=hashlib.sha256(event['session_id'].encode()).hexdigest(),model=event['message']['model']))
 assert {'setup','layout','refresh','segment','benchmark','control_score','scores'}<={z['stage'] for z in checks}
 assert all('--model' not in Path(p).read_text() for p in ['sem.py','run_default.py'])
 assert {s['model'] for s in checks}==set(d['model'])
 seal(O/'release-host.json',dict(host='Claude Code',backend=d['model'],entries=checks,aggregate=sha(O/'scores.json'),view=sha('index.html')))
 files=[*Path('.').glob('*.py'),Path('Verified.lean'),Path('Verified.log'),Path('protocol.json'),Path('layout.json'),Path('report.html'),Path('inspect.cjs'),Path('index.html'),Path('README.md'),*Path('output').glob('*.json'),*Path('output').glob('*.csv'),*Path('control/output').glob('*.json')]
 target=ROOT/'releases/finlean-p06b1-adaptive.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p)
    z.writestr('SHA256SUMS',''.join(sha(p)+'  '+str(p)+'\n' for p in files))
 with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    with zipfile.ZipFile(target) as z:
        assert not z.testzip();z.extractall(root)
    for l in (root/'SHA256SUMS').read_text().splitlines():
        h,n=l.split('  ',1);assert sha(root/n)==h
    subprocess.run([sys.executable,'-B','offline.py'],cwd=root,check=True)
    play(root)
 target.with_suffix('.zip.sha256').write_text(sha(target)+'  '+target.name+'\n')
 print('release verified',len(files),sha(target))

