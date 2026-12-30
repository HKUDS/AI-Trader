# FinLean 1.0.1 · P0-4a 与 P0-4b 验收

> **当前验证规则**　后续所有验证、回归、端到端验收和盲评只使用 Claude Code 作为宿主，禁止调用 Codex 或以其作为备用验证端。保留既有双端记录供追溯。FinLean CLI 与 Lean 内核仍作为 Claude Code 的验证工具。

[安装包](../releases/finlean-1.0.1.zip) · [校验摘要](../releases/finlean-1.0.1.zip.sha256) · [用法与部署](../finlean-plugin/README.md) · [两端回执对比](../artifacts/plugin-test/acceptance.json)

## 交付

本机两个宿主均以用户级本地市场 finlean-local 安装并启用 finlean。共享命令在 ~/.local/bin/finlean，安装副本在 ~/.local/share/finlean/marketplace。两套宿主清单和一个 audit Skill 共同调用本地 Python CLI。用户配置与 NAS 地址单独保存在 ~/.config/finlean 中，不含在安装包内。包内包含部署到现有 FinLean 工程的 Python 验证端入口，未捆绑整个 Lean 工具链。

本机 finlean doctor 已核实 NAS 解析器 pdfplumber 0.11.9、Lean 4.36.0、共享库文件及运行目录。NAS 通过预先配置的 SSH 密钥连接，服务端入口只接受 doctor、audit、status 三种 JSON 请求。任务在 NAS 独立运行，保留原件、约束、证明、日志及文件摘要。服务器已有 SSH 账号的其他权限未变。当前回执通过 SSH 回查和摘要校验，不能抵御持有服务器管理权限者的恶意修改。

## 宿主验收

- Codex 通过桌面应用自带 CLI 0.179.0-alpha.5.1 在新会话接收中文指令，读取已安装的 finlean:audit Skill，实际运行两条 CLI 核验命令。独立安装的 0.132.0 能发现市场和安装插件，但在本机账号上发起模型请求时报模型不可用。未修改全局模型配置。
- Claude Code 2.1.72 通过 /finlean:audit 加中文任务触发，系统记录包含已加载的插件和 Skill，实际运行两条 CLI 核验命令。使用本机已有模型配置。
- 两个宿主都使用 --receipt-only，模型仅收到运行号、路径及摘要。FinLean 将真实 PDF 交给已配置 NAS。完整输出保存在本机，未上传到公开网站。另在临时用户目录解压安装包测试安装，两个客户端均识别 1.0.1。
- 首次渲染测试发现直接以 file 协议打开 HTML 时浏览器无法启动 PDF 模块 Worker。1.0.1 改用同一页面内的 PDF.js 处理模块。更新后两个宿主均重新独立提交两份原件，离线浏览器检查了各行、原文页码、评级与日期切换、证明及窄屏布局。

| 真实资料 | 数值关系 | 评级条件 | 日期 | 证明 | 同口径冲突 | 核验产物 |
|---|---:|---:|---:|---:|---:|---|
| DBS 2026-05-25 | 26 | 2 | 1 | 29 | 8 | [Codex](../artifacts/plugin-test/codex/45c24f501aad0d4db812470e0cc1f052ce691e7ea4b89f95b05e8a9864602abd/audit.html) · [Claude Code](../artifacts/plugin-test/claude/45c24f501aad0d4db812470e0cc1f052ce691e7ea4b89f95b05e8a9864602abd/audit.html) |
| DBS 2026-11-18 | 34 | 2 | 1 | 37 | 16 | [Codex](../artifacts/plugin-test/codex/aa61c7e85ce6e2a5b1aa539f9c33b4b82b0eebe9f42f3543436f79bf65974f81/audit.html) · [Claude Code](../artifacts/plugin-test/claude/aa61c7e85ce6e2a5b1aa539f9c33b4b82b0eebe9f42f3543436f79bf65974f81/audit.html) |

四次宿主运行均有独立编号。相同文档的冻结规格、Lean 源码、检查结果及验证端指纹相同。180 处数字引用的文本、页码和坐标与先前已审核的记录一致。汇总按两份原件去重。另有两次 CLI 直测，5 月使用 --wait 0 后恢复同一任务，11 月指定 --as-of 2026-11-18 后因 20 日报价移除时点评级。双方的运行副本均用原编号 resume 并 verify 通过。

## 复核与范围

在 lean_server 下执行 `python3 -m research_pipeline.plugin_acceptance` 核查现有结果，不调用模型。离线浏览器回放使用 `node research_pipeline/check_plugin_html.cjs artifacts/plugin-test/codex artifacts/plugin-test/claude`，需要本机 Playwright 和 Chrome。打包使用 `python3 -m research_pipeline.package_plugin`。

测试只使用两份真实已见报告，属于版式与工程回放。未将重复运行计为新样本或独立盲测。当前覆盖同比、利润率、给定目标价的 BUY 条件、日期先后。对缺失条件只能报告缺口。P0-4c 起将扩展到不同版式、自然语言语义和复杂论证，不宣称现有插件可以验证任意研报全文。
