# 六份英伟达英文研报的原文前提审计

[审计页](../corpus/nvidia/source_audit.html) · [原文与 Lean](../corpus/nvidia/source_lean.html) · [命题图](../corpus/nvidia/source_audit.json) · [核验记录](../corpus/nvidia/verification/source_audit_result.json)

## 验证单位

一项审计对应一个局部问题。先固定券商、版本、期间、单位、同口径假设和待检验结论，再选择直接可定位的输入。表格按财务摘要第 2 页的印刷数字绑定，保留 FY Apr 与 FY Jan。四份 Phillip 只涉及已取得的英文正文。所有输入都是关于报告如何陈述的记录，未来预测没有被提升为历史事实。

| 研报 | 局部问题 | 条件冲突 | 双向见证问题 | 重点 |
|---|---:|---:|---:|---|
| DBS 2026-11-18 | 44 | 16 | 1 | CY27F P/E、报价日期、财年预测与两档评级 |
| DBS 2026-05-25 | 35 | 8 | 2 | FY27F P/B、股息门槛与同比勾稽 |
| Phillip 2023-05-29 | 6 | 0 | 1 | 指引区间及上调目标价后的潜在涨幅 |
| Phillip 2025-03-04 | 7 | 0 | 1 | Blackwell 放量、PATMI 利润率和折现 |
| Phillip 2025-06-02 | 7 | 0 | 1 | H20 减记、约数和达成率 |
| Phillip 2026-03-02 | 7 | 0 | 1 | 展期、折现差、同业折价舍入 |

六份报告共 106 项。37 项局部相容、24 项条件冲突、16 项条件成立、7 项有双向见证、18 项披露不足、1 项待核日期、3 项为补充模型。143 条定理包括共享数学规则、报告实例和修正演示。同一问题可对应多条定理，披露不足和日期复核不计为 Lean 证明。

## 证据与依赖

每份报告的 claims 记录原句、显示值、单位和锚点。nodes 区分 inputs、context、uses 和 goal，edges 给出带角色的依赖关系。path 用于前端导航，各环节独立判断。context 只作语境，compares_only 指向待核对的原文主张，不参与求值。S1 表示原文记录，S3 表示公开写明的定义或数学规则，S5 表示研究者补充的机制。派生结果作为独立节点存储。旧压力网格不进入本层。

生成器检查直接与间接目标回流、循环、来源缺失和跨层引用。存在上游信息缺口时可记录为阻断原因，不能把冲突或补充模型用来证明原文评级。以报价和目标价为前提检验 BUY 时允许使用报价目标，检验正向估值时目标价只作比较。

## 如何判读

- Forced 要求存在可行状态，并证明每一个可行状态都满足命题。OpenQuestion 要求相同前提下各有一个正、反见证。恒等式、等价关系和具体数值关系直接证明。无证据和未确认语义不会被编成假命题。
- 两份 DBS 检验 42 项同比与 18 项利润率。金额半宽为 0.5 百万美元，百分数半宽为 0.05 个百分点。Phillip 的同业折价额外检查一组三个整数显示值。全部采用封闭区间，条件冲突在更严格的半开舍入规则下仍存在。
- 正值条件下，求解器在金额区间与基数乘因子区间的交集中构造有理数见证。独立复算从金额除基数的上下界检验。若无交集，Lean 证明 MinimalConflict，包括去掉任一单元格约束或去掉等式后均有解。Restore 用两项金额反算可行因子，原表保持不变。局部相容不能保证不同单元格组能同时取到所有见证。
- DBS 的每股指标检验固定倍数、参考价、总回报规则和门槛。正反见证用零股息、正的每股指标构造，分别令价格涨幅为门槛的两倍及零。它们只说明倍数与报价不足以单独保证评级。展示目标价作为已知输入时，另验 12 个月股息非负的两档规则。最小充分性只在固定评级政策、两价为正、股息非负条件下，针对报价和目标价两个区间的子集证明。
- Phillip 的双向见证只改变未知的两期可比价格之比，以新旧目标价比作为严格临界值。没有将潜在涨幅替代评级。约 3% 的下调只取方向。缺少估值底稿、股数、同期间映射、参考价格或评级政策时，保留披露不足。
- 定性业务证据不自动推出财务预测。交付瓶颈与增量成本条件单独标作补充模型。不存在覆盖全部披露与所有关联变量的整份报告反例。未完成独立语义审阅及留出检验。

## 复现

在服务器工程目录执行以下命令。依赖使用 NAS 已安装的 Lean 和 Mathlib，外部下载经本机中转。

```sh
cd ${FINLEAN_PROJECT}
source ${FINLEAN_ENV}/env.sh
source ${FINLEAN_ENV}/pipeline-venv/bin/activate
python -m research_pipeline.source_audit
python -m research_pipeline.verify_source_audit
python -m research_pipeline.source_audit_view
python -m research_pipeline.build_source_lean_view
python -m research_pipeline.build_review
python -m unittest discover -s research_pipeline -t .
```

生成器从冻结解读读取数据。核验程序重新生成并比对账本、Lean 文件、证明名称和审计日志摘要。定理只允许标准公理 propext、Classical.choice、Quot.sound。负向检查文件 SourceAuditNegative.lean 必须在三个指定数值命题失败，不能因缺失模块或解析错误通过。分屏页和审计页读取同一份通过校验的证书。静态网页代表构建时快照，输入有变化时需要重新构建。

浏览器回归使用本机 Chrome 和 Playwright，按工作台相对路径打开各报告，遍历全部问题、证据高亮、缺失状态和筛选控件。测试命令为 `node research_pipeline/check_source_audit_ui.cjs`，默认读取本机 8766 端口的工程目录。
