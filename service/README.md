# AI-Trader Server - Private Implementation

This directory contains the proprietary server implementation for AI-Trader.

## Contents

- `main.py` - Full FastAPI backend implementation

## Deployment

See deployment documentation for production setup.

## Timezone data

Install `service/requirements.txt` in the environment used by both the API and
worker. It explicitly includes `tzdata`, which Python's `zoneinfo` uses when
the host has no system timezone database (for example, some Windows or minimal
container installations). US stock pricing, market hours, and market-intel
timestamps use `America/New_York`, including daylight saving time; they must
not fall back to a fixed UTC-5 offset. Crypto and Polymarket timestamp validation
does not require conversion to New York time.

If both system timezone data and the package are missing, reinstall the declared
dependencies. This configuration error is not an invalid user timestamp. Restart
API and worker processes after updating their dependencies.

## Stored market-data freshness

Run `python service/server/worker.py` from the repository root as a separate
supervised process, using the same database and Redis configuration as the API.
Configure the supervisor to restart it after failures, including loss of its
Redis singleton lock. `/health` reports API liveness, not worker health.

`PRICE_MAX_AGE_SECONDS` defaults to 3600. A successful worker quote refresh stores
`positions.price_updated_at` alongside the price; failures leave both unchanged.
This timestamp measures successful retrieval, not the provider's publication
time. Existing rows remain undated after the additive database migration until
they are successfully refreshed. Deploy/restart both API and worker so the worker
starts writing timestamps. An older worker cannot populate this new field.

`GET /api/price` checks the stored timestamp even on memory/Redis cache hits. If a
stored price is stale, it attempts a live fetch only when
`ALLOW_SYNC_PRICE_FETCH_IN_API=true`; otherwise (or if that fetch fails), it returns
HTTP 503 with `detail.code=stale_price`, `available=false`, and `stale=true`.
No stored quote and no successful fallback retains the existing HTTP 404 response.
Successful responses include `price_updated_at`, `age_seconds`, and
`max_age_seconds`. A zero price is still a valid quote. The age limit applies to
all markets, including closed stock sessions; an old close is not advertised as
a fresh quote.

`MARKET_INTEL_MAX_AGE_SECONDS` defaults to 86400. Live market-intel endpoints
retain old snapshot content for diagnosis but mark expired, missing, invalid, or
future timestamps with `stale=true` and `available=false`. Collections can be
`available=true` and `stale=true` when only some sections are fresh; check each
section or overview `components` before using it. Stock history intentionally
remains accessible regardless of age. These checks run again at response time,
so response caching cannot reset the underlying data's age.

After deployment, check that `price_updated_at` and snapshot `created_at` advance
and monitor stale responses. If they stop, inspect worker logs for refresh errors,
provider failures, disabled tasks (`AI_TRADER_BACKGROUND_TASKS`), or singleton-lock
loss. The guards expose stale data; they do not restart a failed deployment or
guarantee the freshness of upstream provider data.
