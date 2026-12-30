# Lean4Finance

[返回项目总览](../README_ZH.md) · [上游版本 5b727c7](https://github.com/TianyuFan0504/Lean4Finance/tree/5b727c701673f18a6b715abb6e9f6a36537eff30)

请在仓库根目录运行 `cd Lean4Finance`，再执行下文命令。

[English](README.md) · **简体中文**

**让 AI 拆解研报，让 Lean 检查推导。**

Lean4Finance 是一个用 Lean 4 核验金融研报和财务模型的开源项目。给出一条投资判断，你可以沿着它回到原文、检查计算，并区分哪些结论从前提必然成立，哪些还需要分析师提供证据。研报案例聚焦英伟达，另有中英文上市公司财报的核验示例。

[**项目主页**](https://tianyufan0504.github.io/Lean4Finance/?lang=zh) · [**使用指南**](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#review) · [**核验实例**](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#comparison) · [**实验报告**](research_v2/P0_11_13_RESULTS.md) · [**FinLean 1.6**](finlean-plugin-1.6/README.md) · [MIT](LICENSE)

[![Lean4Finance · 从研报原文到数学证明](docs/cover.zh-CN.svg)](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#comparison)

[案例分析](#案例分析) · [基准审计](#金融基准审计) · [快速开始](#快速开始) · [工作原理](#工作原理) · [安装插件](#安装插件) · [参与复核](#参与复核)

## 案例分析

### 1. 英伟达（NVDA）｜四舍五入能解释 9.3% 的费用率吗？

[Zacks 2024 年 8 月 30 日研报第 5 页](https://public.fidelityresearch.com/NationalFinancialNet/Api/PDF?doctag=NVDA_20240830&feedID=7127&versionTag=1#page=5)写道，非 GAAP 营业费用占收入的 **9.3%**。用同一页的金额相除，却只得到 **7.36%**。再查[英伟达季度公告](https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-second-quarter-fiscal-2025/)，两份材料的收入一致，营业费用却不同。

| FY2025 第二季度 | Zacks 研报 | 英伟达公告 |
|---|---:|---:|
| 收入 | 300.4 亿美元 | 300.4 亿美元 |
| 非 GAAP 营业费用 | 22.1 亿美元 | 27.92 亿美元 |
| 用金额复算的费用率 | 7.36% | 9.29% |

**把舍入误差放到最有利于 9.3% 的位置。** 允许每个数上下浮动半个显示单位，包含两个端点。即使费用取最高值、收入取最低值，也只有 `22.15 ÷ 300.35 < 7.375%`。要显示为 9.3%，实际费用率至少得达到 9.25%。

[Lean 证明了允许范围内的每一组金额都达不到这个门槛](experiments/nvda20/supplement/Zacks.lean)。换用英伟达公告中的费用，保留一位小数恰好得到 9.3%。这说明应当回查研报中的费用金额。至于 Zacks 为什么使用这个数字、是否影响目标价，还需要更多证据。

[切换计算口径，查看 Lean 证明 →](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#comparison/case)

### 2. 山西汾酒｜归母净资产为什么比总资产还高？

[2024 年年报第 5 页](https://static.cninfo.com.cn/finalpage/2025-04-30/1223414537.PDF#page=5)和[年报摘要第 3 页](https://static.cninfo.com.cn/finalpage/2025-04-30/1223414564.PDF#page=3)的 2022 年调整后数据里，归母净资产与营业收入完全相同，总资产与归母净利润完全相同。两组数字都精确到分。

| 2022 年末调整后余额（元） | 2024 年报汇总表 | [2023 年报第 5 页](https://static.cninfo.com.cn/finalpage/2024-04-26/1219833278.PDF#page=5) |
|---|---:|---:|
| 归母净资产 | 26,213,860,718.30 | 21,320,973,534.22 |
| 总资产 | 8,095,872,133.44 | 36,690,582,226.65 |

**从两张报表分别复算。** [同一份 2024 年报第 62 页](https://static.cninfo.com.cn/finalpage/2025-04-30/1223414537.PDF#page=62)列出了调整前归母权益和会计政策变更额。[上年合并资产负债表第 55–56 页](https://static.cninfo.com.cn/finalpage/2024-04-26/1219833278.PDF#page=55)则提供了负债和少数股东权益。

- 调整后归母净资产 = `21,320,842,517.33 + 131,016.89 = 21,320,973,534.22` 元。
- 总资产 = 负债 + 归母净资产 + 少数股东权益 = `14,944,976,111.70 + 21,320,973,534.22 + 424,632,580.73 = 36,690,582,226.65` 元。

Lean 以人民币分为单位核验了两条等式。**仅凭 2024 年报自身，就能确认归母净资产前后矛盾。** 复算总资产还用到了上一年年报。这里给出的是公开报表的交叉核对结果，未引用发行人更正公告，也无法据此认定填表原因。

[对照两年年报，下载 Lean 证明 →](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#review/fen-example)

### 3. GlobalSCAPE｜五项资产全部错列，为什么合计仍然正确？

[2017 年一季报](https://www.sec.gov/Archives/edgar/data/1112920/000118518517001133/globalscape10q033117.htm)中，2016 年末比较列的五个金额与科目发生错配。[发行人首次更正公告](https://www.sec.gov/Archives/edgar/data/1112920/000118518517001276/globalscape10qa033117.htm)并排列出了原值与更正值。

| 2016 年末资产项目（千美元） | 原始 10-Q | 更正后 10-Q/A |
|---|---:|---:|
| 长期存单 | 456 | 12,779 |
| 资本化软件开发成本净额 | 12,779 | 3,743 |
| 商誉 | 3,743 | 12,712 |
| 递延所得税资产净额 | 12,712 | 942 |
| 固定资产净额 | 942 | 456 |
| **五项合计** | **30,632** | **30,632** |

**先不看更正公告，能推到哪一步？** 固定其他项目，只允许这五个金额重新排列。120 种排列都能通过合计检查。季报流动性表和两处附注分别确定了长期存单、软件和递延税资产的金额。剩下的 456 和 12,712 只能分给商誉和固定资产，且都不同于这两行原来的金额。

**五行都必须改，填法却还有两种。** Lean 验证了两种候选的合计相同、改动格数也相同。再查此前已公布的 [2016 年报第 59 页](https://www.sec.gov/Archives/edgar/data/1112920/000118518517000658/globalscape10k123116.htm)，同日商誉为 12,712，固定资产净额就只能是 456。这个结果与发行人的更正一致。

[查看两种候选，下载 Lean 证明 →](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#review/gs-example)

<details>
<summary>更多研报案例</summary>

- [晨星的 29% 是从哪一年算起的？](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#morning) 切换基期，检查增长是否过度集中在第一年。
- [为什么 157 美元的目标价差了 9 美分？](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#zacks) 切换显示精度，观察矛盾何时消失。
- [两种现金流口径相差多少？](experiments/nvda20/proofs/hf-c2.lean#L52-L57) 在 Henry Fund 原报告的指定折现、时点与股数条件下，核对每股差额超过 12.90 美元的推导。

</details>

## 金融基准审计

### 茅台的两项利润都能在年报里找到，为什么相减却差了 2,455.83 万元？

MiniMax Finance Last Exam（FLE）的茅台估值题提供了多份年报和财务导出表。查看[财务导出表](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_贵州茅台_财务数据_数据商导出_20260930.xlsx)中「利润表」的 2021 年一列，D30 是归母净利润，D32 是扣非归母净利润。两者相减，得到归属于母公司股东的非经常性损益。

**D30 与调整前的金额吻合，D32 与调整后的金额吻合。** 下表将 Excel 的百万元换算为元，年报金额保留到分。

| 2021 年数据来源 | 归母净利润（元） | 扣非归母净利润（元） | 非经常性损益（元） |
|---|---:|---:|---:|
| [2022 年报第 5 页](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2022年年度报告_2023-03-31.pdf)，调整前 | 52,460,144,378.16 | 52,581,102,656.24 | −120,958,278.08 |
| [2023 年报第 5 页](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2023年年度报告_2024-04-03.pdf)，调整后 | 52,435,506,622.16 | 52,556,464,900.24 | −120,958,278.08 |
| 题包导出表 D30、D32 | **52,460,100,000** | **52,556,500,000** | **−96,400,000** |

两项利润重述时都调减了 24,637,756 元，差额保持不变。2023 年报第 6 页也直接列出了这笔非经常性损益。导出表两格各允许 5 万元的舍入误差，合计最多 10 万元，无法解释 **24,558,278.08 元**的偏差。[查看 Lean 对两种口径和舍入界限的核验](artifacts/fle-more/Findings.lean#L8-L22)。

**如何选数？** A1 说明历史数取自次年年报的上年同期列。遵循该说明，应从 2022 年报同时取两项数，D32 应为 52,581.1 百万元。如果采用 2023 年报的重述口径，D30 应为 52,435.5 百万元，并注明版本。

### 问题出在哪份材料里？

| 来源 | 可复核的事实 |
|---|---|
| 题包中的财务导出表 | 上述 2021 年利润混用了两版数据。另有一份[标注为 2025 年 1 月 15 日的导出](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_财务数据_导出_20250115.xlsx)，三张表 A1 都称 2024 年报列为空，G 列却分别有 28、41、21 个数值，合计 90 个。估值日为 2026 年 9 月 30 日，仅凭这处矛盾无法认定答题时使用了未来信息。 |
| 题包中的行业汇编 | “茅台基酒产量”B9 比年报少列 4,472.25 吨，详见下方复算。 |
| 上市公司原始披露 | [山西汾酒 2024 年报](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/山西汾酒_600809/01_公司定期报告/600809_山西汾酒_2024年年度报告_2025-04-30.pdf)第 5 页的 2022 年调整后归母净资产、总资产两行错列。发行人公开的全文和摘要均可见这组数字，复算见上文山西汾酒案例。 |

**基准设计。** 目前未确认题目设计存在缺陷。[长版](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/steps/q1/instruction.md?plain=1#L1-L18)和[短版](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-short/steps/q1/instruction.md?plain=1#L1-L3)均要求离线作答。长版还要求数据商导出与年报冲突时以原件为准，并列出差异。表中记录的是可定位的资料问题，无法据此判断由谁引入、是否刻意保留，或是否影响持仓建议和评测排名。

<details>
<summary>补充案例 · 2021 年茅台酒基酒产量</summary>

| 题包中的材料（公开版本 `d00e018`） | 2021 年茅台酒基酒产量 |
|---|---:|
| [白酒行业数据汇编](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/_行业/白酒行业数据_汇编.xlsx)，“茅台基酒产量”表 B9 | 5.2 万吨，即 52,000 吨 |
| [茅台财务数据导出](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/02_历史财务数据/600519_贵州茅台_财务数据_数据商导出_20260930.xlsx)，“产销量与基酒”表 B9 | 56,472.25 吨 |
| [贵州茅台 2021 年报](https://github.com/MiniMax-AI/Finance-Last-Exam/blob/d00e01870df20522841be5210b47d502f4e9642c/public_tasks/maotai-valuation-long/environment/茅台_任务环境/食品饮料行业组/贵州茅台_600519/01_公司定期报告/600519_贵州茅台_2021年年度报告_2022-03-31.pdf)，第 14 页“产品情况” | 56,472.25 吨 |

年报产量折合 5.647225 万吨，四舍五入或截断到一位小数均为 5.6 万吨。[Lean 核验](artifacts/fle-more/Findings.lean#L5-L7)排除了这两种解释。汇编少列约 7.92%，可能压低可售量估计。对估值的影响还取决于库存、勾兑和投放假设。

</details>

[数据复核记录](artifacts/fle-more/review.md) · [历史快照核对](research_v2/FINLEAN_TODO_5D.md) · [另一个案例：基金赎回题的评分规则](research_v2/P0_5ABC.md)

## 快速开始

### 1. 阅读与交互

直接访问[演示站](https://tianyufan0504.github.io/Lean4Finance/?lang=zh)，或下载仓库后用浏览器打开 [docs/index.html](docs/index.html)。所有内容均已整合到同一页面。点击顶部的「中文 / EN」切换语言。案例、图表和金融库检索可离线使用。查看发行方原件及 GitHub 文件需联网。

[财报实操示例](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#review/examples)提供山西汾酒和 GlobalSCAPE 的原始披露链接、可下载的 Lean 证明和复核步骤。

### 2. 自己检查一份证明

安装 [elan](https://github.com/leanprover/elan) 和固定版本的 Lean 后，在 `Lean4Finance/` 目录运行以下命令。两个示例只依赖 Lean 标准库，不需要插件、Mathlib 或远程服务器。

```sh
elan toolchain install leanprover/lean4:v4.36.0
lean experiments/nvda20/supplement/Zacks.lean
lean experiments/nvda20/proofs/hf-c2.lean
```

要看失败是什么样子，可直接阅读[被拒绝的 Zacks 程序](experiments/nvda20/diagnostics/z5-c2.lean.txt)和[诊断记录](experiments/nvda20/runs.json)。它把每股收益分别放大 1,000 倍和 100 倍，要求证明 `7390 < 792`。Lean 拒绝了这条命题。回到原表才能识别单位混用。

### 3. 构建共享金融库

完整项目使用 [Lean 4.36.0](lean-toolchain) 和 [Mathlib v4.36.0](lakefile.toml)。首次构建需要下载依赖和编译缓存。

```sh
lake exe cache get
lake build ResearchCore
lake build
```

[共享库目录](https://tianyufan0504.github.io/Lean4Finance/?lang=zh#library)包含 39 个模块、718 条公开声明，其中有 292 条定理。可搜索 EPS、增长、现金流、会计口径和估值。

## 工作原理

| 步骤 | 输入与工作 | 输出 |
|---|---|---|
| 读取 | 读取报告的 PDF、HTML 文本或 XLSX 单元格、公式和已有缓存 | 来源指纹、页码、证据位置 |
| 建模 | Claude Code 区分原文事实、分析师预测、模型解释和待证结论，自主编写 Lean 定义 | 变量、条件、数学命题 |
| 核验 | 默认原生工作流冻结可编译规格，随后追加证明，保存失败与诊断 | 已证、已证否定、仅实例、未解决等结果 |
| 复核 | 另一个会话对照原文和实际证明，检查单位、时间、舍入及结论范围 | 语义审阅、证据与可复查源码 |

上表描述插件默认流程。NVDA-20 实验使用 Lean 标准库编写核验程序，允许一次修复，未强制冻结每条原命题。实验保留了修复时改题的风险。

**Lean 能检查给定假设是否足以推出写下的命题。** 数字是否来自正确行、两个 EPS 是否使用同一个预测窗口、客户是否会兑现订单，都需要原文或外部证据。没有找到证明也不能据此认定结论为假。

## 安装插件

FinLean 1.6 是 Claude Code 插件。完整审计目前使用 macOS 客户端和自行部署的 Linux Lean 核验端。插件安装包不提供公共计算服务。只想阅读、复算或运行独立定理的读者可以跳过本节。

### 客户端

准备好 Claude Code、Python 3.12 和已获授权的输入文件。使用 `Lean4Finance/` 目录或[安装包](releases/FinLean-Shared-1.6.zip)解压后的根目录，保留安装目录及 Python 环境。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install pymupdf openpyxl lxml
python finlean-plugin-1.6/install.py install --host claude
~/.local/bin/finlean --version
```

若使用安装包，可在下载 ZIP 及[校验文件](releases/FinLean-Shared-1.6.zip.sha256)的同一目录执行 `shasum -a 256 -c FinLean-Shared-1.6.zip.sha256`。安装器注册用户级本地市场和 CLI，将运行目录保存到 `~/.config/finlean/global.json`。已有服务配置时安装过程会执行环境检查和共享库构建。

### 连接已有验证端

验证端需要 Lean 4.36.0、匹配的 Mathlib、项目环境脚本、隔离执行账户、Landlock 和 libseccomp。请先核对 [执行端代码](artifacts/full/native_runner.py) 及[原生验证说明](research_v2/P0_9.md)。下列环境变量须分别指向已配置的 SSH 别名、远端项目绝对路径和远端环境绝对路径。

```sh
python finlean-plugin-1.6/install.py configure --host claude \
  --alias "${FINLEAN_SSH_HOST}" --project "${FINLEAN_PROJECT}" --env "${FINLEAN_ENV}"
~/.local/bin/finlean doctor --json
~/.local/bin/finlean library build
~/.local/bin/finlean library stats
```

首次配置后重启 Claude Code，使用 `/finlean:global` 或 `/finlean:audit`。也可直接运行 CLI，将路径替换为自己的原件和证明。

```sh
~/.local/bin/finlean global report.pdf
~/.local/bin/finlean global model.xlsx --stdlib
~/.local/bin/finlean audit report.pdf --lean Audit.lean
~/.local/bin/finlean global --serve
```

打开[本机工作台](http://127.0.0.1:8787/native.html)对照原文、源码与回执。网页演示不连接这个服务。`--stdlib` 跳过共享库检索，仍使用验证端。自带证明文件走独立检查流程。旧版 DSL 是可选的历史路径。详见[安装及扩展指南](finlean-plugin-1.6/README.md)。

## 仓库导航

| 路径 | 用途 |
|---|---|
| [docs](docs/) | 双语网站、交互案例与核验记录 |
| [experiments/nvda20](experiments/nvda20/) | 实验协议、匿名标签、复算程序、通过与失败的文件 |
| [ResearchCore](ResearchCore/) · [ResearchExtensions](ResearchExtensions/) | 通用金融定义、定理和扩展 |
| [ReportModels](ReportModels/) · [ReportCorpus](ReportCorpus/) | 报告级模型与已整理的证明 |
| [finlean-plugin-1.6](finlean-plugin-1.6/) · [workbench](workbench/) | 当前插件与本地交互工作台 |
| [artifacts/full](artifacts/full/) · [research_pipeline](research_pipeline/) | 核验管线与实现 |
| [research_v2](research_v2/) · [项目计划](research_v2/PROJECT_PLAN.md) | 设计、研究记录和限制 |
| [PROJECT_HISTORY.md](PROJECT_HISTORY.md) | 历史实验与版本背景 |

## 参与复核

欢迎通过 [Issues](https://github.com/HKUDS/AI-Trader/issues) 指出证据误读或提交可复现问题。请附报告发行日期、可公开的来源链接、页码或单元格、计算口径和预期结果。修改定理时请同时说明前提变化，并保留原命题的状态。新增研究样本请使用英文 NVIDIA 公司研报，避免上传受限原件。

本项目借鉴 [Lean-CN-Law](https://lean-cn-law.com/) 将公众案例与技术证明配对展示的方法。项目独立维护，不代表任何发行方、标的公司或模型服务商的意见，不提供投资建议。

## 许可证

原创内容按 [MIT License](LICENSE) 发布。第三方组件沿用各自条款，见 [Third-party notices](THIRD_PARTY_NOTICES.md)。研报、数据、商标和外部资料的权利归各自权利人。
