# FLE 增量数据审计 · 专家复核单

## 01 由同一列反推的非经常性损益偏差 2,455.83 万元

确认 · 同列两行混用重述口径

原文　[财务导出](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_贵州茅台_财务数据_数据商导出_20260930.xlsx)，利润表 A1 写明“各年为次年年报中的上年同期数（可能经重述），请与原件核对”。2021 年在 D 列，D30 为归母净利润，D32 为扣非归母净利润。

定位　[2021 年报](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2021年年度报告_2022-03-31.pdf)、[2022 年报](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2022年年度报告_2023-03-31.pdf)、[2023 年报](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2023年年度报告_2024-04-03.pdf)，均对照第 5 页主要会计数据和第 6 页非经常性损益合计。2023 年报需看 2021 年的调整前、调整后两列。另见[茅台官网 2023 年报](https://www.moutaichina.com/mtgf/attachDir/2024/05/2024050717014512450.pdf#page=5)。

复算　单位为百万元。归母净利润减去扣非归母净利润，得到归属母公司股东的非经常性损益。

| 2021 年数据来源 | 归母 | 扣非归母 | 差额 |
| --- | --- | --- | --- |
| 2022 年报列示 | 52,460.14437816 | 52,581.10265624 | −120.95827808 |
| 2023 年报重述 | 52,435.50662216 | 52,556.46490024 | −120.95827808 |
| 题包导出 | 52,460.1 | 52,556.5 | −96.4 |

两项正式数据均调减 24,637,756 元，差额应保持不变。导出值只在 D30 取调整前、D32 取调整后时能同时复现。两格各允许 5 万元显示误差，合计 10 万元，无法解释 24,558,278.08 元差额。2019–2025 七期同项检查中，只有 2021 年超界。

修订建议　若保留 A1 声明，用 2022 年报同期数将 D32 列为 52,581.1。若改用 2023 年报重述值，D30 应为 52,435.5，并同步修订来源及相关各项。原文件未改写。

请复核　投资模型是否让 D30 和 D32 共同进入利润质量、经常性利润或历史增长分析？如只用一项，不能将两者之差直接当成目标价误差。

Lean　mixed_fit, no_single_version, change_both, consistent_difference, derived_gap

## 02 2021 年茅台酒基酒产量少列 4,472.25 吨

确认 · 原表转录偏差

定位　[行业汇编](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/_行业/白酒行业数据_汇编.xlsx)与[2024 版汇编](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/_行业/白酒行业数据_汇编_2024版.xlsx)的“茅台基酒产量”工作表，A1 提示未逐条核对，B3 单位为万吨，A9 标为 2021，B9 为 5.2。两个版本同一条记录只计一次。

原件　[财务导出](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_贵州茅台_财务数据_数据商导出_20260930.xlsx)的“产销量与基酒”B9 为 56,472.25 吨。[2021 年报](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2021年年度报告_2022-03-31.pdf)第 13 页区分设计与实际产能，第 14 页“产品情况”直接列出产量，另见[茅台官网 2021 年报](https://www.moutaichina.com/eportal/fileDir/maotaigf/resource/cms/article/408428/527022/2022033100591138385.pdf#page=14)。

| 口径 | 吨 |
| --- | --- |
| 汇编 5.2 万吨 | 52,000 |
| 按最接近 0.1 万吨舍入的上界 | 52,500 |
| 即使直接截去小数后续位也应低于 | 53,000 |
| 公司披露产量 | 56,472.25 |
| 设计产能 | 42,742.50 |

与正式披露相比低约 7.92%。按一位小数应列 5.6 万吨，按两位小数应列 5.65 万吨。2016–2025 其余九期在汇编的百分之一万吨精度下相容。

请复核　基酒历史序列是否用于计算五年后可售供给？误差为产量差，不能等量映射为销量、收入或库存差。

Lean　output_gap

## 03 Meta 收入 634 亿美元与同比 24.0% 的精度不一致

限定 · 外部转述的精度问题

原文　[Meta 信息快照第 101 行](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/us-megacap-earnings-long/environment/workspace/公开信息快照_截至2026-10-20收盘.md?plain=1#L101) P06 对第三季度的引用为“$63.4 billion (+24.0%)”。[InvestmentWiki 原帖](https://forum.investmentwiki.org/t/q3-2026-meta-platforms-earnings/593)使用相同数字。题包第 6–9 行已说明二手引文逐字保留，未注明一致预期数据商，故不判为出题者抄错。

基期　[Meta 2025Q3 业绩公告](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/us-megacap-earnings-long/environment/workspace/公开披露/META/2025-10-29_8-K_2025-10-29_meta-09302025xexhibit991.htm)合并利润表 Revenue 为 51,242 百万美元。另见[Meta 投资者关系页](https://investor.atmeta.com/investor-news/press-release-details/2025/Meta-Reports-Third-Quarter-2025-Results/default.aspx)。下表统一为百万美元。

| 项目 | 数值或区间 |
| --- | --- |
| 上年同期报告值并放宽舍入 | 51,241.5 至 51,242.5 |
| 63.4 十亿美元按原精度放宽 | 63,350 至 63,450 |
| 同比 24.0% 的最小隐含收入 | 51,241.5 × 1.2395 = 63,513.83925 |
| 两个区间最小间隔 | 63.83925 |

同口径、按末位四舍五入时不相容。直接算同比约 23.7266%，保留一位小数为 23.7%。如先按整数百分点舍入再显示一位小数，24.0% 可以解释。不同样本、基数或调整项目也需查原表。

对照　7 组收入金额与同比中只有该组不满足以上精度检验。另核对 2024Q1–2026Q2 十季实际收入相对上一季指引中点，均为正，平均约 3.7028%，与 P06 的 3.7% 相容。P01 净利润预计下降约 17% 可由剔除去年一次性税费后的基数解释。

请复核　24.0% 是精确到 0.1 个百分点的估算，还是将整数百分比格式化为一位小数？未获得原始计算表前不计入确定错误。

Lean　growth_101, whole_pct_compatible, above_midpoints, mean_premium, income_basis

## 核验边界

新秀丽　[新秀丽公开业绩摘要](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/samsonite-china-survey-long/environment/workspace/01_FY2024_Public_Filing_and_Brand_Register.docx)第一节的三大品牌销售占比和合计约 93% 与[港交所公告第 87 页](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0313/2025031300065.pdf#page=87)相容。没有据此确认供应商报价或调查参数的真实性。

其他筛查　四家同业的旧版、新版与合并表做了 520 处逐格比较。106 项毛利率、66 个月末价格、11 项分红索引另行核查。山西汾酒原股本单位为万股，转换后市值差异不超过显示精度。预测市盈率按可见末位处理。

911 个金额做过原件数值检索。近似数字命中不等于科目核实。31 项首次未命中中，18 项茅台记录需区分年度重述、单项与合计，13 项同业金额与年报最接近数相差 5 万到 5.5 万元，尚不能排除中间精度、二次舍入或科目口径，不计作错误。

只使用真实公开任务及原始披露。排除加拿大车险题明确标为合成的交易和其他任务的合成预测。无评分表、参考答案、反事实造数。当前结果不代表全部题目错误率，也未证明最终决策发生变化。

Claude Code 主持程序复算与 Lean 核验。Lean 只验证绑定后的命题。OCR、表格定位、会计定义和题意需要人工复核。固定提交 d00e01870df20522841be5210b47d502f4e9642c。
