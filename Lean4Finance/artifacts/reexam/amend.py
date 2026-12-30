from pathlib import Path
s=Path('../expert-review/build.py').read_text()
s=s.replace('条件性冲突','撤回错误指控 · 组合限额可解释').replace('题意待澄清 · 未判错','有合理的主读法 · 不列为错误').replace('到账状态缺证','会计用语需澄清 · 未证实重复计算').replace('文件内部矛盾已确认','仅确认标注矛盾 · 未证明前视偏差')
s=s.replace('FLE 专家复核','FLE 复审版')
s=s.replace('out.append(page(1,',"""a+='<p><strong>复审</strong>　七股联合核对有解。7 月 15、16 日各少卖 91.179035 万元、组合各满 6,000 万元，其余日期卖满单票限额，即可对上原表。也有组合始终不满的解。两者均非实际流水。</p>'
out.append(page(1,""")
s=s.replace('out.append(page(2,',"""contract=src('产品合同与风控条款摘要',find('产品合同与风控条款摘要.md'))
a+='<p><strong>复审</strong>　11.11 + 1.85 = 12.96 亿元，简表未显出额外 1 亿元应付款。结合收盘后获知、仍需筹资，宜以当前余额为起点处理一次待支付需求。<a href="https://www.csrc.gov.cn/shenzhen/c105614/c2939548/content.shtml">深圳证监局说明</a>区分申请、确认与划付。不能据上级口语断言已支付。</p>'
out.append(page(2,""")
s=s.replace('out.append(page(3,',"""a+='<p><strong>复审</strong>　按 0.08% 计费和期初持股估计，两笔均新增、卖出 4.3300 亿元，或只新增工业富联、卖出 4.3345 亿元，均可对上七股汇总、现金、净值和 15 项权重。只有后一种避免把期初已含的烽火再计入。两种是数值可行性检查，不能证明到账。<a href="https://www.amac.org.cn/hyyj/hjtj/202405/P020240530424712416888.pdf#page=13">协会核算指引</a></p>'
a+=f'<p>若按待付 1 亿元、无其他冻结和市值变动、扣掉全部约 266 万元股利，支付后现金约 8,234 万元，占 11.96 亿元约 6.88%，仍高于<a href="{contract[1]}?plain=1#L38">题包 5% 门槛</a>。此处仅作单日测算。</p>'
out.append(page(3,""")
s=s.replace('out.append(page(4,',"""ref=next(x for x in tree['tree'] if '/maotai-valuation-long/steps/q1/instruction.md' in x['path'])
url='https://github.com/MiniMax-AI/Finance-Last-Exam/blob/'+pin+'/'+ref['path']+'?plain=1#L7-L9'
a+=f'<p><strong>复审</strong>　90 个值与 2026 年 4 月和 9 月两版同名科目均相符。<a href="{url}">原题第 7–9 行</a>要求自己辨别版本，出现差异以原件为准。仅限旧快照的标注问题。</p>'
out.append(page(4,""")
Path('render.py').write_text(s)
