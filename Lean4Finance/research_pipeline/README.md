# 公司研报处理管线

活动来源仅包含英文NVIDIA公司报告。报告中的比较对象和披露上下文保留；行业综述、多公司报告与纯技术交易材料不进入活动语料。

- `store` / `cli`：快照、语言与公司主题准入。未知主题必须先确认，不能仅凭关键词入模。
- `parse` / `logical`：结构、坐标、原文和候选句段。
- `interpret_dbs26` / `interpret_remaining_dbs`：两份DBS公司PDF。
- `interpret_psr23` / `interpret_phillip` / `interpret_strategy`：Phillip公司公开正文；最后一项仅保留两份有公司基本面/业绩分析的记录。
- `generate_*` / `verify_*`：来源绑定、精确计算、Lean公理审计和第三方数值对照。
- `argument_graphs`：候选支持与计算依赖分开；结构无环不等于语义正确。
- `coverage` / `build_review`：中文覆盖账本和工作台。
- `company_scope_cleanup`：删除回执只保留路径、哈希和原因，不备份删除正文。不要在新增工作后盲目重复执行。

验证示例（在项目根目录、已激活服务器Lean环境）：

```sh
python -m research_pipeline.generate_structure --all
python -m research_pipeline.verify_structure
python -m research_pipeline.argument_graphs
python -m research_pipeline.verify_argument_graphs
python -m unittest discover -s research_pipeline -t .
python -m research_pipeline.coverage
python -m research_pipeline.build_review
```

所有已暴露输入均属于开发集。完整报告语义验收及最终留出仍未完成。

## 六份报告 P0 的复现

冻结的输入和档位见 [thesis_protocol.json](../research_v2/thesis_protocol.json)。复核使用已签入的协议。修改来源或压力网格时，先检查 thesis_specs.py 的原文绑定与模型范围，再单独运行 python -m research_pipeline.thesis_specs 重新冻结协议。

```sh
python -m research_pipeline.generate_thesis
python -m research_pipeline.verify_thesis
python -m research_pipeline.argument_graphs
python -m research_pipeline.verify_argument_graphs
python -m research_pipeline.coverage
python -m research_pipeline.build_review
python -m research_pipeline.build_source_lean_view
python -m unittest discover -s research_pipeline -t .
```

经营模型按增量交付计算新增收入、成本、税前利润和税额。模型保留存量业务。库存减记先影响净利润，再作为非现金费用加回，假定当期获得的税盾从永续期基数剔除。压力测试中的周转资金和资本开支按持续的再投资水平处理。P/E 与 P/B 不把现金分支接入目标价。折现情景只含一个显式期与其后的永续价值，使用归一股本，未尝试反算填补券商底稿。

每份报告的 conditions 与 guardedThreshold 分别给出一般充要条件和单变量边界。前者覆盖正、零、负斜率，后者固定其余基准参数。主判断采用严格大于，报告目标比较采用大于等于。Phillip 的报价比较只检验模型价值变化比例能否达到原文目标价修订比例。对于未披露的评级规则，assess 在输入缺失时返回 none。条件化区间的端点约定属于项目假设。

程序按六维有限网格独立枚举，与 Lean 执行轨迹和全部受限反例集合精确比对。排序依据是改动维度数、各档位序号和及字典序。最小性由完整有限枚举检查。每份报告的具体见证由 Lean 内核核验，联合见证还核验所有非空真子集。连续域上的单参数充要条件与有限网格搜索结果分开记录。

逐情景的精确分数与原始坐标见 [执行日志](../corpus/nvidia/verification/thesis_execution.log)。CASE 行依次记录报告、六个坐标、STAGES 列表的十二个数值、有效性、主判断、方向保持、改动数、报告比较线与报告比较结果。FLIP 行列出保留方向的主判断反例。各报告 JSON 保存基准、最少改动、同收入利润、联合冲击、目标比较反例以及不同参数子集的首个见证。
