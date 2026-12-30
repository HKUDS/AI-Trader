# 数据审计补充材料

浏览 index.html 或 review.md。全部来源均在网络原件及 results/urls.json 中定位。验证程序和提取后的证据供追溯，不分发题包原件。若需核对 Lean，可在 Claude Code 中使用 Lean 4.36 执行 lean Findings.lean。原件全量重跑依赖工作区前次登记文件、已配置的验证服务器和本轮原始资料目录。

数据范围只含 FLE 公开用户环境及官方交叉凭证，固定到 d00e01870df20522841be5210b47d502f4e9642c。intro.json 记录来源筛选清单，合成题材不进入有效发现。comparable 标记或数值检索仅作筛查。results/retrieval.json 的 nearest 不能当成匹配到对应科目。行业汇编与分项的初筛以单元格量级匹配，最终基酒误差按更宽松的 0.1 万吨量级与截位反查。

先后修订回执路径与筛查结果的年份排列顺序，固定按时间升序重放。三次声明完全一致，最终绑定见 results/locked.json 及 verified.json。Lean 覆盖 21 个命题，分别检查产量、版本相容性和同口径差额、Meta 收入与增长率区间、指引和净利润基数、新秀丽品牌占比。模型没有验证证券市场真实情况或题目的评分标准。
解压后可用 Python 3 运行 python3 offline.py 检查证据及回执。
