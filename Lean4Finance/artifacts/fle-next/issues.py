from audit import *
from sourcecheck import page
import csv
def provenance():
 reg=read(R/'registered.json')+read(R/'external.json')+[read(R/'early.json')]+read(R/'quarter.json')['docs']+read(R/'period.json')['docs']+read(R/'contexts.json')
 assert len(reg)==len({x['key'] for x in reg})
 for x in reg:
    assert sha(S/x['key'])==x['sha256']
    assert '/tests/' not in x['url'] and '/rubric' not in x['url'].lower()
    if x.get('blob'):
        b=(S/x['key']).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==x['blob']
 deps=[FUN/p for p in ['daily.csv','liquidity.json','positions.json','transactions.json','verified.json','sources.json','Reconcile.log','Reconcile.lean']]
 deps+=[MA/'evidence'/p for p in ['hf.json','all.json','inventory.json','sources.json','audit.json','supplement.json','bridge.json']]
 deps+=[MA/'evidence'/(k+'.graph.json') for k in ('a041eb032','127dc5b6b','f1e959807','dd78fcdb8','925735adf','fb98970c9','2499a519c')]
 deps+=[MA/'verified.json',MA/'Workbook.log',MA/'Workbook.lean']
 for p,h in read(FUN/'sources.json').items():
    assert sha(FUN/'source'/p)==h
 for p,h in read(MA/'replay.json')['inputs'].items():assert sha(MA/p)==h
 for p in (MA/'evidence').glob('*.graph.json'):assert sha(p)==read(MA/'evidence/spec.json')['sources'][str(p.relative_to(MA))]
 save(R/'lineage.json',dict(raw=reg,prior={str(p):sha(p) for p in deps}))
 return reg
