# 六份英伟达公司研报的证据与经营模型

[统一入口](../corpus/nvidia/portfolio_p0.html) · [11 月完整案例](../corpus/nvidia/november_p0.html) · [五份新增账本](../corpus/nvidia/portfolio_p0.json) · [新增公理审计](../corpus/nvidia/verification/portfolio_p0_result.json)

沿用 DBS 11 月案例的四步流程。每份报告单独判断，未将某家机构的规则或预测输入转给另一家机构。原样本没有作为留出集。DBS 11 月仍保留自己的经营方程和完整证明，详见 [四项验证](DBS_FOUR_PRIORITIES.md)。

| 报告 | 核心问题 | 待核条件数 | 条件子集 | 经营情景含基准 | 估值分支 |
|---|---|---:|---:|---:|---:|
| DBS 2026-05-25 | 营收、留存与 FY27F P/B | 9 | 512 | 12 | 6 |
| Phillip 2023-05-29 | 数据中心与费用节省 | 10 | 1,024 | 14 | 2 |
| Phillip 2025-03-04 | Blackwell 放量和盈利承压 | 10 | 1,024 | 14 | 6 |
| Phillip 2025-06-02 | H20 一次性损失与现金加回 | 11 | 2,048 | 15 | 6 |
| Phillip 2026-03-02 | 估值展期与折现差 | 11 | 2,048 | 14 | 8 |

## 四个步骤

1. 语义。逐项绑定已冻结解读的版本、单位和期间。用 Lean 报告索引隔离同属 FY26e 的两期预测。约 3% 只用于名义压力情景，不作为精确利润等式。DBS 财务表的 FY Apr 和正文的 FY27F 保留对齐义务，表内市场 P/B 与目标倍数分开记录。
2. 证据。逐条记录原文支持的业务原因及尚需验证的量。按经营重建、独立盈利底稿和可用时的直接 BVPS 路径递归寻找最小组合。逐条删除后检查路径失效，再穷举所有条件子集核对。评级与目标价只用作比较。最小性只对手工编码的条件图成立。补足证据仅允许开展复核，不代表结果成立。
3. 机制。复用已编译的经营与现金流函数。显示基准和一次只改变一个输入的诊断。DBS 保留 20 倍 P/B，旧表的 81.2% 增速不能精确重建销售金额。Phillip 分别检查节省费用、启动成本、减记税盾与展期现金条件。基准的旧收入、利润、费用及敏感性参数属于补充情景，不能视为原文反例。
4. 稳健性。DBS 用三种利润重建和两种同期股息假设，反解其他权益变动门槛。若用 18 倍市场 P/B 反推同一期 BVPS，条件价格为 243.90 美元。未锁定分母口径，不能据此断言 250 美元有误。Phillip 检验同一估值时点的永续现金流部分。终值倍数为现金倍率乘旧折现差除新折现差，缺少增长率时只作标注过的情景。最后一列的隐含现金倍率不回流至正向估值。

## 验证边界

新增 27 条 Lean 定理，386 项数值复核由 69 × 5 项经营输出、6 × 3 项 P/B 价格及边界、1 项同分母价格和 22 个终值倍率组成。另有 6 项必须因类型错误而失败的测试。完整估值底稿和四份 Phillip 独立评级政策仍缺失。模型阈值、终值变化与评级标签分层呈现。

## 复现

在已安装 Lean 环境的 NAS 上执行，依赖已有的原文审计、情景模型与 DBS 11 月证书。

```sh
cd ${FINLEAN_PROJECT}
source ${FINLEAN_ENV}/env.sh
source ${FINLEAN_ENV}/pipeline-venv/bin/activate
python -m research_pipeline.portfolio_p0
python -m research_pipeline.portfolio_view
python -m research_pipeline.november_p0_view
python -m research_pipeline.build_source_lean_view
python -m research_pipeline.source_audit_view
python -m research_pipeline.build_review
python -m unittest discover -s research_pipeline -t .
```

本机以 8766 端口提供工程目录，使用 Chrome 与 Playwright 执行 `node research_pipeline/check_portfolio.cjs`。该检查覆盖五份报告的每条最小路径、单项移除、模型切换、原文定位、窄屏布局及返回 DBS 11 月案例。
