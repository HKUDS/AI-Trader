# 基金赎回冲击 · 原始数据核对

[当前工作计划](FINLEAN_TODO_5.md) · [核对脚本](../artifacts/fle-data/data_audit.py)

只读取已登记的 [MiniMax 公开任务数据](https://github.com/MiniMax-AI/Finance-Last-Exam/tree/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-long/environment/workspace)，计算输入只来自题包的持仓、执行记录和日线。取两个同源工作区中的一份。共登记 35 份材料，重点核对 20 只股票的 2,300 个交易日记录、两期证券持仓和 7 项卖出记录，不把任务记录当作已获外部交易凭证的基金实绩。

## 1　股利金额可核对，到账状态未确定

[执行记录第 24 行](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-long/environment/workspace/05_第二轮补充材料/7月减仓方案与执行记录.md?plain=1#L24)写“收到”两只股票股利约 266 万元，[持仓表第 5 行](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/cn-redemption-shock-long/environment/workspace/05_第二轮补充材料/持仓表_20240816.csv#L5)却将应收股利包含在 1.85 亿元现金中。按相关日线的每股税前分红和持仓反推，合计约 265.69 万元，数量级相容。除息信息无法代替到账日和权益登记日持仓。若全部 266 万元仍未到账，账面现金与可用现金会相差约 266 万元。需以清算流水和应收股利明细判断。

## 2　舍入可以解释的差额

- 卖出明细相加 4.32 亿元，合计行 4.33 亿元。7 个明细都只到 0.01 亿元，合计仍在舍入可解释范围。用汇总数推算现金为 1.8531 亿元，显示至 0.01 亿元即 1.85 亿元。
- 按显示净值 12.96 亿元直接重算，中际旭创、中国电信、指南针的权重末位有差异。用持仓股数乘收盘价合计，加上现金桥推算的 1.8531 亿元，得到候选净值 1,296,496,252.59 元。该值同时与全部 15 项权重和净值显示精度相容。它是相容性见证，不能当作实际未舍入净值。
- 沃尔核材 3 月 22 日行情的成交额与均价乘成交量差 0.19 元，可由整元显示解释。其余 13 只未交易证券按期初金额除以期初收盘价反推的股数，与期末相比均不足半股。

## 核验范围

Claude Code 复算原始数据，Lean 核验 [17 条数据约束](../artifacts/fle-data/Reconcile.lean)，包括卖出合计的舍入区间、现金与净值的关系和 15 项持仓权重。见[核验摘要](../artifacts/fle-data/verified.json)。Python 将原始记录绑定到算式。核验通过说明这些算式有共同可行解，实际到账情况仍需清算凭证确认。
