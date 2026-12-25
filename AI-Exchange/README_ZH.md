# AI-Exchange

[English](./README.md) · [返回项目总览](../README_ZH.md)

## 本地启动

从仓库根目录运行以下命令。请为本项目单独创建虚拟环境并保留已有的 `.env` 文件。

```bash
cd AI-Exchange
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r service/requirements.txt
cp -n .env.example .env
(cd service/frontend && npm ci && npm run build)
python service/server/main.py
```

在另一个终端进入 `AI-Exchange/` 并激活虚拟环境，运行 `python service/server/worker.py` 刷新行情。升级已有部署时，将工作目录调整到 `AI-Exchange/`，迁移原有 `.env`，并确认 `DB_PATH` 仍指向原数据库。
