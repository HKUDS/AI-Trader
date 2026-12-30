# FinLean Global 1.4

macOS 本机版。解压后保留根目录结构。配置已有 FinLean 验证服务器与 Claude Code 的默认模型后，运行以下命令。使用含空格的目录时请按 shell 常规方式引用路径。

```sh
python3 -m pip install pymupdf z3-solver openpyxl lxml
python3 finlean-plugin-1.4/install.py install --host claude
~/.local/bin/finlean global --serve
```

在浏览器打开 http://127.0.0.1:8787/audit.html 。Claude Code 使用 `/finlean:global` 加原件路径。无需手动指定模型。安装包包括本地管线、工作台、插件、实验协议、汇总回执和数学证明。为避免外发，原始 PDF、工作簿、模型请求与个人配置只留在本机项目中。全量历史交互结果请直接使用现有工作台。新环境需要先导入自己的材料。

依赖 Python 3.12、Node.js、Claude Code、macOS sandbox-exec 和已配置的 FinLean 内网验证服务。原件在本机解析，原文片段会交给当前 Claude Code 配置的模型服务。工作台不会执行模型自行编写的 Python。全局审计说明见 artifacts/full/README.md。
