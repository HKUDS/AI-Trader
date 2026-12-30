# 英伟达公司研报 Lean 工程

## 当前版本 · 共享金融库 1.6

[使用说明](research_v2/P0_10.md) · [原生工作台](http://127.0.0.1:8787/native.html)。默认由 Claude Code 按需检索、导入与复用。使用 `finlean library search "每股收益"` 查定义或定理，使用 `finlean global report.pdf --stdlib` 跳过共享库。普通审计不改写共享模块。

## 默认入口 · 原生 Lean 1.5

[原生 Lean 工作台](http://127.0.0.1:8787/native.html)直接接收英文 NVIDIA 公司原件。使用 `finlean global 原件` 生成定义与证明，或 `finlean audit 原件 --lean 文件.lean` 核验自带源码。历史金融 DSL 工作流已改为显式 `--dsl`，口径回放使用 `--basis`。下文旧版统计只描述对应版本。


## FinLean 研报形式化工作台

[使用说明](workbench/README.md) · [本机工作台](http://127.0.0.1:8787/) · [P0-6b.1 数据与复测](artifacts/adaptive/README.md)

在 workbench 目录运行 python3 server.py，或双击 macOS 启动文件。工作台提供主线图、陈述网络、公式依赖与原文反查。新建拆解使用 Claude Code 默认模型，独立草稿不修改已封存结果。

仅纳入直接分析NVIDIA公司业务、业绩、竞争、风险和估值的英文报告。界面和项目说明保留中文。

[工作台](corpus/nvidia/review.html) · [金融本体与算子](corpus/nvidia/ontology.html) · [登记规范](research_v2/ontology/README.md) · [覆盖账本](corpus/nvidia/COVERAGE.md) · [项目计划](research_v2/PROJECT_PLAN.md) · [清理与核验记录](corpus/nvidia/verification/company_scope_summary.json)

采用来源冻结、结构与引用、独立解读、共享可执行模型、Lean证明、官方披露/第三方引擎对照及留出评测流程。当前独立完整语义验收与最终留出仍为0。

## FinLean 插件 1.1.1

[动态论证工作台](corpus/nvidia/dynamic.html) · [4c 交付、证据与限制](research_v2/P0_4C.md) · [安装包](releases/finlean-1.1.1.zip) · [使用说明](finlean-plugin/README.md)

Claude Code 已使用 22 个真实英文快照完成开发回放，共 21 个报告族。新入口支持 PDF 与 HTML，生成可追溯的 DSL 和 Lean，保留证据缺口，允许跨版本对照。验证仅通过 Claude Code 开展。

## 插件 1.0.1 历史记录

[插件实施计划](research_v2/FINLEAN_AGENT.md) · [待办与验收](research_v2/FINLEAN_TODO.md)

Codex 和 Claude Code 负责规划与阅读，FinLean 提供共用的技能说明和受限核验工具。已部署 CLI 和两端插件，使用两份真实 DBS PDF 完成回放。

[安装包](releases/finlean-1.0.1.zip) · [使用说明](finlean-plugin/README.md) · [验收结果](research_v2/PLUGIN_ACCEPTANCE.md)

## FinLean v1

[统一金融 DSL、等价性与隐藏功能测试](corpus/nvidia/finlean.html) · [待办](research_v2/FINLEAN_TODO.md) · [技术说明](research_v2/FINLEAN_V1.md)

当前评测只采用真实题。H1 只保留 published 组的 6 个销售增长率对照。R1 停用。历史开发情景与软件测试不进入评测。使用 python -m research_pipeline.published_findings 和 python -m research_pipeline.dsl_view 复核真实数据。

## 联合验证

[跨报告工作台](corpus/nvidia/joint.html) · [证据与口径说明](research_v2/JOINT_VALIDATION.md) · [Lean 核验结果](corpus/nvidia/verification/joint_result.json)

覆盖六份主样本的 15 个配对，结合 13 份补充研报与 7 个公司收入控制点，检查历史修订、跨机构价差、财年分母和时点。补充研报仅参与相关字段核对。

## 六份研报的证据与经营机制

[统一审计工作台](corpus/nvidia/portfolio_p0.html) · [扩展方法与复现](research_v2/SIX_REPORTS.md) · [五份新增核验记录](corpus/nvidia/verification/portfolio_p0_result.json)

五份新增案例覆盖 6,656 个证据组合、69 个经营情景、28 个估值分支。原文、补充假设和独立评级复核分别记录。

## DBS 11 月四项 P0

[证据与业务模型](corpus/nvidia/november_p0.html) · [方法、范围和复现命令](research_v2/DBS_FOUR_PRIORITIES.md) · [验证记录](corpus/nvidia/verification/november_p0_result.json)

基于原有单篇模型，新增 51 条 Lean 定理。按金融语义、证据与隐含假设、业务机制、跨模型稳健性依次核验。交互页面区分原文、待核条件与构造值。

## DBS 11 月单篇联合验证

[全局判定与联合见证](corpus/nvidia/november_global.html) · [模型说明与复现](research_v2/DBS_NOVEMBER_GLOBAL.md) · [全量无解证明](corpus/nvidia/source_lean.html?report=dbs-nov#ng_no_original) · [最弱 EPS 比例下界](corpus/nvidia/source_lean.html?report=dbs-nov#ng_sharp_repair)

同口径的 34 条关系无法同时满足。18 条能共享一套金额，其余 16 条各自冲突。隔离冲突后的正反见证仅适用于已声明的补充模型。新增 54 条定理、338 个执行结果对照，工程 73 项测试通过。

## 保留原文前提的审计

[六份研报的原文审计](corpus/nvidia/source_audit.html) · [方法与复现](research_v2/SOURCE_AUDIT.md) · [Lean 核验记录](corpus/nvidia/verification/source_audit_result.json)

本轮覆盖六份报告的 106 个局部问题，143 条 Lean 定理已完成公理核验。24 组数字在声明的同口径和舍入区间内有冲突，7 个问题有正反见证。六份完整评级的独立复现均有披露缺口。

## 补充情景模型

[六份研报的压力测试](corpus/nvidia/review.html#thesis) · [原文与 Lean 联读](corpus/nvidia/source_lean.html?report=inventory#make) · [P0 验证结果](corpus/nvidia/verification/thesis_result.json)

六份报告已完成经营机制、必要充分条件和有限网格反例搜索。两份 DBS 按原文的大盘股 BUY 收益条件核对。四份 Phillip 使用公开正文，完整评级规则和底稿仍缺失。情景参数和搜索频数不能解释为真实业务估计或概率。本轮范围限定为六份样本。

NAS工程：`${FINLEAN_PROJECT}`。所有外部下载须经本机中转。
