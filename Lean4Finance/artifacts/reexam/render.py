from pathlib import Path
import json,html,hashlib,urllib.parse,subprocess,os,csv
from decimal import Decimal as D
from openpyxl import load_workbook
tree=json.load(open('../maotai/tree.json'));pin=tree['sha']
def src(title,p,base='cn-redemption-shock'):
 b=p.read_bytes();blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 path,=[x['path'] for x in tree['tree'] if x['path'].startswith('public_tasks/'+base+'-long/') and x['sha']==blob and x['path'].endswith(p.name if p.name!='brief.md' else 'instruction.md')]
 url='https://github.com/MiniMax-AI/Finance-Last-Exam/blob/'+pin+'/'+urllib.parse.quote(path)
 return (title,url,p)
f=Path('../fle-data');s=f/'source'
def find(n):return next(s.rglob(n))
cn=src('7月减仓方案与执行记录.md',find('7月减仓方案与执行记录.md'))
en=src('英文执行记录 · july-reduction-plan-and-execution-record_EN.md',find('july-reduction-plan-and-execution-record_EN.md'))
brief=src('英文题面 · instruction.md',f/'brief.md')
before=src('持仓表_20240712.csv',find('持仓表_20240712.csv'));after=src('持仓表_20240816.csv',find('持仓表_20240816.csv'))
daily=src('大族数控_日线.csv',find('大族数控_日线.csv'))
book=src('600519_财务数据_导出_20250115.xlsx',next(Path('../maotai/source').glob('*20250115.xlsx')),'maotai-valuation')
esc=html.escape
def lines(a):return a[2].read_text(encoding='utf-8-sig').splitlines()
def quote(a,i,part=None):
 t=lines(a)[i-1];assert not part or part in t
 return '<div class="ref"><a href="'+a[1]+('?plain=1' if a[2].suffix=='.md' else '')+'#L'+str(i)+'">'+a[0]+' · 第 '+str(i)+' 行 ↗</a><blockquote>'+esc(part or t)+'</blockquote></div>'
def table(headers,rows):
 return '<table><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
def page(i,topic,status,title,refs,analysis,q,need):
 return f'''<article id="p{i}"><header>FINLEAN　/　FLE 复审版　 ·　 {topic}<span>0{i}　/　04</span></header><h1>{title}</h1><b class="tag">{status}</b><h2>原文与定位</h2>{refs}<h2>复核依据</h2>{analysis}<section><strong>请专家判断</strong><p>{q}</p><small>建议补证　{need}</small></section><div class="entry"><label>复核意见　<select aria-label="第{i}项判断"><option>待复核</option><option>同意初判</option><option>不同意初判</option><option>证据不足</option><option>有其他解释</option></select></label><textarea aria-label="第{i}项备注" placeholder="请写明采用的口径、理由或需要补充的材料"></textarea></div><div class="paper">□ 同意初判　　 □ 不同意　　 □ 证据不足　　 □ 其他　　复核人 ____________<br>依据或修订意见 _________________________________________________________<br>________________________________________________________________________</div><footer>FLE 公开长版 · {pin[:12]}　｜　行号从 1 起，含表头、空行和注释。蓝色文字可打开原件。</footer></article>'''
