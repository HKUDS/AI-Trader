# FinLean v1 · 语言、证明与独立功能评测

> 2026-12-18 更新　本文的旧评测与运行命令仅为归档。当前禁止合成题，R1 停用，评分只读 H1/published。使用 [真实研报核验](../corpus/nvidia/finlean.html)，不执行旧批次。

[工作台](../corpus/nvidia/finlean.html) · [任务清单](FINLEAN_TODO.md) · [中间表示](../corpus/nvidia/finlean_ir.json) · [公理与执行证书](../corpus/nvidia/verification/dsl_result.json)

## 一　如何阅读 DSL

输入是已审计的来源记录和 [JSON 计算配方](finlean_recipes.json)。同一版语法覆盖六份主报告。程序显式记录 source、observations、evidence、program、axes、conditions、comparisonOnly 和 obligations。每个数值保留单位、口径、适用期、来源版本、语义角色、可用日期与原始锚点。原文中的目标价、旧目标价与评级不得流入正向计算。

操作数只能是已有字段名、参数名、有理数字面量或受限函数调用。计算配方包含以下块。

| 块 | 含义 |
|---|---|
| bindings | 无环的局部变量。delta 显式计算跨期差额，forecast 使用百分数而非倍数，fraction 把百分数转为比例，spotShares 用十亿美元市值与每股价构造百万股代理。 |
| ops | 按 sales0、net0、demand、capacity、funding、deployment、price、unitCost、ramp、saving、charge、tax 顺序建立经营模型。 |
| cash | 营运资金调整与资本支出，非现金减记加回一次。 |
| route | PE 用跨期权重和股数，PB 用期初账面值、分配与其他权益，DCF 用一个显式现金期和永续终值。各项的顺序见配方 fields。 |
| comparison | 模型情景比较线。禁止把原文已发布目标价用作正向输入。 |
| policy | 指定同源报价、股息、严格门槛或 null。四份 Phillip 均为 null。 |
| evidence | 以嵌套合取与析取描述证据路径。引文的存在、补充条件的成立与结论的可证性分开处理。 |

示例见 [NovemberPE 与五份其他报告的生成代码](../ReportModels/FinPrograms.lean)。参数化 make 仍支持历史压力网格，包括变化的估值倍数。NovemberPE_locked 与 MayBook_locked 固定原文倍数。所有六份现有实现均属于情景或比较，不能自动获得券商原文评级认证。界面显示的默认值取各报告旧情景网格第一点，不能当成独立分析师目标价。11 月的 206.70 和后续全球模型的 209.78 使用不同股数假设。

[检查单个程序](../research_pipeline/program_check.py)可将 finlean_ir.json 的 reports 数组中一个对象另存为文件后，在工程目录执行 `python -m research_pipeline.program_check 文件名.json`。入口逐项比对冻结登记，拒绝修改来源、期间、版本、口径、证据图和变量声明。修改计算配方必须同时更新条件说明，得到未证明的新情景。添加报告需要显式登记来源、期间和估值策略，未实现任意 PDF 自动进入该语言。不要直接运行用户提供的 Lean 字符串。

## 二　证明覆盖与可信边界

- [语言内核](../ResearchCore/FinDSL.lean)包含可运行的三态规则、数值评级与报告结果。类型和口径检查由注册表、Python 前端及 Lean 类型配合完成。前端本身未被 Lean 全面验证。
- [数学规格](../ResearchCore/FinRefinement.lean)分别用正负证据谓词刻画三态语义。证明覆盖任意有限规则树、未知状态、重复分支吸收、严格下界和含等号上界、利润贡献式、现金流恒等式及三种估值表达式。数值比较必须满足规定的有效域。
- 六份模型各有输入绑定与任意参数下的实现相等证明。编译产物与旧模型相等不能证明旧模型忠实解释原文。
- [证据与政策衔接](../ReportModels/FinChecks.lean)把 11 月旧的正向凭据接口投影到新的三态逻辑。原先无正向凭据的 False 不会被解释成经济反证。pricing_roundtrip 证明对定价依据的三个输入状态都能保持。原有已签名模型作为相容参考保留。
- [核验器](../research_pipeline/verify_fin_dsl.py)审计 40 条新增定理，只接受 propext、Classical.choice、Quot.sound。运行六份报告全部 6,075 个点，每点核对 8 个字段，另对 31 个证据问题检查 1,299 组状态输出。Python 差分对照是有限输入检查，数学上的全称等价只适用于对应的 Lean 命题。
- 自动验收只覆盖编码的命题。报告原始业务因果、未来收益与整篇语义准确率均未通过此步骤证明。

