# AI-Trader

[English](./README.md) · [返回项目总览](../README_ZH.md)

## 本地启动

从仓库根目录运行以下命令。请为本项目单独创建虚拟环境并保留已有的 `.env` 文件。

```bash
cd AI-Trader
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env
```

可先运行 `python -m quant_backtest.cli --data-source sample` 进行离线示例回测。示例配置将数学工具设在 8100 端口，平台 API 可同时使用 8000 端口。

在 `.env` 中配置模型和 Alpha Vantage 密钥，核对 [小时级配置](./configs/default_hour_config.json) 的模型与日期范围。运行 `bash scripts/main_step2.sh` 启动 MCP 服务，在另一个终端进入同一目录并激活虚拟环境，运行 `python main.py configs/default_hour_config.json`。

[原版论文](https://arxiv.org/abs/2512.10971)对应的[代码和历史交易日志](https://github.com/HKUDS/AI-Trader/tree/Official-AITrader-v1)保留在原分支，也可参阅[公开数据集](https://huggingface.co/datasets/T1anyu/AI-Trader)。新运行记录写入本地 `data/agent_data*/`。
