# FinLean · NVIDIA 研报复测

打开[离线工作台](artifacts/six/index.html)或[复测报告](research_v2/P0_6AB.md)。证据按主题、陈述、数学命题三个不同分母登记。

在 Claude Code 中进入 artifacts/six，执行 python3 -B offline.py 可用 Python 标准库重算主要统计，核对输入、源码、冻结记录与证明日志。可用 Lean 4.36.0 运行 lean Verified.lean 复核内核结果。包内不含完整 PDF、私有评审目录及主机凭据。复跑原件抽取、模型生成与隔离评审依赖项目工作区。

本机阶段入口为 audit.py。setup、refresh 读取已登记 PDF，sem.py 只调用隔离 Claude Code。drafts、models、consult 生成修订请求，benchmark 冻结、执行内核并构建评测包，scores、qa 进行交叉汇总，challenge、post 是封存后的诊断，release 负责完整性与解包检查。所有冻结文件保留，不能覆写。新增评测须换用独立目录。