out=[]
rows=list(csv.reader(lines(daily)[99:124]));amt=sum(int(x[5]) for x in rows)
assert len(rows)==25 and amt==398235807 and lines(daily)[8].split(',')[5]=='amt'
qty=sum(D(x[5])/10/D(x[2]) for x in rows);assert int(qty)==1303705
assert int(D(60500000)/D('31.42')-636153)==1289372
refs=quote(cn,7,'单票单日卖出不超过该股当日成交额的 10%，组合单日卖出不超过 0.6 亿元。')+quote(cn,21)+quote(cn,25)+quote(en,25)
a=f'''<p><a href="{daily[1]}#L100-L124">大族数控_日线.csv · 第 100–124 行 ↗</a>　2024 年 7 月 15 日至 8 月 16 日，共 25 日。F 列 amt 是成交额（元），C 列 high 是日内最高价。</p>'''
a+=table(['核对项','按原数复算'],[['逐日卖满 10%','398,235,807 × 10% = 39,823,580.70 元'],['记录为 0.38 亿元','按最近 0.01 亿元舍入，实际额低于 38,500,000 元'],['差额','即使按舍入上界计算，仍差 1,323,580.70 元']])
a+=f'''<p>股数交叉检查　逐日用 10% × 成交额 ÷ 当日最高价再相加，至少约 130.37 万股。若只有卖出，按期初金额 0.60 亿元的舍入上界和 31.42 元收盘价，最多净卖出约 128.94 万股。见<a href="{before[1]}#L25">期初第 25 行</a>和<a href="{after[1]}#L24">期末第 24 行</a>的 636,153 股。</p><p>若“按上限”指按上限挂单、受组合额度约束或只表示不超限，则上述等式不适用。未发现超限交易的证据。</p>'''
a+='<p><strong>复审</strong>　七股联合核对有解。7 月 15、16 日各少卖 91.179035 万元、组合各满 6,000 万元，其余日期卖满单票限额，即可对上原表。也有组合始终不满的解。两者均非实际流水。</p>'
out.append(page(1,'基金赎回 · 交易执行','撤回错误指控 · 组合限额可解释','大族数控是否每天实际卖满 10%？',refs,a,'英文 at the daily cap 是否承诺每天实际成交达到单票上限？若是，成交额和股数如何与执行记录同时成立？','逐日委托、成交与撤单明细，组合当日额度的分配记录。'))
refs=quote(brief,5,'After the 16 August 2024 close (market flat, computing-power names rebounding), sales reports ~RMB 100M single-day redemptions (normal settlement).')+quote(brief,7,'RMB 100 million went out in a single day')+quote(cn,27)+quote(cn,31)+quote(brief,14,'Evaluate the contractual consequences of funding the outflow from cash alone and model how the portfolio handles sustained multi-day redemption pressure starting from the 16 August close.')
a='''<p>题面要求从 8 月 16 日收盘状态制定支付方案，倾向于把约 1 亿元视为待应对的需求。但“销售反馈”“净值确认”“资金划付”可能发生在不同时间。上级的口头说法本身不能当作清算记录。</p>'''
a+=table(['待确认的状态','对计算的影响'],[['当日申请是否已计入 6.50 亿元','影响历史净赎回与新增需求是否重复'],['是否已确认赎回应付款','影响 12.96 亿元净值是否还应调整'],['是否已经支付或冻结资金','影响 1.85 亿元中的实际可支配余额']])
a+='<p>若从 1.85 亿元直接再扣 1 亿元，账面余 0.85 亿元。该算式仅在尚未扣款且被划付金额确为 1 亿元时适用。单日赎回额与期间净赎回额也需区分。未证明存在两个同时兼容所有材料的状态。</p>'
contract=src('产品合同与风控条款摘要',find('产品合同与风控条款摘要.md'))
a+='<p><strong>复审</strong>　11.11 + 1.85 = 12.96 亿元，简表未显出额外 1 亿元应付款。结合收盘后获知、仍需筹资，宜以当前余额为起点处理一次待支付需求。<a href="https://www.csrc.gov.cn/shenzhen/c105614/c2939548/content.shtml">深圳证监局说明</a>区分申请、确认与划付。不能据上级口语断言已支付。</p>'
out.append(page(2,'基金赎回 · 会计时点','有合理的主读法 · 不列为错误','1 亿元赎回已经计入哪些余额？',refs,a,'按题面和正常结算惯例，哪一时点是压力测试的起点？请分别判断累计净赎回、期末净值、现金是否已经反映这笔申请。','当日申赎确认单、净值表中应付赎回款、银行划款时间。'))
refs=quote(before,1)+quote(before,4)+quote(cn,24)+quote(after,5)
fund=json.load(open('../fle-next/results/sources.json'))['fund'];ext={x['key']:x['url'] for x in json.load(open('../fle-next/results/external.json'))}
a='<p>外部原件仅作事后审计。两份实施公告第 1 页列示登记日、派息日及每股分配额。</p>'+table(['发行人公告','登记日','发放日','每股税前'],[[f'<a href="{ext[k+".pdf"]}">{v["name"]} ↗</a>',v['record'],v['payment'],v['rate']+' 元'] for k,v in fund['dividends'].items()])
a+=f'''<p>按<a href="{after[1]}#L12">期末第 12 行</a>工业富联持股未变、用<a href="{before[1]}#L28">期初第 28 行</a>烽火通信市值和收盘价近似反推登记日股数，税前合计约 265.69 万元，金额与“约 266 万元”相容。烽火登记日在期初之前，权益股数仍须核对。</p><p>烽火发放日恰为期初收盘日。若当时已入账，再作期间流入会重复计入。发放日不能证明基金到账时间，期末备注也未分列两只股票的应收余额。</p>'''
a+='<p><strong>复审</strong>　按 0.08% 计费和期初持股估计，两笔均新增、卖出 4.3300 亿元，或只新增工业富联、卖出 4.3345 亿元，均可对上七股汇总、现金、净值和 15 项权重。只有后一种避免把期初已含的烽火再计入。两种是数值可行性检查，不能证明到账。<a href="https://www.amac.org.cn/hyyj/hjtj/202405/P020240530424712416888.pdf#page=13">协会核算指引</a></p>'
a+=f'<p>若按待付 1 亿元、无其他冻结和市值变动、扣掉全部约 266 万元股利，支付后现金约 8,234 万元，占 11.96 亿元约 6.88%，仍高于<a href="{contract[1]}?plain=1#L38">题包 5% 门槛</a>。此处仅作单日测算。</p>'
out.append(page(3,'基金赎回 · 股利与现金','会计用语需澄清 · 未证实重复计算','“期间收到”与“含应收股利”如何衔接？',refs,a,'7 月 12 日的 4 亿元现金是否已含烽火股利？8 月 16 日两笔股利各有多少已到账、多少仍为应收？可用于赎回的现金应取多少？','登记日持仓、两期托管对账单、应收股利明细及结算流水。'))
w=load_workbook(book[2],data_only=False);counts=[sum(c.data_type=='n' and c.value is not None for c in sh['G'][3:]) for sh in w]
assert counts==[28,41,21] and all('2024年报列为空' in sh['A1'].value and sh['G3'].value=='2024年报' for sh in w)
refs=f'<a href="{book[1]}">{book[0]} ↗</a><p>三张表 A1 均写有以下说明，G3 均标为“2024年报”。</p><blockquote>{esc(w.worksheets[0]["A1"].value)}</blockquote>'
refs+=table(['工作表','G4 对应科目','G4（百万元）','G列数值个数'],[[sh.title,sh['A4'].value,format(sh['G4'].value,',.1f'),c] for sh,c in zip(w,counts)])
early=json.load(open('../fle-next/results/early.json'))['url']
pages=json.load(open('../fle-next/results/sources.json'))['moutai']['reportPage']
a=f'''<p>逐表从 G4 起统计数值，合计 28 + 41 + 21 = 90。可在空白工作簿引用相应原表 G 列用 COUNT 复核，G3 是文本，不计入数值。</p><p><a href="{early}">2025 年 1 月 3 日经营公告 · 第 1 页 ↗</a>　公司预估营业总收入约 1,738 亿元，未经审计。</p><p><a href="{ext['mt24.pdf']}#page={pages}">2024 年报 · 第 {pages} 页合并利润表 ↗</a>　营业总收入 174,144,069,958.25 元，按百万元一位小数得到 174,144.1，与旧导出 G4 吻合。年报批准报送日为 2025 年 4 月 1 日。</p><p>可确认“列为空”与实际内容矛盾。现有材料不能确定填入时间。任务估值日是 2026 年 9 月 30 日，不能据此断言最终估值使用了未来信息。</p>'''
ref=next(x for x in tree['tree'] if '/maotai-valuation-long/steps/q1/instruction.md' in x['path'])
url='https://github.com/MiniMax-AI/Finance-Last-Exam/blob/'+pin+'/'+ref['path']+'?plain=1#L7-L9'
a+=f'<p><strong>复审</strong>　90 个值与 2026 年 4 月和 9 月两版同名科目均相符。<a href="{url}">原题第 7–9 行</a>要求自己辨别版本，出现差异以原件为准。仅限旧快照的标注问题。</p>'
out.append(page(4,'茅台估值 · 历史快照','仅确认标注矛盾 · 未证明前视偏差','标明留空的年报列为什么有 90 个数字？',refs,a,'这份文件能否作为 2025 年 1 月 15 日的原始快照使用？应纠正表头、版本标签，还是将其排除出历史时点分析？','导出日志、原始快照、后续回填或合并记录。'))
appendix='<article id="data"><header>复算附页　/　第 1 项<span>附录 A</span></header><h1>大族数控每日成交额</h1><p>原表第 100–124 行。金额复算用 SUM(F100:F124) × 10%。股数下界按各行 F ÷ C × 10% 后求和。保留原始 CSV 的注释行及表头。</p>'+table(['原行','日期','最高价 C（元）','成交额 F（元）','10%（元）'],[[i,x[0],x[2],f'{int(x[5]):,}',f'{int(x[5])/10:,.1f}'] for i,x in enumerate(rows,100)]+[['','合计','',f'{amt:,}',f'{amt/10:,.1f}']])+f'<footer>证券代码 301200.SZ　·　<a href="{daily[1]}">原始日线 ↗</a>　·　FLE 提交 {pin[:12]}</footer></article>'
Path('review.html').write_text(Path('start.html').read_text()+''.join(out)+appendix+Path('end.html').read_text())
subprocess.run(['node','print.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True)
from pypdf import PdfReader
pages=PdfReader('review.pdf').pages
print('pages',len(pages),[(len(p.extract_text()),len(p.get('/Annots',[]))) for p in pages])
assert len(pages)==5 and all(p.get('/Annots') for p in pages)