## 三　隐藏功能测试

[预注册规则](hidden_protocol.json) · [H1 冻结](../corpus/nvidia/verification/hidden_H1_freeze.json) · [只读提交摘要](../corpus/nvidia/verification/hidden_H1_commit.json) · [分组结果](../corpus/nvidia/verification/hidden_H1_result.json) · [R1 保留集承诺](../corpus/nvidia/verification/hidden_R1_freeze.json)

**H1 已退役。** 在本机单独的用户私有目录保存原件、题目、参考答案、随机密钥和独立的十进制参考实现。NAS 的提交端只取得匿名数值与规则树，没有得到评分代码、答案、真实来源标识或逐题反馈。开发时检查了 PDF 格式、列日期和字段名，并未取得隐藏答案。提交前冻结模型、规则、输入和加密摘要，评分器只读已经提交的 JSON，不执行提交程序。两端位于不同主机，共同项目所有者拥有管理权限。这里的独立性限于评测执行、外部原表和不同计算实现，仍由同一开发者设计，未取得独立双人语义标注。

真实功能题来自此前未登记的一个英文 NVDA 卖方研究报告族，四份 PDF。两种提取引擎独立定位正文表格并对齐日期、销售额及另列的增长率。只取前六个历史列，20 个相邻候选排除 13 个有期间重叠的候选和 1 个重复项。按六个唯一期间对计分，不按四份独立全文计分。保留的题目只提供两个销售额，官方研报中的显示增长率不送入执行端。允许误差为 0.005 个百分点。该流程不测从 PDF 自动提取字段或完整语义。

合成题由独立的精确十进制算法、离散状态规则和随机输入生成。数值容差为 10 的负 18 次方，状态精确匹配，复合输出必须全部正确。H1 共 270 项。首次批处理遇到 P/E 输入的数值长度限制，中途停止且未交卷。评分前新增 [批次隔离器](../research_pipeline/blind/submit.py)，未修改冻结候选或输入，隔离 11 个不可编码项后才提交。该运行流程变化由提交摘要记录。11 项缺答均计为失败。只评分一次，259 项正确。合成题 253/264，真实题 6/6。不同任务的合并分数没有全文准确率含义。

[v2 公开开发版](../research_pipeline/blind/candidate_v2.py)在首轮评分后单独修复有理数输入限制和单项隔离，保留资源上限。14 项公开控制中包含一个应拒绝的超长值。v2 未接触 H1 内容或重新评分，不能据此改写历史结果。R1 是同期预先冻结的另 264 项合成保留题，未执行且与 H1 的输入去掉 ID 后无重复。原承诺对应冻结的 v1，若评测其他候选，应重新登记版本和全新的盲测批次。后续最终整篇语义评测仍需新报告族和独立读者。历史 split_registry.json 是早期开发基线，不覆盖新增功能测试。

## 四　安全复现

在服务器已安装的工程环境中执行以下命令。先前各层证书须完整。不要把评分私钥、答案或未发放输入置于工程目录或开放的网页目录。

```sh
cd ${FINLEAN_PROJECT}
source ${FINLEAN_ENV}/env.sh
source ${FINLEAN_ENV}/pipeline-venv/bin/activate
python -m research_pipeline.fin_dsl
python -m research_pipeline.verify_fin_dsl
python -m research_pipeline.blind.public_checks
python -m research_pipeline.dsl_view
python -m unittest discover -s research_pipeline -t .
```

原证书副本保存在 verification/hidden_H1_dsl_anchor.json。页面会核对该副本与当前证书的模型、证明和计数。历史 H1 与 R1 承诺绑定当时的证书和实现。重跑原版证明会更新时间戳，应保留原版证书副本，避免用新快照冒充旧提交。仅复核现有材料时执行 `python -m research_pipeline.test_fin_dsl`。本机页面检查使用 `node research_pipeline/check_dsl.cjs`（路径为 research_pipeline/check_dsl.cjs）。
