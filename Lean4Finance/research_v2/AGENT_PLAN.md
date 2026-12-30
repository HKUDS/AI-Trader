# FinLean 1.2.1 · 由 Claude Code 设计研报审计

[五份真实研报回放](../corpus/nvidia/agent_plans.html) · [插件安装包](../releases/finlean-1.2.1.zip) · [使用说明](../finlean-plugin-1.2/README.md) · [回放统计](../corpus/nvidia/agent_plans/summary.json) · [Lean 命题](../corpus/nvidia/agent_plans/Replay.lean)

## 分工

用户提出研究问题。Claude Code 直接阅读这份原文，决定分析范围、投资命题、候选解释、依赖关系、计算路径、所需证据与可用工具。分析问题可以包含多个解释，并且不要求每篇都出现估值或评级。允许自定义概念名、表示一项证据的多个原文片段、标注重复文本出现次序和显式的跨期解释。模型外的本地概念只在当前报告内有效。原始问题保留在每版计划中，原文不支持的数值应留空。

程序处理文档坐标和内容哈希，检查引用、输入类型、来源数字、符号、单位、依赖循环、已知时点及结论回流。它只对被选择的计算生成 Lean 命题，保留程序诊断与未解决引用。调用者不得输入任意 Lean 或操作系统命令。通过单位检查并不证明比较对象相同。跨期说明、会计口径、主体归属和替代解释仍需要语义审核。

| 以前的行为 | 新入口的处理 |
|---|---|
| 预先指定业务、收入、利润等七个阶段 | 每份报告的 questions 和 edges 由 Claude Code 决定 |
| 每份材料固定列出业务缺口，目标价没生成就追加结论缺口 | 仅对问题明确请求且有原文依据的补证项建立记录。不把问题未覆盖当成原文遗漏 |
| 提及 WACC 即尝试套入 DCF | 由解读者决定估值方式，单独计算 WACC 变化不触发 DCF |
| 自由提取值不能用于公式 | 允许经过锚点、单位、依赖和数值检查的宿主输入。已披露结论只参与条件诊断 |
| 非注册词只能等待登记 | 可用局部概念和通用算术，保留与共享概念的区别 |
| 固定输出“原始前提不足” | 页面分别标明分析解释、未验证引用、计算、程序诊断和补证请求。没有数值义务时不能声称已完成数值证明 |

表格区间和评级条件仍是专用检查，只有计划指名调用时才导入其相关结果。联合比较保留相对严格的日期、版本、股本和政策保护。条件评级使用已披露的目标价，不据此认定券商定价正确。主动提出的补证需求可能过多、重叠或有误，必须结合每个问题审查。

## 使用

在 Claude Code 中输入 `/finlean:audit`，附上实际英文 NVIDIA 公司研报路径和研究问题。Skill 直接在宿主中运行，未另建调度 Agent。read 返回 input.txt 和 document.json。Claude Code 在该目录下编写 plan.json，可以重读、修订、再编译。运行 ID 由计划、文档和生成物共同确定。单独保存问题和解释的版本有利于复核。多篇共用同一个截止日才能 compare。

```sh
finlean read "REPORT" --out DIR --json
finlean compile SOURCE_HASH --plan "PATH_TO_plan.json" --out DIR --json
finlean compare RUN1 RUN2 --out DIR --json
```

历史协议保留在 read --legacy、compile --claims 和 compare --legacy，旧版 DBS audit 命令仍可调用。1.1.1 的 [265 条归因](../corpus/nvidia/issue_review.html) 和 [22 份回放](P0_4C.md) 没有改写。原版工程及清单保留，新版插件源码在 [finlean-plugin-1.2](../finlean-plugin-1.2/README.md)。

## 本次开发回放的边界

只通过 Claude Code 处理真实来源，不加入合成题。样本覆盖 2018 年 Phillip 业绩快报、2025 年 6 月与 2026 年 3 月的 Phillip 估值评论，以及 DBS 2026 年 5 月和 11 月的两份 PDF。五份批量提案使用逐篇隔离的 Claude Code 读取与反馈，安装版另提供带参数名、单位的阅读提示。反馈阶段用程序合并 Claude Code 提议的修改，保留旧版合法证据以防修订丢失引用。初稿、最终计划和编译记录按原文哈希前五位保存在 [回放目录](../corpus/nvidia/agent_plans/) 下。

保留了 31 个原始问题，120 项定位证据。初稿程序诊断共 126 条，修订后 63 条。82 条补证请求由 Claude Code 主动提出，未做跨问题语义去重，不据此计算原文错误率。102 个 Lean 命题包含条件计算、重复用途和表格勾稽。与旧协议的 265 条记录定义不同，无法直接比较百分比。五份已见材料不代表全部报告或独立盲评。

[计划编译器](../research_pipeline/plan_model.py) · [阅读协议](../research_pipeline/plan_input.py) · [NAS 执行端](../research_pipeline/plan_worker.py) · [批量回放与核验](../research_pipeline/plan_acceptance.py) · [内核回执](../corpus/nvidia/agent_plans/receipt.json)

## 安装版一次真实会话的三次提交

[三版差异清单](../corpus/nvidia/agent_plans/history.json) · [安装版及回放核验记录](../corpus/nvidia/agent_plans/acceptance.json)

Claude Code 在 2025 年 6 月 2 日的 Phillip 报告中自行研究盈利下调、目标价上调与 WACC 调整。三版各自保留编号。诊断数依次为 19、5、0，提出的数值步骤依次为 5、5、2，内核通过的步骤为 0、1、2。最后一版的两条证明分别是目标价 130 到 145 美元的相对上调幅度约 11.54%，以及 WACC 7.9% 到 7.5% 的变化为负 40 个基点。

原计划的目标价绝对差、两项预测达成率差和减记额与调整幅度的比值未在最终版中保留为数值步骤。前两项出现在文字说明中。此轮回执未证明这三项，也没有证明折现率变动足够推出目标价。不同提案的诊断数量不能替代对原问题和证明覆盖的检查。[版本比较工具](../research_pipeline/plan_history.py)单独列出增加、修改、撤回和通过的项目，不猜测变更原因。这是本次验收的事后检查，未设置自动拒绝撤项的门槛。

另外使用已安装 CLI 分别编译两份 PDF 和一份 HTML，再执行联合检查。该组三篇复核了 99 条命题，未形成新的跨报告可比关系。五份样本的汇总回放、三篇联合检查和安装会话存在重叠，不相加。