def registry():
 reg=provenance()
 src=read(R/'sources.json');w=src['wuliangye'];info=read(R/'period.json');q=read(R/'quarter.json')
 cash=read(R/'cash.json')
 def clos(graph,root):
    out=set();todo=list(graph.get(root,[]))
    while todo:
        i=todo.pop()
        if i in out:continue
        out.add(i);todo.extend(graph.get(i,[]))
    return out
 models={}
 for h in ['a041eb032','127dc5b6b','f1e959807']:
    g=read(MA/'evidence'/(h+'.graph.json'));cells=g['cells']
    rev=defaultdict(list)
    for k,v in cells.items():
        for d in v.get('direct',[]):rev[d].append(k)
    assert '东方财富导出_旧版.xlsx' in cells['模型!F5']['raw'] and cells['模型!B27']['raw']=='=#REF!'
    affected={s:sorted(clos(rev,'模型!'+s)) for s in ('F5','B27','H8','B29','B15','B28')}
    roots={'模型!F5','模型!B27'}
    cause={k:sorted(x for x in roots if x==k or k in affected[x.split('!')[-1]]) for k,v in cells.items() if v.get('blocked')}
    assert all(cause.values()) and len(cause)==33 and sum(len(s)>1 for s in cause.values())==3
    assert set(affected['H8'])=={'模型!H9','模型!H10'}
    assert set(affected['B29'])=={'模型!B30','模型!B32'}
    eps=[k for k,v in cells.items() if v['kind']=='f' and '/1256.2' in v['raw']]
    assert len(eps)==10 and '2030' in cells['模型!K4']['raw']
    models[h]=dict(file=g['meta']['file'],affected=affected,blocked=cause,eps=eps,cap=cells['模型!B29']['raw'],fixedProfit=cells['模型!H8']['raw'],first=cells['模型!G5']['raw'],equity=cells['模型!B28']['raw'])
 engine={};hf=read(MA/'evidence/hf.json')['books']
 for h,x in hf.items():
    g=read(MA/'evidence'/(h+'.graph.json'));cells=g['cells']
    disagreements={k:v['status'] for k,v in x['cells'].items() if v['status']!='相符'}
    graph={k:v.get('active',[]) for k,v in cells.items() if v['kind']=='f'}
    target='Valuation output!B52' if h=='dd78fcdb8' else '模型!B30'
    upstream=clos(graph,target)|{target}
    for k,st in disagreements.items():
        if h in models:tags=['M01' if r.endswith('F5') else 'M02' for r in models[h]['blocked'][k]]
        elif h=='ce5e15a32':tags=['T01']
        else:
            cache=cells[k].get('cache')
            tags=['N01' if cache in ('#VALUE!','#REF!') else 'N02' if st=='双侧未得数值' else 'N03' if st=='仅第三方受阻' else 'N04']
        engine[h+'|'+k]=dict(groups=tags,status=st,observedPath=k in upstream,cache=cells[k].get('cache'),formula=cells[k]['raw'],local=cells[k].get('value'),external=x['cells'][k]['val'])
 assert len(engine)==437
 assert '大族数控' in next((FUN/'source').glob('05_第二轮*/7月*.md')).read_text()
 assert 'every day at the daily cap' in (FUN/'source/english/july-reduction-plan-and-execution-record_EN.md').read_text()
 assert sum(not x['within'] for x in w['expert'])==1
 assert all(not D(x['residual']) for x in w['ledger']) and all(not D(x['diff']) for x in q['eps'])
 assert len(w['ledger'])==90 and len(q['eps'])==6
 ledger=[]
 def emit(id,status,title,finding,impact,nextstep,evidence):
    ledger.append(dict(id=id,status=status,title=title,finding=finding,impact=impact,needed=nextstep,evidence=evidence,engineRows=sum(id in z['groups'] for z in engine.values())))
 emit('M01','缺证','旧文件断链','三版 F5 引用缺失旧表。新表 H4 为营业总收入，H5 为营业收入，差额 3,216.1 百万元对应 H6 利息收入。','每版 31 个下游格，包含 B28、B30、B32。按地址套用会错科目。','索取旧表与行名映射。','模型 F5 → K5 → K8 → B24 → B25 → B26 → B28 → B30 → B32，利润表 H4:H6')
 emit('M02','已确认','净现金引用损坏','三版 B27 为 =#REF!。半年报口径下，货币资金、拆出资金、吸收存款及同业存放要分开。题目要求说明纳入依据，没有授权直接相加。','B28、B30、B32 同时受两处断点影响。每版受阻并集为 33 格。','保留断点，索取净现金范围、受限余额和金融业务估值政策。','模型 B27，任务第一问第 22 行，资产负债表 J4、J5、J31')
 emit('M03','已确认','历史快照与标注相冲突','旧表称 2024 年报列为空，三表填入 28、41、21 个数字。1 月初公告仅预估总收入 1,738 亿元，表内 G4 与 4 月正式年报的金额按显示精度吻合。','三表同一次导出合并计一件。不能视为 1 月 15 日可获得的时点快照。','查原始导出日志才能确认填入过程。','旧导出 A1、G3 及 G 列，mt_early.pdf、mt24.pdf')
 emit('M04','口径错位','股本时点与 EPS 公式','旧表 1,256.2 百万股与首轮注销前数相容。两轮注销后股本 1,250,081,601 股，半年报已经披露，三季报仅作事后复核。','B29 影响 B30 和 B32。每版 10 个 EPS 公式直接写常数，未连接 B29。净股本和加权股数另核。','按估值日股本与 EPS 的不同定义取数。','mt_2025、mt_2026 第 3 页，mt_h1、mt_after，J40 与模型 B29')
 emit('M05','待解释','固定利润与未接入的销量','H8 固定为 98,000 百万元。销量没有驱动营收，左右公式平移后与 H8 不同。','H8 仅影响 H9、H10，未进入每股估值。','查人工覆盖说明，不推定数值抄错。','模型 H8、H9、H10 及 G5:K8')
 emit('M06','口径错位','旧稿估值期与题目时点不同','旧模型止于 2030，B28 仅含终值现值和净现金。题目要求 2026 半年实际加下半年预测，2031–32 过渡，2032 起算终值。','原档只能参考。缺少显性期现金流和过渡期，4.5 年折现缺起算依据。','保留原档。新作业不能直接移用这条估值链。','第一问第 7、11、22 行，模型 B24:B28、G5:K5')
 emit('M07','缺证','增长假设期限','1 月交接说明的 15% 只涉及三年，旧模型延用五年。3 月和 5 月采用历史增速。','增长外推影响 K8 和终值，历史增速可复算不能证明预测。','索取渠道原始纪要及后两年依据。','模型说明第 3–5 行，B15 及 G5:K5')
 emit('F01','条件冲突','大族数控每日卖满的读法','25 日按成交额 10% 应约 3,982.36 万元，披露成交中心值 3,800 万元。股数下界也不相容。英文镜像亦写按上限卖出。','合并金额、股数与双语表述。仅否定每天恰好成交至上限的读法，不足以认定违规。','需逐笔委托、成交、撤单和组合额度记录。','执行记录第 7、21、25 行，大族数控日线 100–124，Reconcile.lean')
 emit('F02','缺证','股利入账跨期','烽火 7 月 11 日登记、12 日发放，期初为 12 日收盘。工业富联 8 月 14 日登记、15 日发放。中金核查的是分红安排。','若期初已含烽火且只计入工业富联，按 0.08% 费率，卖出总额仍有与净值和 15 项权重相容的区间。不能确定实际到账。','取得 7 月 11 日权益持仓、托管流水、应收明细。','fiber、fii 第 1 页，cicc 核查意见，持仓表与执行记录')
 emit('F03','舍入相容','金额、净值与权重显示','成交分项与合计相差 0.01 亿元，净值中心值与三个权重的差可由共同精度区间解释。','不记为交易差错。','保留未舍入 NAV 与现金候选范围。','liquidity.json、Reconcile.log、cash.json')
 emit('F04','舍入相容','成交均价精度','沃尔核材 3 月 22 日差 0.19 元。','不计行情录入错误。','无。','liquidity.json priceNoise')
 emit('W01','版本变更','五粮液收入确认重述','发行人调整 2025 年部分业务的收入确认。1 季度、半年及前三季共 90 行金额和 6 行 EPS 的重述桥均闭合。','2025H1 营收、归母净利润增速均由正转负。经营现金流净额保持不变。两版并存不计为题包错误。','保留原发布日期。横向可比和时点回测须分别选版。','w_old、w_new、w_exchange、w_revised、w_annual、q3_original、q3_revised')
 emit('W02','待解释','外部分析所列三季度调减额','招商证券公开分析的 12 个季度数中有 11 个按直接舍入相符。单季归母调减 1.6863307471 亿元，直接舍入为 1.7，累计数减去已舍入的前两季能得到 1.8。','差异只在二次转述口径。原始报表的累计差和单季差一致。','无原计算底稿，不判定为抄录错误。','两版三季报第 1 页，招商证券公开分析及 Shared.q3_residual')
 emit('G01','舍入相容','Meta 季度与累计额','23 个非零差额各为 100 万美元。225 个原始数可共享 70 个未舍入变量。','样本内未新增可确认的数据冲突。','不能由可行解反推真实账簿。','holdout.json、meta.json、Shared.simultaneous')
 emit('T01','工具差异','模板空白引用','7 处空白引用分别返回零和空。','模板不能作为估值样本。','保留空白语义差异。','模板 Summary → DCF!D8')
 emit('N01','来源错误值','独立公开模型的错误缓存','41 个 #REF! 与 10 个 #VALUE! 为错误缓存及其下游，不推定 51 个独立根因。','本次 B52 读取路径未依赖这些错误。M59 的备用分支有断链。','检查源引用与备用分支。','公开模型及 graph、hf 快照')
 emit('N02','工具差异','两侧重算均受阻','其他缓存仍存在，迭代和循环语义未完全复现。','不能认定为源表错误。','需支持迭代的同版本引擎。','公开模型 Input sheet C3:C4')
 emit('N03','工具差异','第三方全表求值中断','HyperFormula 在部分路径上求值中断。','全表每股估值未独立复现。局部九式已复现。','另核迭代设定。','hf.json 和 bridge.json')
 emit('N04','工具差异','第三方数值分歧','包括近似查找及受影响的下游。','未证明源值抄错，保留逐格差异。','复核排序、近似匹配与迭代。','hf.json 与 Input sheet J25、K25')
 emit('A01','工具差异','自动生成的折现规格','独立候选 B26 使用五年，B28 将多期利润均只折现一年。','候选规格缺乏依据，不能据此给原模型定错。','另核时点与现金流定义。','前次 Claude Code 盲拆候选 B26、B28')
 ids={i['id'] for i in ledger}
 assert len(ids)==len(ledger) and all(set(o['groups'])<=ids for o in engine.values())
 out=dict(groups=ledger,models=models,engine=engine,counts=Counter(i['status'] for i in ledger))
 save(R/'groups.json',out)
 with (R/'groups.csv').open('w',encoding='utf-8-sig',newline='') as p:
    f=csv.DictWriter(p,fieldnames=ledger[0].keys());f.writeheader();f.writerows(ledger)
 print('sources',len(reg),'groups',len(ledger),'statuses',out['counts'],'attribution',[(r['id'],r['engineRows']) for r in ledger if r['engineRows']])

