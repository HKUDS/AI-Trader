"""Freshness of stored market data, independent of response-cache age."""

import os
from datetime import datetime, timezone


PRICE_MAX_AGE_SECONDS = max(1, int(os.getenv('PRICE_MAX_AGE_SECONDS', '3600')))
MARKET_INTEL_MAX_AGE_SECONDS = max(1, int(os.getenv('MARKET_INTEL_MAX_AGE_SECONDS', '86400')))


def freshness(timestamp, max_age_seconds, *, now=None) -> dict:
    now = now or datetime.now(timezone.utc)
    age = None
    try:
        observed = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        if observed.tzinfo is not None:
            age = (now - observed).total_seconds()
    except (AttributeError, TypeError, ValueError):
        pass
    return {
        'stale': age is None or age < 0 or age > max_age_seconds,
        'age_seconds': age,
        'max_age_seconds': max_age_seconds,
    }


def market_payload_freshness(payload: dict, *, now=None) -> dict:
    """Decorate a live snapshot at response time, including cached responses.

    Keep old content for diagnosis, but mark it unavailable. Aggregates expose
    partial staleness so a fresh section cannot hide an old one.
    """
    now = now or datetime.now(timezone.utc)
    result = dict(payload)
    children = []
    # News articles inherit their category snapshot's freshness; their own
    # publication dates describe the news, not the last successful refresh.
    child_keys = ('categories',) if 'category' in result else ('categories', 'items')
    for key in child_keys:
        if key in result:
            result[key] = [market_payload_freshness(item, now=now) for item in result[key]]
            children.extend(result[key])
    if 'component_updated_at' in result:
        result['components'] = {
            name: market_payload_freshness({'created_at': timestamp, 'available': timestamp is not None}, now=now)
            for name, timestamp in result['component_updated_at'].items()
        }
        children.extend(result['components'].values())
    if any(key in result for key in child_keys) or 'component_updated_at' in result:
        result['available'] = any(child.get('available') for child in children)
        result['stale'] = not children or any(child['stale'] for child in children)
        result['max_age_seconds'] = MARKET_INTEL_MAX_AGE_SECONDS
    else:
        result.update(freshness(result.get('created_at'), MARKET_INTEL_MAX_AGE_SECONDS, now=now))
        result['available'] = bool(result.get('available', True)) and not result['stale']
    return result
