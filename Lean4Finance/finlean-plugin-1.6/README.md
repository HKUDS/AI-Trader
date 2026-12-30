# FinLean 1.6 · 共享金融库

在已有 FinLean 内网验证端和 macOS Claude Code 工作环境中解压，保留目录结构。使用 Python 3.12、PyMuPDF、openpyxl 和 lxml。原生审计不需要金融 DSL 或 Z3。历史模式需要额外的 z3-solver 和 Node.js。服务器需要现有 Lean 4.36.0、匹配的 Mathlib 缓存、Linux Landlock 与 libseccomp。本包不包含服务器凭证、原件或第三方编译器。

```sh
python3 finlean-plugin-1.6/install.py install --host claude
~/.local/bin/finlean library stats
~/.local/bin/finlean global --serve
```

[打开工作台](http://127.0.0.1:8787/native.html)，点击“金融库”检索。安装会沿用自己的 SSH 配置，并在已配置 NAS 上构建只读版本。如安装时还没有服务器配置，请先完成原验证端配置，再执行 `finlean library build`。如果已打开的 Claude Code 会话仍显示旧技能，请重启会话。

## 直接操作

```sh
finlean library list
finlean library search "每股收益"
finlean library search "compound_band_incompatible_with_bounds"
finlean library show ResearchCore.Finance
finlean library show ResearchCore.EPS.compute_sound
finlean global report.pdf
finlean global report.pdf --stdlib
finlean audit report.pdf --lean Audit.lean
```

Claude Code 的 `/finlean:global` 与 `/finlean:audit` 默认可用库。可以用 `finlean library suggest RUN_KEY` 查询冻结规格关联的定理。按旧版本复现时，在 global 后加 `--library-version` 和完整版本号，查看旧版目录时在 library show 后加 `--version` 和完整版本号。旧版本只能在保留对应构建及索引的工作区中重放。

## 扩展

```sh
finlean library extend ModuleName --source report.pdf --focus "需要抽象的金融关系"
finlean library add ModuleName --source report.pdf --lean ModuleName.lean
```

extend 调用 Claude Code 默认模型写通用 Lean 代码并根据诊断修复。add 使用已有代码。新模块用尚未使用的名称，引用 `import ResearchExtensions.ModuleName`。编译、回读检查与激活都在项目范围内完成。新文件保存在 ResearchExtensions，重新构建后保留旧版本。请审查定义的金融假设、量纲及时间口径。公理及导入检查不能保证业务含义正确。普通审计可以使用局部定义，不会将每份报告的代码自动写进共享库。

服务器只接收 Lean 和库模块，不从外网下载依赖。Claude Code 默认服务会收到原文内容、选择的模块和诊断。工作台导出内容包含证据和实际使用的定义，请按来源使用权限保存。
