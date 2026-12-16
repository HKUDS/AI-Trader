"""Regression coverage for stale stored quotes and market snapshots (#311)."""

import asyncio
import sys
import time
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
import data_freshness
import tasks
from data_freshness import freshness, market_payload_freshness
from routes_market import register_market_routes
from routes_shared import RouteContext
from routes_trading import register_trading_routes


def timestamp(age=0):
    return (datetime.now(timezone.utc) - timedelta(seconds=age)).isoformat().replace('+00:00', 'Z')


@pytest.fixture
def db(tmp_path):
    with patch.object(database, 'DATABASE_URL', ''), \
         patch.object(database, '_SQLITE_DB_PATH', str(tmp_path / 'test.db')):
        database.init_database()
        yield


def insert_price(updated_at, price=60000):
    conn = database.get_db_connection()
    try:
        conn.cursor().execute('''
            INSERT INTO positions (agent_id, symbol, market, side, quantity,
                                   entry_price, current_price, price_updated_at, opened_at)
            VALUES (1, 'BTC', 'crypto', 'long', 1, 50000, ?, ?, ?)
        ''', (price, updated_at, timestamp()))
        conn.commit()
    finally:
        conn.close()


@pytest.fixture
def quote_client(db):
    app, ctx = FastAPI(), RouteContext()
    register_trading_routes(app, ctx)
    with ExitStack() as stack:
        stack.enter_context(patch('routes_trading._get_agent_by_token', return_value={'id': 1}))
        stack.enter_context(patch('routes_trading.check_price_api_rate_limit', return_value=True))
        stack.enter_context(patch('routes_trading.attach_experiment_unread_notice', side_effect=lambda p, *a, **k: p))
        stack.enter_context(patch('routes_trading.allow_sync_price_fetch_in_api', return_value=False))
        stack.enter_context(patch('routes_trading.get_json', return_value=None))
        stack.enter_context(patch('routes_trading.set_json'))
        with TestClient(app) as client:
            client.headers['Authorization'] = 'Bearer test-token'
            yield client, ctx


def quote(client):
    return client.get('/api/price', params={'symbol': 'BTC', 'market': 'crypto'})


@pytest.mark.parametrize('updated_at', [None, '', 'broken', '2026-01-01T00:00:00', timestamp(75 * 86400), timestamp(-600)])
def test_stale_or_unverifiable_price_returns_503(quote_client, updated_at):
    insert_price(updated_at)
    response = quote(quote_client[0])
    assert response.status_code == 503
    assert response.json()['detail']['stale'] is True
    assert response.json()['detail']['available'] is False
    assert 'price' not in response.json()['detail']


@pytest.mark.parametrize('price', [60000, 0])
def test_fresh_price_is_available_including_zero(quote_client, price):
    insert_price(timestamp(10), price)
    response = quote(quote_client[0])
    assert response.status_code == 200
    assert response.json()['price'] == price
    assert response.json()['stale'] is False
    assert response.json()['price_updated_at']


def test_newest_refresh_beats_newest_position_and_missing_timestamp(quote_client):
    insert_price(timestamp(10), 60000)
    insert_price(timestamp(7200), 50000)
    insert_price(None, 40000)
    assert quote(quote_client[0]).json()['price'] == 60000


@pytest.mark.parametrize('source', ['redis', 'memory'])
def test_response_cache_cannot_make_old_price_fresh(quote_client, source):
    client, ctx = quote_client
    insert_price(timestamp(7200))
    old = {'price': 60000, 'price_updated_at': timestamp(7200), 'stale': False}
    ctx.price_quote_cache[('BTC', 'crypto', '', '')] = (time.time(), old)
    with patch('routes_trading.get_json', return_value=old if source == 'redis' else None):
        assert quote(client).status_code == 503


def test_legacy_redis_quote_without_timestamp_is_ignored(quote_client):
    insert_price(timestamp(), 70000)
    with patch('routes_trading.get_json', return_value={'price': 100}):
        assert quote(quote_client[0]).json()['price'] == 70000


