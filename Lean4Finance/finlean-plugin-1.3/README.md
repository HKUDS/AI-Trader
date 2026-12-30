# FinLean Plugin 1.3.0

适用于 macOS 上的 Codex 与 Claude Code。这个包包含一套共享 Skill、两份插件清单、本地命令、离线 HTML 渲染器和 PDF.js 许可。验证在现有 FinLean NAS 工程执行。新版流程支持真实英文 NVIDIA 公司研报的 PDF 与 HTML。保留 audit 命令用于旧版 DBS 表格检查。验证宿主只使用 Claude Code。

## 规格冻结与独立证明

在 Claude Code 中使用 /finlean:audit 并指定真实报告和问题。design 生成受限 Lean 写作协议。freeze 独立重读原件、检查原文和前提，返回 run_id、spec_hash、命题清单以及 proof.txt。证明人只能为已冻结的原命题提交证明体，选择 prove 或 refute。条件冲突会阻断核验。revise 另开有父版本的解释分支，保持原版和原有失败记录。查看 audit.html 以了解每一版的实际范围。

```sh
finlean design "REPORT" --out DIR --json
finlean freeze SOURCE_SHA --model model.json --out DIR --json
finlean prove RUN_ID --proofs proofs.json --out DIR --json
finlean frozen-status RUN_ID --out DIR --json
finlean revise RUN_ID --model new_model.json --reason "说明新的解释和依据" --out DIR --json
finlean render RUN_ID --out DIR --json
```

服务端需在已配置的 NAS 工程放置 backend/d4_*.py，使用现有 Python 环境安装的 cryptography 和 Lean Std。由管理员运行 python -m research_pipeline.d4_worker init 并通过可信渠道将 artifacts/frozen-v1/public.pem 复制为本机 ~/.config/finlean/d4-public.pem，核对指纹。私钥只保留在服务端。客户端使用 openssl 验签。本次工作区已部署。隔离保护针对受限提交与低权限 Lean 进程，NAS 管理员和拥有管理通道的本机账号属于受信任边界。

## 通用读取和联合验证

使用 /finlean:audit 指定文件和想回答的问题。Claude Code 自己决定论证范围、证据、计算路径、其他解释和缺证，不强制套用目标价或评级。默认 read 返回带原文编号的 input.txt，Claude Code 拟定 plan.json，compile 按计划生成带回执的运行。运行目录内保留提案、原文锚点、依赖、Lean 代码和程序诊断。每次修改重新编译，原运行按内容哈希保留。

```sh
finlean read "REPORT" --out DIR --json
finlean compile SOURCE_HASH --plan "PATH_TO_plan.json" --out DIR --json
finlean compare RUN1 RUN2 --out DIR --json
```

后两项支持 --as-of YYYY-MM-DD。compare 要求单篇和联合使用相同截止日。仅有解释时允许没有数值证明。证据与单位问题保留在 diagnostics，解释者主动指出的缺证另列，未证明作者有误。只在回放旧协议时使用 read --legacy、compile --claims 和 compare --legacy。

部署依赖原 NAS 的 research_pipeline/c4_*.py、1.1.0 金融本体、已构建的 ResearchCore.ReportBridge 及 finlean_worker.py，另将 backend/plan_*.py 放在同一 research_pipeline 目录。不另建 Agent 或模型调度服务。

## 本机直接使用

已部署的机器可在新会话中直接使用以下方式。首次使用可能需要允许客户端调用命令或访问配置的 NAS。

- Codex 中输入「使用 FinLean 的 audit 技能，核验这份 DBS 英文 NVIDIA 研报，给我 HTML 和需要复核的项目。」也可键入 `$finlean:audit` 选择技能。
- Claude Code 中输入 `/finlean:audit ./report.pdf`，或在命令后说明输出目录与截止日。
- 文件路径有空格时加引号。只要求回执时加入「只返回回执，不读取原文」。在宿主中给出本机文件路径，SSH 工具会将原件发往已配置的 NAS。避免把私有原文粘贴到聊天中。

