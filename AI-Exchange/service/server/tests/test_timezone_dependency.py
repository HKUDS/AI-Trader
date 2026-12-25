"""Timezone data must work without a host tz database and respect US DST."""

import os
import subprocess
import sys
import textwrap
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfoNotFoundError

import pytest
from fastapi.testclient import TestClient
from packaging.requirements import Requirement

SERVER_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVER_DIR))

import database
from routes import create_app
from routes_shared import utc_now_iso_z, validate_executed_at


def run_without_system_tzdata(script):
    env = dict(os.environ, PYTHONTZPATH='', PYTHONPATH=str(SERVER_DIR))
    result = subprocess.run([sys.executable, '-c', textwrap.dedent(script)],
                            env=env, cwd=SERVER_DIR, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_tzdata_is_an_explicit_server_dependency():
    requirements = (SERVER_DIR.parent / 'requirements.txt').read_text().splitlines()
    packages = {Requirement(line).name for line in requirements if line.strip() and not line.startswith('#')}
    assert 'tzdata' in packages


def test_package_timezone_data_supports_imports_quotes_and_market_hours():
    run_without_system_tzdata('''
        from datetime import datetime, timedelta, timezone
        from unittest.mock import patch
        import zoneinfo
        assert not zoneinfo.TZPATH
        import tzdata
        import price_fetcher
        import market_intel
        import routes_shared
        from routes import create_app
        assert len(create_app().routes) > 0

        # Winter, summer, and the first trading days after each DST transition.
        for date, open_utc, close_utc, offset in [
            ('2026-01-15', '14:30', '21:00', -5),
            ('2026-07-15', '13:30', '20:00', -4),
            ('2026-03-09', '13:30', '20:00', -4),
            ('2026-11-02', '14:30', '21:00', -5),
        ]:
            opening = datetime.fromisoformat(f'{date}T{open_utc}:00+00:00')
            closing = datetime.fromisoformat(f'{date}T{close_utc}:00+00:00')
            for tz in (price_fetcher.ET_TZ, market_intel.US_EASTERN_TZ):
                assert opening.astimezone(tz).utcoffset() == timedelta(hours=offset)
                assert opening.astimezone(tz).hour == 9
            assert routes_shared.validate_executed_at(opening.isoformat(), 'us-stock')[0]
            assert not routes_shared.validate_executed_at((opening - timedelta(minutes=1)).isoformat(), 'us-stock')[0]
            assert not routes_shared.validate_executed_at(closing.isoformat(), 'us-stock')[0]
            with patch('routes_shared.datetime', wraps=datetime) as clock:
                clock.now.return_value = opening.astimezone(price_fetcher.ET_TZ)
                assert routes_shared.is_us_market_open()
                assert routes_shared.validate_executed_at('now', 'us-stock')[0]
                clock.now.return_value = closing.astimezone(price_fetcher.ET_TZ)
                assert not routes_shared.is_us_market_open()

            # Price selection must use the corresponding Eastern minute.
            candles = {'Time Series (1min)': {
                f'{date} 09:30:00': {'4. close': '100'},
                f'{date} 10:30:00': {'4. close': '200'},
            }}
            with patch.object(price_fetcher, 'ALPHA_VANTAGE_API_KEY', 'test'), \\
                 patch.object(price_fetcher, '_request_json_with_retry', return_value=candles):
                assert price_fetcher._get_us_stock_price('AAPL', opening.isoformat()) == 100
    ''')


def test_non_us_validation_works_even_if_all_timezone_data_is_missing():
    run_without_system_tzdata('''
        import importlib.abc
        import sys
        import zoneinfo
        class BlockTzdata(importlib.abc.MetaPathFinder):
            def find_spec(self, fullname, path=None, target=None):
                if fullname == 'tzdata' or fullname.startswith('tzdata.'):
                    raise ModuleNotFoundError(fullname)
        sys.meta_path.insert(0, BlockTzdata())
        zoneinfo.ZoneInfo.clear_cache()
        try:
            zoneinfo.ZoneInfo('America/New_York')
        except zoneinfo.ZoneInfoNotFoundError:
            pass
        else:
            raise AssertionError('test must have no timezone data')
        from routes_shared import validate_executed_at, is_market_open
        for market in ('crypto', 'binance', 'polymarket'):
            assert is_market_open(market)
            for stamp in ('now', '2026-07-15T13:30:00Z'):
                assert validate_executed_at(stamp, market) == (True, '')
        try:
            validate_executed_at('2026-07-15T13:30:00Z', 'us-stock')
        except zoneinfo.ZoneInfoNotFoundError:
            pass
        else:
            raise AssertionError('environment failure must not be blamed on the timestamp')
    ''')


@pytest.mark.parametrize('value', ['bad', '', None, 123, '2026-07-15T13:30:00'])
def test_bad_user_timestamps_still_return_validation_errors(value):
    assert validate_executed_at(value, 'crypto')[0] is False


@pytest.mark.parametrize('market,executed_at', [
    ('crypto', 'now'), ('crypto', '2026-07-15T13:30:00Z'), ('polymarket', 'now'),
])
def test_non_us_trade_does_not_convert_to_eastern(tmp_path, market, executed_at):
    with patch.object(database, 'DATABASE_URL', ''), \
         patch.object(database, '_SQLITE_DB_PATH', str(tmp_path / 'trades.db')):
        database.init_database()
        conn = database.get_db_connection()
        conn.cursor().execute('''
            INSERT INTO agents (name, token, points, cash, created_at, updated_at)
            VALUES ('timezone-test', 'timezone-token', 0, 100000, ?, ?)
        ''', (utc_now_iso_z(), utc_now_iso_z()))
        conn.commit()
        conn.close()
        client = TestClient(create_app())
        with patch('routes_signals.ZoneInfo', side_effect=ZoneInfoNotFoundError('test')), \
             patch('routes_shared.ZoneInfo', side_effect=ZoneInfoNotFoundError('test')), \
             patch('price_fetcher.get_price_from_market', return_value=0.5), \
             patch('price_fetcher._polymarket_resolve_reference', return_value={'token_id': '123', 'outcome': 'Yes'}), \
             patch('routes_signals.decorate_polymarket_item', side_effect=lambda item, **kwargs: item):
            response = client.post('/api/signals/realtime', headers={'Authorization': 'Bearer timezone-token'},
                json={'market': market, 'symbol': 'BTC' if market == 'crypto' else 'test-market',
                      'action': 'buy', 'quantity': 10, 'price': 0.5, 'content': 'Timezone test',
                      'executed_at': executed_at, 'token_id': '123', 'outcome': 'Yes'})
        assert response.status_code == 200, response.text