@pytest.mark.parametrize('live_price', [70000, None])
def test_optional_live_fetch_replaces_stale_quote_or_fails_closed(quote_client, live_price):
    insert_price(timestamp(7200))
    with patch('routes_trading.allow_sync_price_fetch_in_api', return_value=True), \
         patch('price_fetcher.get_price_from_market', return_value=live_price) as fetch:
        response = quote(quote_client[0])
    fetch.assert_called_once()
    assert response.status_code == (200 if live_price is not None else 503)
    if live_price is not None:
        assert response.json()['price'] == live_price
        assert response.json()['stale'] is False


def test_missing_price_keeps_404(quote_client):
    assert quote(quote_client[0]).status_code == 404


def test_age_boundary_and_timezone_offsets():
    now = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
    assert not freshness('2026-12-16T12:00:00+01:00', 3600, now=now)['stale']
    assert freshness('2026-12-16T10:59:59Z', 3600, now=now)['stale']


@pytest.mark.parametrize('price', [61000, 0, None])
def test_worker_records_only_successful_refresh_time(db, price):
    old_timestamp = timestamp(7200)
    insert_price(old_timestamp)
    with patch('tasks.asyncio.sleep', new=AsyncMock(side_effect=[None, asyncio.CancelledError()])), \
         patch('tasks._backfill_polymarket_position_metadata'), \
         patch('tasks._update_trending_cache'), \
         patch('tasks._price_failure_retry_after', return_value=0), \
         patch('tasks._record_price_failure', return_value=60), \
         patch('tasks._clear_price_failure'), \
         patch('price_fetcher.get_price_from_market', return_value=price):
        with pytest.raises(asyncio.CancelledError):
            asyncio.run(tasks.update_position_prices())
    conn = database.get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT current_price, price_updated_at FROM positions')
        row = cursor.fetchone()
    finally:
        conn.close()
    if price is None:
        assert row['current_price'] == 60000
        assert row['price_updated_at'] == old_timestamp
    else:
        assert row['current_price'] == price
        assert not freshness(row['price_updated_at'], 60)['stale']


