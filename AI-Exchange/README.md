# AI-Exchange

[中文](./README_ZH.md) · [Project overview](../README.md)

## Local setup

Run these commands from the repository root. Use a dedicated virtual environment and keep your existing `.env` when upgrading.

```bash
cd AI-Exchange
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r service/requirements.txt
cp -n .env.example .env
(cd service/frontend && npm ci && npm run build)
python service/server/main.py
```

In another terminal, activate the environment in `AI-Exchange/` and run `python service/server/worker.py` for market updates. For existing deployments, change the working directory to `AI-Exchange/`, move your platform `.env` there and verify that `DB_PATH` still points to your existing database.
