# AI-Trader

[中文](./README_ZH.md) · [Project overview](../README.md)

## Local setup

Run these commands from the repository root. Use a dedicated virtual environment and keep your existing `.env` when upgrading.

```bash
cd AI-Trader
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env
```

For an offline smoke test, run `python -m quant_backtest.cli --data-source sample`. The example configuration uses port 8100 for the math tool so the platform API can use 8000.

Set your model and Alpha Vantage credentials in `.env` and review the models and dates in the [hourly configuration](./configs/default_hour_config.json). Start MCP services with `bash scripts/main_step2.sh`. In a second terminal, activate the same environment in `AI-Trader/` and run `python main.py configs/default_hour_config.json`.

The [original paper](https://arxiv.org/abs/2512.10971) links to the trading benchmark. The [v1 branch](https://github.com/HKUDS/AI-Trader/tree/Official-AITrader-v1) preserves the original code and run logs. See also the [public dataset](https://huggingface.co/datasets/T1anyu/AI-Trader). New runs write locally to `data/agent_data*/`.
