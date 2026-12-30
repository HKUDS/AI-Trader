# FinLean 金融本体与算子注册表 v1.0.0

[中文检索页](../../corpus/nvidia/ontology.html) · [概念表](concepts.tsv) · [算子表](operators.tsv) · [机器索引](../../corpus/nvidia/ontology/registry.json) · [Lean 核验回执](../../corpus/nvidia/ontology/receipt.json) · [计划](../FINLEAN_TODO.md)

P0-4c.0 解决跨报告的术语复用和计算复用。报告保留自己的版本、证据和投资假设。两个报告可调用同一函数，同时产生不同的数值、证明义务和结论。

本页保留初版数据。新版请看[4c 全部交付](../P0_4C.md)和[1.1.0 注册表](../../corpus/nvidia/dynamic/registry.json)。

## 冻结范围

| 项目 | 本次结果 | 解释 |
|---|---:|---|
| 英文来源 | 22 个快照，21 个报告族 | 6 份主报告、13 份其他时间链材料、2 份补充材料、1 份镜像。另有 2 项未取得可定位的内容，未绑定 |
| 概念 | 92 个，11 组 | 66 个绑定原文。其余 26 个供推算、形式参数或共享库使用 |
| 观测 | 504 条 | 含 301 个 DBS 表格单元格。文本、范围、空值和镜像均可留下记录，不能把记录数当作独立证据数 |
| 既有 DSL 输入 | 6 份，99/99 | 对照冻结的原字段名、原始值和来源版本。其余材料仅标注选定内容 |
| 算子 | 43 个 | 43 个 Lean 函数签名匹配。10 个有真实数值回放，共 115 次。其余 33 个本轮仅核对签名 |
| 表格关系 | 60 条 | 以来源块 ID 对齐两份 DBS 的既有勾稽，复现 24 处同口径条件下的冲突 |
| Lean 一般性质 | 6 条 | 检查口径缺失、替换所需的身份条件、利润率、P/B、含息评级边界和单位往返 |

这里只用已有真实材料作开发回放。没有合成题、假设扰动或新增盲评成绩。每条成功回放说明 Python 精确分数与 Lean 对该组输入的计算一致。表格披露是否相容仍由原来的舍入区间审计判断。原文理解、适用域完整性、投资结论均需额外证据。

## 怎样读一条记录

- 每个概念有稳定英文 ID、中文名、英文别名、单位与定义。允许一词多义。输入未知术语返回 unresolved，多个候选返回 ambiguous。保留原词，禁止静默创建同义词。
- 具体观测另有来源内 ID、原文和版本哈希、PDF 页码及坐标或 HTML 路径、表头引用、主体、财务期间、发布日期或数据时点、角色、限定词、会计与股本口径、精度及原始单位。计量数值按精确分数规范化。缺失量不会转成零，近似量、区间及侧栏冲突不能直接参与精确计算。
- 算子记录稳定 ID、版本、别名、有序输入、输出类型、适用条件、Lean 全名、定义位置和文件哈希。参数可有抽象类型。利润率依据分子细分，单位转换保留原指标。查询时区分已登记、已核对签名和真实调用。
- 通用计算和语义约束分开。Lean 核对底层有理数、布尔或逻辑类型。Python 检查可判定的输入角色、来源、单位、时点及算子前提。适用域文字中需要研究判断的条件仍需审核。Lean 中的上下文定理仅涉及所声明的字段，尚未证明 Python 全部匹配逻辑的等价性。

## 真实材料里的分界

| 情形 | 处理 |
|---|---|
| DBS 表格 Sales 和 Phillip 正文 Revenue | 同属 `finance.revenue`。主体、财务期间、指引或预测角色另记 |
| DBS 5 月和 11 月报告的 FY2027 | 表头分别写 FY Apr 和 FY Jan。保留原貌，待核实后才允许对齐期间 |
| P/E | 交易、比较对象、估值选用、目标价隐含分别使用四个 ID。仅凭 P/E 无法选定 |
| Net Profit、PATMI 和 adj. PATMI | 分开净利润、归母利润、调整后归母利润，保留利润率对应的分子 |
| DBS 云客户积压订单和 NVIDIA 收入 | 除指标外还要看主体，订单向收入转化需要履约等额外条件 |
| 市值除股价、股价除市场 P/B | 分别输出 `market.share_proxy`、`market.implied_bvps`。不允许直接替代 EPS 股数或独立每股净资产 |
| Phillip 正文、侧栏和镜像 | 侧栏冲突隔离，报告族去重。目标价调整、预测修订、同比和达成率分开登记 |

## 调用

在项目根目录使用只读查询。下列 ID 都来自本轮存档。

```sh
python3 -m research_pipeline.ontology lookup 'P/E'
python3 -m research_pipeline.ontology lookup 'P/E' --role peg
python3 -m research_pipeline.ontology op growthPercent
python3 -m research_pipeline.ontology sources finance.revenue
python3 -m research_pipeline.ontology compare dbs-may/revenue.2027 dbs-nov/revenue.2027
python3 -m research_pipeline.ontology apply accounting.growth dbs-may/revenue.2026 dbs-may/revenue.2027
```

`apply` 接收已有观测 ID，支持 `--as-of YYYY-MM-DD` 限制信息日。无截止日的历史复算可包括报告标示日期之后的行情，不能推作当日可得。跨来源直接替换需要完整一致的上下文。逻辑算子通过 Lean 使用。命令行尚未提供自由组合新投资论证的入口。

## 实现与复核

[来源绑定](../../research_pipeline/ontology_bindings.py)读取冻结的报告、原审计和时间链记录。[登记与类型规则](../../research_pipeline/ontology.py)对接[共享 Lean 定义](../../ResearchCore/FinancialOntology.lean)。[核验器](../../research_pipeline/ontology_verify.py)生成[签名与原值计算](../../corpus/nvidia/ontology/Symbols.lean)和[公理审计](../../corpus/nvidia/ontology/Axioms.lean)。检索页生成前核对来源、实现、生成物和回执摘要。

复核只通过 Claude Code 调用[宿主入口](../../research_pipeline/ontology_host.py)。`kernel` 在 NAS 构建并核验，用本机取回完整的 `corpus/nvidia/ontology/` 后再运行 `local`，检查命令行、页面与 PDF 高亮。最后用 `release` 复核 NAS 副本。工作台使用本机项目根目录的 8766 端口。

本次是研究工程中的共享库。历史 1.0.1 插件仍沿用原有 PDF 路径。现有绑定含人工选取的字段、位置和上下文。新报告通用读取、自动提取、组合与证明依次见 P0-4c.1 至 P0-4c.7。
