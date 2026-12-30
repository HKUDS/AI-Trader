# FinLean Native 1.5

macOS 上使用已有 FinLean 内网验证端、Claude Code 和 Python 3.12。解压后保留完整目录，安装脚本将记录运行时路径。需已有 SSH 别名和 FinLean 服务器配置。Linux 验证端需安装 Lean 4.36.0、libseccomp 和支持 Landlock 的内核。包内不含密码、个人连接配置、会话和原始 PDF。

```sh
python3 -m pip install pymupdf openpyxl lxml
python3 finlean-plugin-1.5/install.py install --host claude
~/.local/bin/finlean global --serve
```

[打开原生工作台](http://127.0.0.1:8787/native.html)。Claude Code 可使用 `/finlean:global` 或 `/finlean:audit` 加英文 NVIDIA 公司报告文件路径。已有会话如仍显示旧版技能，请重启 Claude Code。

```sh
finlean global report.pdf
finlean audit report.pdf --lean Audit.lean
finlean global --list
```

直接生成 Lean 是默认方式。自带源码需要同时提供关联原件，独立复核会对照原文。原件文本及代码会发给本机已配置的模型服务，Lean 文件会在内网隔离进程中编译。启用历史结构化工具需另装 z3-solver 和 Node.js。可选命令为 `finlean global report.pdf --dsl`、`finlean global report.pdf --basis` 及 `finlean audit --legacy report.pdf`。见 research_v2/P0_9.md。
