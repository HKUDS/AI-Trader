# 加入 Lean，多验证了什么？

[打开项目介绍与逐份结果](../docs/index.html#comparison)　·　[匿名评审标签](../experiments/nvda20/labels.csv)　·　[样本来源与版本](../experiments/nvda20/manifest.csv)

20 份新研报的独立对照没有显示加入 Lean 能找到更多实质问题。它留下的独特证据是可重放的证明，也会拒绝 AI 写错的数学命题。最值得保留的用法，是复查关键推导，明确结论究竟能说到哪一步。

| 20 份英文英伟达研报 | A 直接检查 | B 数学建模 | C 建模与 Lean |
|---|---:|---:|---:|
| 实质发现（项） | 76 | 73 | 66 |
| 触及独立重点（份） | 18 | 20 | 20 |
| 最终程序通过（份） | 20 | 20 | 18 |
| 中位有效耗时（秒） | 166.8 | 225.1 | 268.4 |

**比较单位是报告。** 在同一份报告上，C 比 B 找出更多实质问题的有 3 份，持平 7 份，更少 10 份。A、B、C 分别提交 184、171、141 条候选，写出的条数差别也会影响命中。把每组都截到本报告三组中最短清单的长度再比较，分别为 69、66、66 项。这是事后检查，不能取代主结果。

**独有不等于只能由这个工具发现。** C 有 10 项在匿名分组中未见其他组给出同类可信判断。再核查命题、源码和两个对照的实际计算后，达到严格新增标准的有 0 项。原件能否支持命题，比证明的数量更重要。

**最明确的额外价值是检查分析程序自身。** 首轮有 5 份报告的 Lean 诊断明确否定了模型提交的至少一条数学命题。不能把它们算成发行方错误。修复窗口结束后仍有 M5、Z5 未通过，其中 M5 没有提交第二版代码，Z5 修订后仍有两个命题被否定。即便文件通过，也要核对最初的问题是否仍然被证明。

**后续建议。** 先让 Claude Code 自由阅读，必要时写出数学模型和 Python 计算。只在问题影响判断、结论需要覆盖一整段取值或值得长期复核时，固定原命题交给 Lean。若它拒绝，保留原目标和诊断，分别处理计算错误、形式化误读和证据缺口。这个建议来自本轮观察，尚未对这种两阶段策略做过直接配对实验。


## 一项直接影响估值的条件核验

[Henry Fund 2024 年 4 月 15 日英伟达报告，第 23–25 页](https://henryfund.tippie.uiowa.edu/sites/henryfund.tippie.uiowa.edu/files/2025-09/s24_NVDA.pdf#page=25)给出终值 4,095,366、折现率 13.88%、长期增速 5%，且表列 FY2033 自由现金流 355,389，金额单位均为百万美元。

若终值位于 FY2032 末，以稳态永续增长公式反推，首期现金流约为 363,668.5。B 已注意到它与表列值不相等。C 进一步量化了两种口径的差异。若将表列 FY2033 现金流作为永续期第一笔，保持折现率、增长率和八期折现不变，现值差额超过 320 亿美元。按报告的 24.69 亿股折算，**每股差额超过 12.90 美元**，以当时报告股数为准。

[三条已检查的不等式](../experiments/nvda20/proofs/hf-c2.lean#L52-L57)分别约束隐含首期现金流、折现后的差额及股数换算。它们只覆盖给定数字和解释。作者可能用稳态再投资率计算终值，首期现金流本就可以不同。不能据此宣布估值错了 12.90 美元。最值得问作者的是，从显性预测过渡到稳态时，再投资率为什么改变？

这是一个有用的额外量化结果。B 已识别同一口径问题，C 的证明针对给定参数，故未计入“全新且覆盖更广”的发现。Python 也能计算这个差额。

## 四个可以回到原文的问题

### 一、Zacks 的费用数字，三组都发现了差异

[2024 年 8 月 30 日原件，第 5 页](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20240830&feedID=7127&versionTag=1#page=5)在同一季度给出收入 300.4 亿美元、非 GAAP 营业费用 22.1 亿美元、费用率 9.3%。22.1 除以 300.4 约为 7.36%。只按 9.3% 与收入复算，费用应约为 27.94 亿美元。三组都发现了这处差异。主实验 C 的定理主要核对具体数字，不能据此声称自动排除了所有舍入解释。

**这份报告三组交卷后，单独追查这一题。** [英伟达 FY2025 第二季度公告](https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-second-quarter-fiscal-2025/)的非 GAAP 表列示营业费用 27.92 亿美元，约占收入的 9.2943%，与报告的费用率相符，和正文金额相差 5.82 亿美元。这里以公告确认同一季度和口径，外部数据未进入三组原始输入。这项局部差异不能直接推出目标价或评级错误。

**定向复查，单独计账。** 这个问题是看到三组结果之后选的。给同一问题补充明确的显示精度假设，再用两个独立 Claude Code 会话分别写 Python 和 Lean。把费用、收入的最后一位各放宽半个单位，得到费用 22.05–22.15 亿美元、收入 300.35–300.45 亿美元。即使按最大费用和最小收入，费用率也只到约 7.375%。要显示为 9.3%，至少需要 9.25%，相应费用下界为 27.782375 亿美元。两边至少差 5.632375 亿美元，这是允许舍入后仍无法跨越的差距，与公告中心值差额 5.82 亿不同。

Python 首次试算判断区间不相交是对的，但算最低费用时把百分数 9.25 直接当成比率，漏除了 100。独立复核修订给出了正确的界限。修订稿将上界按半开处理，对本例结论无影响。[Lean 证明](../experiments/nvda20/supplement/Zacks.lean)中的 univ_no_reconcile 覆盖闭区间中的所有有理数金额，official_point_consistent 则核对官方点值。官方差额与金额下界的十进制展示属于复算，不把整段文字都称为机器证明。

两条路径得到同一个判断。区别在于，读者可以把形式命题连同假设交给内核重新检查，不依赖程序是否记得验证自己的中间量。Lean 首次代码也有策略和类型错误，另有空回复、缺少可提取代码和汇总脚本未找到执行记录的情况。保留原尝试，单独恢复首个 Python 程序并由默认模型修正，Lean 按初始命题重试至[六条定理通过](../experiments/nvda20/supplement/Zacks.lean)。额外修复不占主实验名额，也不能与两轮预算的主结果混算。


### 二、Wisman Fund 写出两种净利润增速

[2024 年 4 月 26 日研究报告，第 9 页](https://www.ship.edu/globalassets/business/imp/student_reports/nividia.pdf#page=9)写净利润增长 681%，[第 13 页](https://www.ship.edu/globalassets/business/imp/student_reports/nividia.pdf#page=13)为 581.32%。43.68 亿美元升至 297.60 亿美元，期末约为期初的 681.32%，增幅约为 581.32%。三组均指出该差异。C 的 [net_income_growth_in_500_600](../experiments/nvda20/proofs/wf-c1.lean) 证明给定金额的增幅在 500% 至 600% 之间，足以排除 681%，没有比两组复算覆盖更大的输入范围。盲审没有将它判为足以改变投资论证的实质发现。

### 三、Krause Fund 案例中，Lean 否定了 AI 的一条计算

[Krause Fund，第 3 页](https://students.tippie.uiowa.edu/sites/students.tippie.uiowa.edu/files/2026-04/s26-NVIDIA-Corp.pdf#page=3)提供了业务分部的增速路径。C 组在[首版](../experiments/nvda20/diagnostics/kf-c1.lean.txt)中尝试推出远期图形业务收入和利润率。[首轮诊断](../experiments/nvda20/runs.json)明确判定 gr32_path 等式和 margin28_31 不等式为假，另有证明工具名称错误。内核能阻止把这些命题当成已证结论，但不会替研究员决定收入增速该从哪一年切换。

[修订版](../experiments/nvda20/proofs/kf-c2.lean)通过了编译，却没有保留原来的完整多年路径。后续把部分推算值直接作为条件输入，技术复核认为不能把对这些输入的证明当成对原推导的验证。原始目标与最终证明的逐项对应是本轮最值得改进的环节之一。

### 四、Zacks 的第二份案例里，被拒绝的是 AI 的算式

[2026 年 2 月 27 日报告第 1、5 页](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20260227&feedID=7127&versionTag=1#page=1)列出不同精度的分部销售额和合计。AI 把两个分部的展示值换成百万美元，要求 6,480 + 61,650 精确等于 68,127。实际是 68,130，相差 3 百万美元。分部原本只保留到千万美元，这个差异可由舍入解释。

同一[修订程序第 28 行](../experiments/nvda20/diagnostics/z5-c2.lean.txt)还把全年 EPS 放大 1,000 倍、另一个跨年窗口的季度 EPS 只放大 100 倍，试图证明 7,390 < 792。统一单位后才应比较 7,390 与 7,920，两个窗口的用途仍要另外解释。Lean [直接拒绝这两条命题](../experiments/nvda20/runs.json)，单位错配由后续阅读定位。Python 也能用断言发现这两处算术错误。这里最具体的价值是错误命题无法获得通过记录。原报告第 1 页还提醒季度数未必加总为年度数，不能仅据季度差异指认作者算错。

## P0-11　独立对照

三组使用同一份逐页文本、相同的审计问题、同一 Claude Code 默认模型和两轮调用上限。A 为自由阅读与 Python，B 显式建立数学关系后使用 Python，C 独立建模并调用 FinLean 原生 Lean 4.36 标准库环境。不同组不共用模型设计和代码。比较衡量整套方法的结果，不能把差异全部归因于定理证明器。

| 指标 | A 直接检查 | B 数学建模 | C 建模与 Lean |
|---|---:|---:|---:|
| 首轮程序通过（份） | 18 | 18 | 12 |
| 最终程序通过（份） | 20 | 20 | 18 |
| 有程序修复（份） | 2 | 2 | 7 |
| 提交候选（条） | 184 | 171 | 141 |
| 盲评接受，含普通核对（条） | 157 | 155 | 124 |
| 实质发现（同报内去重） | 76 | 73 | 66 |
| 至少有一项实质发现（份） | 20 | 20 | 20 |
| 本组独有的实质发现（项） | 23 | 17 | 10 |
| 命中独立重点（份） | 18 | 20 | 20 |
| 单份有效调用与工具中位时间（秒） | 166.8 | 225.1 | 268.4 |
| 单份主实验中位输出 tokens | 21560 | 27042 | 31812 |

**计数方法**　匿名会话把同一报告里的同一经济问题合并，逐条评审每组选出的不同陈述。主指标只计有证据、推理可信、有实质投资含义的错误候选、条件冲突、论证缺口、关键假设和口径歧义。普通核对和证据不足不计。独有要求其余组连同一问题的可信普通核对都没有，技术复核还会查找盲审未合并的同题计算。各组数量不宜直接相加。未完成执行的报告仍保留在 20 份分母中，文字判断可单独审阅，绝不计作核验证明。

| 逐份比较实质发现数 | 前组更多 | 持平 | 前组更少 |
|---|---:|---:|---:|
| B 相比 A | 8 | 5 | 7 |
| C 相比 B | 3 | 7 | 10 |
| C 相比 A | 4 | 8 | 8 |

### 样本与敏感性

| 选取范围 | 报告 | A | B | C | C 有更宽证明范围 |
|---|---:|---:|---:|---:|---:|
| 全部 | 20 | 76 | 73 | 66 | 0 |
| 仅晨星 | 9 | 33 | 27 | 28 | 0 |
| 仅 Zacks | 6 | 24 | 25 | 21 | 0 |
| 去晨星 | 11 | 43 | 46 | 38 | 0 |
| 其余来源 | 5 | 19 | 21 | 17 | 0 |
| 去高校基金 | 17 | 62 | 60 | 55 | 0 |
| 全部执行成功 | 18 | 69 | 67 | 60 | 0 |

把每个来源的单份平均实质发现数等权平均，A、B、C 分别为 3.81、4.024、3.373。先在每份报告内把三组候选裁到相同数量再去重，分别为 69、66、66 项。后者按输出顺序保留，不是按质量重新筛选。这两项为事后敏感性检查。

## P0-12　从业务假设到估值

每份原件先由独立会话只看全文选定一项最值得检验的关系。实验会话看不到这个问题。盲审另判是否真正触及它。重点问题只是相关性参照，既非完整答案也不代表研究员共识。

| 编号 | 发行来源与原文 | 页数 | 实质 A / B / C | 重点命中 | 已核验公开定理 | C 的证明范围增量 |
|---|---|---:|---:|---|---:|---:|
| [AG](../docs/index.html#comparison/ag) | [Argus 2017-05-10](https://www.argusresearch.com/assets/doc/QN_NVDA_100_20170510.pdf) | 3 | 3 / 4 / 3 | ABC | 13 | 0 |
| [BR](../docs/index.html#comparison/br) | [Birling Capital 2023-11-17](https://www.birlingcapital.com/publications/GMS.ShapShot.Nvidia.Report11.17.2023.pdf) | 1 | 2 / 4 / 3 | ABC | 14 | 0 |
| [HF](../docs/index.html#comparison/hf) | [Henry Fund 2024-04-15](https://henryfund.tippie.uiowa.edu/sites/henryfund.tippie.uiowa.edu/files/2025-09/s24_NVDA.pdf) | 30 | 5 / 3 / 2 | ABC | 24 | 0 |
| [WF](../docs/index.html#comparison/wf) | [Wisman Fund 2024-04-26](https://www.ship.edu/globalassets/business/imp/student_reports/nividia.pdf) | 16 | 5 / 6 / 5 | ABC | 13 | 0 |
| [KF](../docs/index.html#comparison/kf) | [Krause Fund 2026-04-22](https://students.tippie.uiowa.edu/sites/students.tippie.uiowa.edu/files/2026-04/s26-NVIDIA-Corp.pdf) | 9 | 4 / 4 / 4 | ABC | 23 | 0 |
| [M1](../docs/index.html#comparison/m1) | [Morningstar 2023-05-24](https://invest.firstrade.com/ms/equity_reports/sr/2023/0P000003RE_20230524_RT.pdf) | 22 | 5 / 2 / 2 | ABC | 12 | 0 |
| [M2](../docs/index.html#comparison/m2) | [Morningstar 2023-11-22](https://invest.firstrade.com/ms/equity_reports/sr/2023/0P000003RE_20231121_RT.pdf) | 25 | 7 / 5 / 4 | BC | 3 | 0 |
| [M3](../docs/index.html#comparison/m3) | [Morningstar 2024-05-23](https://invest.firstrade.com/ms/equity_reports/sr/2024/0P000003RE_20240522_RT.pdf) | 24 | 1 / 1 / 1 | ABC | 22 | 0 |
| [M4](../docs/index.html#comparison/m4) | [Morningstar 2024-11-21](https://invest.firstrade.com/ms/equity_reports/sr/2024/0P000003RE_20241120_RT.pdf) | 24 | 3 / 4 / 6 | ABC | 15 | 0 |
| [M5](../docs/index.html#comparison/m5) | [Morningstar 2025-05-29](https://invest.firstrade.com/ms/equity_reports/sr/2025/0P000003RE_20250528_RT.pdf) | 24 | 1 / 2 / 1 | ABC | 未通过 | 0 |
| [M6](../docs/index.html#comparison/m6) | [Morningstar 2025-11-20](https://invest.firstrade.com/ms/equity_reports/sr/2025/0P000003RE_20251119_RT.pdf) | 24 | 3 / 3 / 3 | ABC | 13 | 0 |
| [M7](../docs/index.html#comparison/m7) | [Morningstar 2026-02-26](https://invest.firstrade.com/ms/equity_reports/sr/2026/0P000003RE_20260225_RT.pdf) | 24 | 3 / 3 / 2 | ABC | 19 | 0 |
| [M8](../docs/index.html#comparison/m8) | [Morningstar 2026-05-21](https://invest.firstrade.com/ms/equity_reports/sr/2026/0P000003RE_20260520_RT.pdf) | 21 | 7 / 5 / 5 | ABC | 19 | 0 |
| [M9](../docs/index.html#comparison/m9) | [Morningstar 2026-08-27](https://invest.firstrade.com/ms/equity_reports/sr/2026/0P000003RE_20260826_RT.pdf) | 23 | 3 / 2 / 4 | BC | 27 | 0 |
| [Z1](../docs/index.html#comparison/z1) | [Zacks 2024-04-01](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20240401&feedID=7127&versionTag=1) | 10 | 4 / 5 / 4 | ABC | 38 | 0 |
| [Z2](../docs/index.html#comparison/z2) | [Zacks 2024-05-24](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20240524&feedID=7127&versionTag=1) | 9 | 3 / 5 / 5 | ABC | 17 | 0 |
| [Z3](../docs/index.html#comparison/z3) | [Zacks 2024-08-30](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20240830&feedID=7127&versionTag=1) | 9 | 5 / 5 / 3 | ABC | 26 | 0 |
| [Z4](../docs/index.html#comparison/z4) | [Zacks 2025-05-30](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20250530&feedID=7127&versionTag=1) | 10 | 2 / 4 / 2 | ABC | 25 | 0 |
| [Z5](../docs/index.html#comparison/z5) | [Zacks 2026-02-27](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20260227&feedID=7127&versionTag=1) | 9 | 6 / 4 / 5 | ABC | 未通过 | 0 |
| [Z6](../docs/index.html#comparison/z6) | [Zacks 2026-05-22](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20260522&feedID=7127&versionTag=1) | 10 | 4 / 2 / 2 | ABC | 18 | 0 |

## P0-13　盲评、技术复核与增量追溯

以下为原始候选条数，尚未按经济问题去重。E 类仍为模型评审意见，不能直接称为发行方确认的错误。

| 盲评分类 | A | B | C |
|---|---:|---:|---:|
| 错误候选 | 19 | 17 | 16 |
| 条件冲突 | 27 | 33 | 27 |
| 具体推导缺口 | 35 | 21 | 21 |
| 关键假设 | 17 | 19 | 9 |
| 口径歧义 | 17 | 19 | 14 |
| 普通核对 | 42 | 46 | 37 |
| 误读或误报 | 17 | 4 | 9 |
| 证据不足 | 10 | 12 | 8 |

C 在 18 份通过编译的文件中共生成 341 条通过检查的公开定理，含局部算术和辅助引理。按 C 的 141 条文字候选计，第一轮技术审查判为条件或范围支持 18 条、点值支持 32 条、部分支持 51 条、无对应支持 27 条、文件未通过 13 条。点值支持仅指相关的数值部分，不能覆盖文字归因。

以实质发现去重计，C 中 13 项同时有可定位的定理和第一轮技术审查认可的范围证据。交叉审查实际 A、B 计算及 C 源码后，有 0 项仍被判断提供了比两个对照更广的有效范围。其中 0 项还同时满足主题独有与未发现 A、B 已有同样结果。后两项属于审阅首份样本后补充的非盲探索性分析，不能用于声称只有 Lean 能发现某类问题。

### 代码修复和命题变化

| C 首轮失败 | 首轮定理头 | 修复后定理头 | 同名同文本 | 同名异文本 | 未见原名 | 明确判假诊断 | 最终编译 |
|---|---:|---:|---:|---:|---:|---:|---|
| [HF](../docs/index.html#comparison/hf) | 14 | 24 | 13 | 1 | 0 | 0 | 通过 |
| [KF](../docs/index.html#comparison/kf) | 26 | 23 | 1 | 2 | 23 | 2 | 通过 |
| [M3](../docs/index.html#comparison/m3) | 13 | 22 | 11 | 2 | 0 | 3 | 通过 |
| [M4](../docs/index.html#comparison/m4) | 8 | 15 | 0 | 0 | 8 | 7 | 通过 |
| [M5](../docs/index.html#comparison/m5) | 18 | 0 | 0 | 0 | 18 | 2 | 未通过 |
| [M8](../docs/index.html#comparison/m8) | 13 | 19 | 4 | 2 | 7 | 0 | 通过 |
| [Z1](../docs/index.html#comparison/z1) | 29 | 38 | 18 | 7 | 4 | 2 | 通过 |
| [Z5](../docs/index.html#comparison/z5) | 17 | 27 | 9 | 4 | 4 | 0 | 未通过 |

定理头比较删除空白和注释，按文本名称及陈述做粗筛。改名不等于删除，改写不等于削弱，同名同文本也不能保证依赖定义没有变化。由 Lean 的 decide 直接报告命题为假的记录涉及 5 份，分别为 KF, M3, M4, M5, Z1。这一列只计首轮。Z5 第二轮新增两条判假诊断。这是对模型所写命题的否定，不能当成报告错误。超时、语法、证明策略失败和普通编译错误不在此列。

### 实验边界与材料

- 使用三组共 60 个任务。实际运行以 [汇总与完整性记录](../experiments/nvda20/summary.json) 为准，含独立会话计数、用量和工具调用。主实验与各层复核共 199 个有效模型会话，不含仅用于执行程序的宿主会话与定向补查。设备休眠中断了 10 次主实验或评审请求，原输入重试后才计入结果。机器休眠造成的等待不计入有效推理时间。主实验无成绩驱动重跑。
- 用于已处理材料查重的 103 个不同 PDF 文件指纹来自项目存量。文本相似度仅对第 1 页能识别英伟达的存量文件额外计算。20 份新文件中同批最高连续八词 Jaccard 为 0.6711，既有材料最高为 0.6359。每份都是未处理版本，发行机构与模型预训练语料未做隔离。只读取 PDF 文本层，表格列或图表可能缺失。
- 每份每法只运行一次。独立选题、实现语言、输出长度和模型波动都可能影响差异。同模型的盲审非人类专家，隐藏臂名无法彻底排除文风泄漏。单一重点问题不能估算全面召回率。Z1 的技术审阅最初漏掉一个编号，补齐后已有评级未变。M8 的增量审阅有未转义的引号，汇总时仅修正 JSON 转义。外部公司公告只用于事后复核，不进入三组输入。
- [实验计划与预算](P0_11_13.md) · [文件清单](../experiments/nvda20/manifest.csv) · [评审标签](../experiments/nvda20/labels.csv) · [实验索引与归因规则](../experiments/nvda20/README.md) · [匿名复核方法](../experiments/nvda20/scoring.md) · [增量审查方法](../experiments/nvda20/followup.md)