def test_existing_database_migration_does_not_relabel_old_prices(db):
    insert_price(None)
    conn = database.get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE legacy_positions AS
        SELECT id, agent_id, leader_id, symbol, market, token_id, outcome,
               side, quantity, entry_price, current_price, opened_at FROM positions''')
    cursor.execute('DROP TABLE positions')
    cursor.execute('ALTER TABLE legacy_positions RENAME TO positions')
    conn.commit()
    conn.close()
    database.init_database()
    database.init_database()  # Idempotent on existing and newly migrated schemas.
    conn = database.get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT current_price, price_updated_at FROM positions')
    row = cursor.fetchone()
    conn.close()
    assert row['current_price'] == 60000
    assert row['price_updated_at'] is None


def test_news_articles_keep_their_content_and_category_freshness():
    article = {'title': 'Test', 'time_published': '20261215T100000'}
    payload = {'categories': [
        {'category': 'crypto', 'available': True, 'created_at': timestamp(), 'items': [article]},
        {'category': 'macro', 'available': True, 'created_at': timestamp(75 * 86400), 'items': []},
    ]}
    result = market_payload_freshness(payload)
    assert result['available'] and result['stale']
    assert result['categories'][0]['available']
    assert result['categories'][0]['items'] == [article]
    assert not result['categories'][1]['available']
    assert payload['categories'][1]['available']  # Do not mutate cached data.


@pytest.mark.parametrize('age,expected_available', [(10, True), (75 * 86400, False)])
def test_overview_checks_components_not_just_newest_timestamp(age, expected_available):
    payload = {'available': True, 'last_updated_at': timestamp(), 'categories': [],
               'component_updated_at': {'macro_signals': timestamp(age), 'etf_flows': None}}
    result = market_payload_freshness(payload)
    assert result['available'] is expected_available
    assert result['stale']  # Missing ETF snapshot is visible even if macro is fresh.
    assert result['components']['macro_signals']['available'] is expected_available


@pytest.mark.parametrize('path,builder,payload', [
    ('macro-signals', 'get_macro_signals_payload', {'available': True, 'created_at': timestamp(75 * 86400)}),
    ('etf-flows', 'get_etf_flows_payload', {'available': True, 'created_at': None}),
    ('stocks/AAPL/latest', 'get_stock_analysis_latest_payload', {'available': True, 'created_at': 'broken'}),
    ('stocks/featured', 'get_featured_stock_analysis_payload', {'available': True, 'items': [
        {'available': True, 'symbol': 'AAPL', 'created_at': timestamp(75 * 86400)}]}),
    ('news', 'get_market_news_payload', {'available': True, 'categories': [
        {'available': True, 'category': 'crypto', 'created_at': timestamp(75 * 86400), 'items': []}]}),
    ('overview', 'get_market_intel_overview', {'available': True, 'categories': [],
        'component_updated_at': {'macro_signals': timestamp(75 * 86400)}}),
])
def test_live_market_endpoints_mark_stale_data_unavailable(path, builder, payload):
    app = FastAPI()
    register_market_routes(app, RouteContext())
    with patch('routes_market.get_short_cached_payload', return_value=None), \
         patch('routes_market.set_short_cached_payload', side_effect=lambda ctx, cache, key, value, ttl: value), \
         patch(f'routes_market.{builder}', return_value=payload):
        response = TestClient(app).get('/api/market-intel/' + path)
    assert response.status_code == 200
    assert response.json()['available'] is False
    assert response.json()['stale'] is True


def test_market_cache_hit_is_rechecked_as_time_advances():
    app = FastAPI()
    register_market_routes(app, RouteContext())
    created = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
    cached = {'available': True, 'created_at': created.isoformat(), 'verdict': 'neutral'}
    with patch('routes_market.get_short_cached_payload', return_value=cached), \
         patch.object(data_freshness, 'datetime', wraps=datetime) as clock:
        clock.now.return_value = created
        assert TestClient(app).get('/api/market-intel/macro-signals').json()['available']
        clock.now.return_value = created + timedelta(days=2)
        result = TestClient(app).get('/api/market-intel/macro-signals').json()
        assert not result['available'] and result['stale']
    assert cached['available']


def test_history_remains_available_for_old_snapshots():
    app = FastAPI()
    register_market_routes(app, RouteContext())
    cached = {'available': True, 'history': [{'created_at': timestamp(75 * 86400)}]}
    with patch('routes_market.get_short_cached_payload', return_value=cached):
        result = TestClient(app).get('/api/market-intel/stocks/AAPL/history').json()
    assert result == cached


@pytest.mark.parametrize('age', [10, 75 * 86400])
def test_database_macro_snapshot_reaches_api_and_overview_with_freshness(db, age):
    conn = database.get_db_connection()
    conn.cursor().execute('''
        INSERT INTO macro_signal_snapshots
        (snapshot_key, verdict, bullish_count, total_count, signals_json, meta_json, source_json, created_at)
        VALUES ('test', 'neutral', 1, 2, '[]', '{}', '{}', ?)
    ''', (timestamp(age),))
    conn.commit()
    conn.close()
    app = FastAPI()
    register_market_routes(app, RouteContext())
    with patch('routes_market.get_short_cached_payload', return_value=None), \
         patch('routes_market.set_short_cached_payload', side_effect=lambda ctx, cache, key, value, ttl: value), \
         patch('market_intel.get_json', return_value=None), \
         patch('market_intel.set_json'), \
         patch('market_intel.get_featured_stock_analysis_payload', return_value={'items': []}):
        client = TestClient(app)
        macro = client.get('/api/market-intel/macro-signals').json()
        overview = client.get('/api/market-intel/overview').json()
    assert macro['available'] is (age < 86400)
    assert macro['stale'] is (age > 86400)
    assert overview['available'] is (age < 86400)
    assert overview['components']['macro_signals']['available'] is (age < 86400)
    assert overview['stale']  # The other sections have no snapshots.