## 重新安装或迁移

解压后在含 install.py 的目录运行。需要 Python 3.9+、OpenSSH 以及所选的宿主客户端。安装器只注册用户级的本地 finlean-local。建议先检查安装器源码。

```sh
python3 install.py install
# 仅安装其中一个
python3 install.py install --host codex
python3 install.py install --host claude
```

共享命令安装在 `~/.local/bin/finlean`，插件目录复制到 `~/.local/share/finlean/marketplace`。不要求保留解压目录。若 PATH 未包含 ~/.local/bin，可使用完整命令路径。更新后重启客户端或新开会话。

同一台机器的连接配置会保留。其他机器需要已有的可用验证端和通过密钥验证的 SSH 别名。先通过正常 SSH 流程核对主机指纹，连接权限需要访问该工程。以下为路径参数说明，替换为实际配置。

```sh
python3 install.py configure --alias YOUR_SSH_ALIAS --project /absolute/finlean --env /absolute/lean-env
python3 install.py doctor
```

configure 只替换 ~/.config/finlean/config.json。验证端需要现有服务器的 env.sh、pipeline-venv/bin/python、pdfplumber 0.11.9、Lean 4.36、已构建的 ResearchCore.SourceAudit 与 research_pipeline.auto_probe。包内 backend/finlean_worker.py 是该工程的验证端入口，部署时放在服务端 research_pipeline/ 下。包内不含账号、私钥、报告、模型权重或完整 Lean 环境。网络中转策略不变，验证不会从 NAS 获取外部资料。

## CLI 与断点恢复

```sh
finlean doctor --json
finlean audit "./report.pdf" --out "./finlean-runs" --json
finlean audit "./report.pdf" --out "./as-of-runs" --as-of YYYY-MM-DD --wait 0 --json
finlean status RUN_ID --out "./as-of-runs" --json
finlean resume RUN_ID --out "./as-of-runs" --json
finlean verify RUN_ID --out "./as-of-runs" --json
```

- 默认等待 300 秒。--wait 0 只提交，稍后用相同目录与编号恢复。SSH 中断保留本地记录；如果尚未提交成功，resume 可从本机原件重新提交同一编号。若服务端在运行，恢复时查询同一任务。
- 原件大小上限 24 MiB。默认输出目录为 finlean-runs，每份 PDF 单独使用 SHA-256 子目录。同一文件加同一截止日重复执行会复用已有任务。改变截止日或需要独立新任务时请选不同目录。
- --receipt-only 只向调用端输出简短回执。未启用时 JSON 另含日期和评级条件。标题或报价晚于截止日时不返回时点评级，显示页标成事后核对。
- verified 表示所列命题已由内核检查，包括相容、条件冲突和日期判断。它不代表所有财务关系都成立，也不提供投资建议。review 表示版式或证据需要复核，interrupted 表示可恢复的连接中断，tool_error 表示工具错误。退出码分别为 0（含 running）、2、3、1。
- 核验产物包括 source.pdf、contract.json、Probe.lean、check.log、receipt.json、summary.json、run.json 和 audit.html。双击 HTML 可离线联读原件与 Lean。verify 将本地证明、回执、摘要及 HTML 与验证端回传数据重新比对。升级渲染器或移动输出后可先执行 resume 重新生成页面。
- 结果包含报告原文，避免对外分发。任务保存在验证端工程 artifacts/plugin-v1/ 下，便于恢复和复核。受信环境依赖本机及 NAS 的访问控制，当前没有第三方签名或与管理员隔离的独立盲评环境。

## 卸载

```sh
python3 install.py uninstall --host codex
python3 install.py uninstall --host claude
```

分别注销对应插件和本地市场。共享 CLI、配置、历史报告与 NAS 任务保留。
