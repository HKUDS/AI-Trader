"""Read-only attribution of the existing P0-4c records, separate from the frozen release."""
import json,sys,re,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from .store import PROJECT,DEFAULT_CORPUS as ROOT
D=ROOT/'dynamic'
def read(f):return json.loads(f.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def data():
    release=read(D/'delivery.json')
    assert all(sha(PROJECT/p)==v for p,v in release['digests'].items())
    for item in sorted(read(D/'index.json')['reports'],key=lambda x:(x['date'],x['publisher'],x['source'])):
        h=item['source'];pg=read(D/h/'program.json');doc=read(D/h/'document.json')
        assert h==pg['source']==doc['source']==sha(ROOT/'raw'/(h+'.'+doc['kind']))
        yield h,pg,doc['blocks'],read(D/h/'candidate.json')['reply']
def inventory():
    c=Counter();p=Counter()
    for h,f,B,reply in data():
        a=[i['why']+('/'+i['stage'] if i['why']=='no_disclosure' else '') for i in f['gaps']]
        print(h[:5],f['date'],len(f['pending']),len(a),','.join(x for x in a if x not in ['missing_issuer_policy','missing_admissible_quote','qualitative_drivers_do_not_identify_amounts','independent_target_not_established']))
        c.update(a);p.update(i['reason'] for i in f['pending'])
    print(c,p)
def scan():
    for h,f,B,r in data():
        if f['publisher']=='DBS':continue
        texts=[(b['id'],b['text']) for b in B if not (b.get('hidden') or b.get('chrome'))]
        patterns=[r'(?i)\b(?:DCF|discounted cash flow|free cash flow|cash flow|cashflow|CFO|FCF)\b',r'(?i)(?:closing price|as of |total return|rating system|last price|recommendation guide|share price.{0,15}(?:US\$|USD)|price.{0,10}at US\$|price of US\$)',r'(?i)(?:log in|view full report|download full)']
        print(h[:5],f['date'],*[','.join(str(i)+':'+m.group()[:22] for i,t in texts for m in re.finditer(p,t))[:140] or '-' for p in patterns])
        for x in f['gaps']:
            if x['why']=='sidebar_conflict':print([f['nodes'][i]['quote'] for i in x['inputs']])
    print('Quote issues')
    import unicodedata
    def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',s).lower())
    n=0
    for h,f,B,r in data():
        for x in f['pending']:
            n+=1
            if x['reason']!='quote_mismatch':continue
            q=x['phrase'];t=B[x['block']]['text']
            print(n,'local' if norm(q) in norm(t) else [b['id'] for b in B if norm(q) in norm(b['text'])],q[:53])


from collections import OrderedDict
import csv,io
P={
 'rating_scope':('评级语境',178),'ambiguous_or_derived':('概念歧义或误用推算项',176),'unregistered':('建议新增概念',176),'quote_mismatch':('引文未逐字命中',173),'span_ambiguous':('同一片段多次出现',201),
 'peg_context':('交易倍数与定价假设',183),'target_context':('目标价语境',181),'goal_scope':('结论与陈述角色不匹配',179),
 'protocol':('候选字段协议',162),'date_review':('日期定位',166),'delta_not_level':('增量误作水平',187),'ticker_missing':('交易代码未提取',165),'later_than_title':('行情晚于标题日期',214)}
G={'qualitative_drivers_do_not_identify_amounts':('定性驱动无法确定金额',192),'independent_target_not_established':('未独立推导目标价',194),
'missing_issuer_policy':('未取得适用评级政策',141),'missing_admissible_quote':('未取得合格参考股价',142),
'missing_discounted_cashflow_inputs':('DCF 参数清单未闭合',167),'no_disclosure':('阶段无入边',191),
'no_attested_method':('未确认定价方法',168),'missing_unambiguous_target':('没有唯一目标价',143),'need_independent_per_share_base':('每股估值基础未验证',160),
'sidebar_conflict':('侧栏与正文目标价不一致',134),'post_title_only':('评级依赖后日行情',197)}
S={'valuation':'估值','target':'目标价','profit':'利润','business':'业务','cash':'现金流','rating':'评级','goal':'结论'}
CLS=['原文可见差异','同一日期问题的衍生记录','自动化候选与校验','系统规则与派生状态','当前材料或口径不足','任务适用性待确认']
MAP={38:[35],44:[39],45:[39],46:[33],57:[29],58:[29],62:[29],100:[46],115:[126],116:[127]}
MORE={43:[35,39],69:[25],89:[25],114:[25],102:[59,60],117:[31],118:[34],122:[68],123:[2,21,57],124:[2,32,57],125:[2,47,57],126:[2,51,57],101:[42],120:[45],41:[27],121:[2],103:[59],74:[148],130:[25],115:[122,84],116:[122,85]}
SUB={'定位到另一块':list(MAP),'跨块或跨栏':[102,117,118,122],'大小写或撇号':[25,83,85,86,87,88],'缩写省略':[37,48],'并列、符号或条件作用域':[30,31,33,40,64,65,74,76,84,93,98,107,108,110],'误加货币单位':[21]}
def pending(n,x,notes):
    key=x['reason'];lab,line=P[key]
    if key=='quote_mismatch':lab+=' · '+next(k for k,v in SUB.items() if n in v)
    group=0 if n==123 else 1 if n in (124,125,126) else 2
    effect='核对业务或财务口径，不能单凭该候选判断评级变化。'
    if key in ['date_review','protocol','ticker_missing']:effect='影响定位或归档，不直接改变目标价。'
    if n in (123,124,125,126):effect='同一日期事件。标题日的 BUY 检验禁用未来行情。'
    if n in (21,41,61,68,95,98,103,115,116,121,128):effect='涉及重要输入，另有已定位证据。此警报未证明计算结果错误。'
    if n in (8,12,13,77,78,81,82,99,101,104,113):effect='正确拦截可避免错误定价或误用评级条件。'
    if key=='goal_scope' and 'Status:' in x['phrase']:effect='只影响评级动作拆解，不意味着正文评级丢失。'
    return group,lab,notes[n],effect,[x['block']] if x.get('block')!=None else [],line
def gap(h,f,B,x):
    key=x['why'];lab,line=G[key];stage=x['stage']
    nodes=f['nodes']
    refs=[nodes[i]['block'] for i in x['inputs'] if 'block' in nodes[i]]
    def pick(c):
        return sorted({v['block'] for v in nodes.values() if v.get('concept')==c and 'block' in v and v['origin']=='pattern'})
    title=pick('meta.date')[:1]
    target=[i for i in pick('valuation.target_price') if not B[i]['text'].startswith('Target Price:')]
    reading=next(([b['id']] for b in B if re.search(r'(?i)download full PDF|view full report',b['text'])),[])
    early=h[:5] in ['39548','ad04a'];is_dbs=f['publisher']=='DBS'
    cause=3;impact='不新增一个独立错误。'
    if key=='qualitative_drivers_do_not_identify_amounts':
        note='程序无条件给每份材料追加这行，没有逐项测试管理层或券商是否提供数量关系。应对每个业务驱动分别检查销量、单价、产能、利润率等桥接前提。'
        refs=sorted({v['block'] for v in nodes.values() if v.get('concept','').startswith('business.')})[:2] or title
        impact='不能据此认定研报没有量化业务假设。'
    if key=='independent_target_not_established':
        note='没有生成一条独立目标价计算路径。上游缺输入、算子未接通或文档无需定价都能触发，属于汇总状态。'
        refs=target[:1] or title
        impact='无法独立重建目标价，不能推出原目标价错误。'
    if key in ['missing_issuer_policy','missing_admissible_quote','no_attested_method','missing_unambiguous_target']:
        cause=5 if early else 4
        refs=target[:1]+reading if not early else [25]+([38,39] if h[:5]=='39548' else [35,36,37])
        if early:
            note=('这篇给出交易观点 Buy Trade 和技术阻力位，也讨论交易市盈率。' if h[:5]=='39548' else '这篇是业绩快报，正文比较业绩与一致预期。')+'先判断能否要求完整的目标价和评级链，不能统一扣分。'
            impact='不宜纳入同一套评级复算分母。'
        elif key=='missing_issuer_policy':
            note='可读网页中的评级标签不足以确定该机构当时的评级档位、比较基准、期限与收益定义。现有自动规则还偏向 BUY 的 12 个月分档。需同期政策页，不借用 DBS 标准。'
            impact='可读出机构建议，尚不能按其政策独立判定。'
        elif key=='missing_admissible_quote':
            note='未绑定与建议同一时点、同一股本口径的参考股价。目标价与交易倍数都不能替代它。当前行情标签解析主要覆盖 PDF，网页快照也未确认合格参考价。'
            impact='缺回报率分母，不能重算目标收益。'
        else:
            note='网页摘要给出了目标价，未确认由何种公式得出。'+('交易 P/E 和历史参照值不能直接作为目标定价倍数。' if f['date']!='2025-01-08' else '维持前值不代表披露估值模型。')
            impact='需估值页或明确的定价公式。'
    if key=='missing_discounted_cashflow_inputs':
        direct=any(re.search(r'\bDCF\b|discounted cash flow',b['text'],re.I) for b in B if not b.get('chrome') and not b.get('hidden'))
        note=('正文明确提到 DCF。' if direct else '本页未见明确的 DCF 字样，程序可仅凭 WACC 进入此分支。')+'此分支固定列出模板参数，仅按是否取得 WACC 和 g 删减，未对其余输入逐个尝试绑定。不能据此认定原文缺失清单内每一项。'
        impact='当前 DCF 无法独立求值。先核方法、现金流、净债务、股数和终值，区分模板参数与实际必需参数。'
    if key=='no_disclosure':
        lab+=' · '+S[stage]
        note='规则只测试图中有无该阶段的直接入边，没有全面审阅原文。'
        if stage=='cash':
            note+='与同篇 DCF 未闭合相关。这里只认 FCF、CFO、CAPEX，资产负债表的现金余额不等于自由现金流。'
            refs=pick('valuation.wacc')[:1] or target[:1]
        if stage=='profit':
            note+='本篇明确给出 FY23 净利率 16% 和 FY24e 预期 29%，部分利润信息漏接。'
            refs=[64,37];impact='遗漏利润率信息，需要重新连接收入与利润。'
        if stage=='valuation':
            note+='未连接相应估值节点，与本篇未确认方法部分重叠。'
            if f['date']=='2025-09-04':note+='正文还写有约 41.8 倍交易 P/E 和 41.7 倍历史均值，缺边不等于没有估值评论。'
            refs=target[:1] or title
        if stage in ('rating','target'):
            note+='补充材料未必提供标准化公司评级和目标价。'
            refs=title
    if key=='need_independent_per_share_base':
        pb=x['required']=='finance.bvps'
        note=('20 倍 FY27F P/BV 需要同期间每股净资产。250 ÷ 20 = 12.50 美元。' if pb else '13 倍 CY27F P/E 需要同期间每股盈利。200 ÷ 13 ≈ 15.38 美元。')+'倒算只能说明所需水平。没有确立独立同口径输入，且当前代码默认每股基础未知，又排除仅由宿主提供的数字。'
        cause=4;impact='混合原因。可检验给定目标价后的评级，不能拿反推值证明目标价。';refs+=target[:1]
    if key=='post_title_only':
        cause=1;note='同一笔 11 月 20 日收盘价晚于标题日 11 月 18 日。本行对应'+('大盘' if nodes[x['inputs'][2]]['qualifier']=='large' else '小盘')+'分支，和另一分支共用行情。'
        impact='18 日当时不能做该项评级检验。不是两笔独立日期错误。';refs+=[2,57]
    if key=='sidebar_conflict':
        cause=0
        note=('正文为 685 美元，网页侧栏为 6,685 美元。前文及后续引用支持 685，疑似网页录入或展示错误。应保留两值并取原始发版证据。' if f['date']=='2023-11-27' else '正文为 1,400 美元，侧栏为 140 美元。与 NVIDIA 一拆十的数值关系一致，但不能证明网页何时调整或两个字段采用了什么口径。')
        impact='会改变读入的目标价。本次使用正文值，未凭此认定券商评级错误。'
    return cause,lab,note,impact,refs,line


def assemble():
    rows=[];counts=Counter();notes={}
    for s in Path(__file__).with_name('issue_notes.tsv').read_text().splitlines():
        kk,v=s.split('\t')
        for k in kk.split(','):
            assert int(k) not in notes
            notes[int(k)]=v
    assert sorted(notes)==list(range(1,131))
    explicit=0;known=[];byid={}
    for h,f,B,reply in data():
        byid[h[:5]]=f
        if any(x['why']=='missing_discounted_cashflow_inputs' for x in f['gaps']):
            if any(re.search(r'\bDCF\b|discounted cash flow',b['text'],re.I) for b in B if not b.get('chrome') and not b.get('hidden')):explicit+=1
        ispdf=f['publisher']=='DBS'
        for k in ('pending','gaps'):
            for idx,x in enumerate(f[k]):
                counts[k]+=1;n=counts[k];a=k=='pending'
                reason=x['reason'] if a else x['why']
                cause,label,note,impact,refs,line=pending(n,x,notes) if a else gap(h,f,B,x)
                if a:
                    refs+=MORE.get(n,[])+MAP.get(n,[])
                    if n in MAP:assert x['phrase'] in B[MAP[n][0]]['text']
                    if n in (89,114):assert x['phrase'].split('|')[3] in B[25]['text']
                    if n in [115,116]:assert any(v.get('block')==MAP[n][0] and v['origin']=='grid' and v['quote']==x['phrase'] for v in f['nodes'].values())
                code='c4_claims.py' if a else 'c4_graph.py'
                if a and 124<=n<=126:line=117
                locator='research_pipeline/'+code+':'+str(line)
                unique=list(dict.fromkeys(refs))
                evidence=[]
                for b in unique:
                    z=B[b];loc=z['loc']
                    location=loc['xpath'] if 'xpath' in loc else 'p.'+str(loc['page'])+' · '+str(loc['bbox'])
                    evidence.append(dict(block=b,text=z['text'],location=location))
                assert evidence,(h,n)
                atext=x.get('phrase','')
                rid=('P' if a else 'G')+str(n).zfill(3)
                raw=json.dumps(x,ensure_ascii=False)
                link='dynamic/'+h+'/program.json#/'+k+'/'+str(idx)
                rec=dict(id=rid,kind='候选' if a else '缺口',reason=reason,label=label,cause=CLS[cause],note=note,
                      impact=impact,origin=locator,broker='DBS' if ispdf else 'Phillip',date=f['date'],source=h,
                      file='raw/'+h+'.pdf' if ispdf else '',evidence=evidence,phrase=atext,raw=raw,path=link,document='dynamic/'+h+'/document.json')
                rows.append(rec)
                if cause in (0,1):known.append((rid,h[:5],reason,atext))
    assert len(rows)==265 and counts=={'pending':130,'gaps':135}
    assert [sum(x['cause']==k for x in rows) for k in CLS]==[3,5,126,81,42,8]
    assert sorted(sum(SUB.values(),[]))==[int(x['id'][1:]) for x in rows if x['reason']=='quote_mismatch']
    assert explicit==2
    for f in byid.values():
        assert any(z['why']=='independent_target_not_established' for z in f['gaps'])
        assert any(z['why']=='qualitative_drivers_do_not_identify_amounts' for z in f['gaps'])
        if f['publisher']=='DBS':
            assert all(v['shareBasis']=='unknown' for v in f['nodes'].values() if v.get('origin') in ['host','grid','pattern'] and v['unit']=='USD/share')
            assert not [v for v in f['nodes'].values() if v.get('concept') in ['finance.eps','finance.bvps'] and v.get('origin') in ('grid','pattern') and v['value']!=None]
    assert not [r for r in byid['aa61c']['rules'] if not r['afterTitle']]
    print('Raw differences and propagation:',known)
    print('DCF explicitly named',explicit, 'classes',dict(Counter(x['cause'] for x in rows)))
    print('gap by stage',Counter(x['label'] for x in rows if x['kind']=='缺口'))
    return rows
def build():
    rows=assemble()
    template=Path(__file__).with_name('issue_review.html').read_text()
    html=template.replace('__RECORDS__',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c'))
    (ROOT/'issue_review.html').write_text(html)
    p=ROOT/'issue_review.csv'
    with p.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream);w.writerow('编号 类别 券商 日期 快照SHA256 原因码 具体项目 归因 原候选 逐条判断 结论影响 触发代码 证据及位置 原始记录 记录路径'.split())
        for x in sorted(rows,key=lambda t:(t['kind'],t['id'])):
            values=[x[k] for k in ['id','kind','broker','date','source','reason','label','cause','phrase','note','impact','origin']]
            values+=['\n'.join('块 %s · %s · %s'%(b['block'],b['location'],b['text']) for b in x['evidence']),x['raw'],x['path']]
            w.writerow(["'"+s if s.startswith(('=','+','-','@')) else s for s in values])
    with p.open(encoding='utf-8-sig') as stream:
        out=list(csv.reader(stream))
        assert len(out)==266 and len(set(r[0] for r in out[1:]))==265
    assert json.loads(html.split('id="records">')[1].split('</script>')[0])==rows
    print('CSV and HTML',len(rows),sha(p))

def check():
    import subprocess,os
    subprocess.run(['node','research_pipeline/check_issues.cjs'],check=True,env=dict(os.environ,NODE_PATH=str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')))
    rows=assemble()
    assert len([x for x in rows if x['cause'] in CLS[:2]])==8
    print('Independent differences: 3. Additional records from the same event: 5. Combined: 8.')
if __name__=='__main__':{'scan':scan,'assemble':assemble,'build':build,'inventory':inventory,'check':check}[sys.argv[1]]()
