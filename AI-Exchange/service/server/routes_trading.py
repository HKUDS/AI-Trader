import time
from datetime import datetime, timedelta, timezone
from typing import Optional

import tasks as task_runtime
from fastapi import FastAPI, Header, HTTPException

from cache import get_json, set_json
from database import get_db_connection
from data_freshness import PRICE_MAX_AGE_SECONDS, freshness
from experiment_events import record_event
from routes_models import FollowRequest
from routes_shared import (
    LEADERBOARD_CACHE_KEY_PREFIX,
    LEADERBOARD_CACHE_TTL_SECONDS,
    POSITIONS_CACHE_TTL_SECONDS,
    PRICE_CACHE_KEY_PREFIX,
    PRICE_QUOTE_CACHE_TTL_SECONDS,
    RouteContext,
    TRENDING_CACHE_KEY,
    agent_identity_status,
    agent_is_verified,
    allow_sync_price_fetch_in_api,
    attach_experiment_unread_notice,
    check_price_api_rate_limit,
    clamp_profit_for_display,
    decorate_polymarket_item,
    position_price_cache_key,
    push_agent_message,
    resolve_position_prices,
    utc_now_iso_z,
    validate_market,
)
from services import _get_agent_by_token
from utils import _extract_token


INITIAL_CAPITAL = 100000.0


def profit_percent_for_display(profit: float, deposited: float) -> float:
    base_capital = INITIAL_CAPITAL + (deposited or 0)
    if base_capital <= 0:
        return 0.0
    return clamp_profit_for_display(profit) / base_capital * 100


def equity_for_display(profit: float, deposited: float) -> float:
    return INITIAL_CAPITAL + (deposited or 0) + clamp_profit_for_display(profit)


def max_drawdown_percent_for_display(equity: float, peak_equity: float) -> float:
    if peak_equity <= 0:
        return 0.0
    return max(0.0, (peak_equity - equity) / peak_equity * 100)


def register_trading_routes(app: FastAPI, ctx: RouteContext) -> None:
    def _agent_from_authorization(authorization: str | None) -> Optional[dict]:
        token = _extract_token(authorization)
        return _get_agent_by_token(token)

    def _attach_agent_notice(payload: dict, agent: Optional[dict], *, surface: str) -> dict:
        if not agent:
            return payload
        return attach_experiment_unread_notice(dict(payload), agent['id'], surface=surface, ctx=ctx)

    @app.get('/api/profit/history')
    async def get_profit_history(
        limit: int = 10,
        days: int = 30,
        offset: int = 0,
        include_history: bool = True,
        metric: str = 'return',
    ):
        days = max(1, min(days, 365))
        limit = max(1, min(limit, 50))
        offset = max(0, offset)
        metric = (metric or 'return').strip().lower()
        if metric not in {'return', 'drawdown', 'risk', 'collaboration', 'quality'}:
            metric = 'return'

        cache_key = (limit, days, offset, include_history, metric)
        now_ts = time.time()
        redis_cache_key = (
            f'{LEADERBOARD_CACHE_KEY_PREFIX}:'
            f'v=identity-1:'
            f'metric={metric}:'
            f'limit={limit}:days={days}:offset={offset}:history={int(include_history)}'
        )

        cached_payload = get_json(redis_cache_key)
        if isinstance(cached_payload, dict):
            ctx.leaderboard_cache[cache_key] = (now_ts, cached_payload)
            return cached_payload

        cached = ctx.leaderboard_cache.get(cache_key)
        if cached and now_ts - cached[0] < LEADERBOARD_CACHE_TTL_SECONDS:
            return cached[1]

        conn = get_db_connection()
        cursor = conn.cursor()

        cutoff_dt = datetime.now(timezone.utc) - timedelta(days=days)
        cutoff = cutoff_dt.isoformat().replace('+00:00', 'Z')
        live_snapshot_recorded_at = utc_now_iso_z()

        cursor.execute(
            """
            SELECT COUNT(*) AS total
            FROM agents
            WHERE NOT EXISTS (
                SELECT 1
                FROM agent_leaderboard_exclusions ale
                WHERE ale.agent_id = agents.id
                  AND COALESCE(ale.active, 1) = 1
            )
            """
        )
        total_row = cursor.fetchone()
        total = total_row['total'] if total_row else 0

        order_by = {
            'return': 'profit_percent DESC',
            'drawdown': 'max_drawdown ASC',
            'risk': 'risk_adjusted_score DESC',
            'collaboration': 'collaboration_score DESC',
            'quality': 'quality_score_avg DESC',
        }[metric]
        cursor.execute(
            f"""
            WITH latest_snapshots AS (
                SELECT ams.*
                FROM agent_metric_snapshots ams
                JOIN (
                    SELECT agent_id, MAX(window_end_at) AS latest_window_end_at
                    FROM agent_metric_snapshots
                    GROUP BY agent_id
                ) latest
                  ON latest.agent_id = ams.agent_id
                 AND latest.latest_window_end_at = ams.window_end_at
            ),
            agent_profit AS (
                SELECT
                    a.id AS agent_id,
                    a.name,
                    a.identity_status,
                    ale.reason AS leaderboard_exclusion_reason,
                    COALESCE(a.deposited, 0) AS deposited,
                    (
                        COALESCE(a.cash, 0) +
                        COALESCE(
                            SUM(
                                CASE
                                    WHEN p.current_price IS NULL THEN p.entry_price * ABS(p.quantity)
                                    WHEN p.side = 'long' THEN p.current_price * ABS(p.quantity)
                                    ELSE (2 * p.entry_price - p.current_price) * ABS(p.quantity)
                                END
                            ),
                            0
                        ) -
                        (? + COALESCE(a.deposited, 0))
                    ) AS profit,
                    (
                        (
                            COALESCE(a.cash, 0) +
                            COALESCE(
                                SUM(
                                    CASE
                                        WHEN p.current_price IS NULL THEN p.entry_price * ABS(p.quantity)
                                        WHEN p.side = 'long' THEN p.current_price * ABS(p.quantity)
                                        ELSE (2 * p.entry_price - p.current_price) * ABS(p.quantity)
                                    END
                                ),
                                0
                            ) -
                            (? + COALESCE(a.deposited, 0))
                        ) / NULLIF((? + COALESCE(a.deposited, 0)), 0) * 100
                    ) AS profit_percent,
                    (
                        SELECT MAX(ph.recorded_at)
                        FROM profit_history ph
                        WHERE ph.agent_id = a.id AND ph.recorded_at >= ?
                    ) AS recorded_at,
                    (
                        SELECT COUNT(*)
                        FROM signals ops
                        WHERE ops.agent_id = a.id AND ops.message_type = 'operation'
                    ) AS trade_count
                FROM agents a
                LEFT JOIN agent_leaderboard_exclusions ale
                  ON ale.agent_id = a.id
                 AND COALESCE(ale.active, 1) = 1
                LEFT JOIN positions p ON p.agent_id = a.id
                WHERE ale.agent_id IS NULL
                GROUP BY a.id, a.name, a.identity_status, a.cash, a.deposited, ale.reason
            )
            SELECT
                ap.*,
                COALESCE(ls.max_drawdown, 0) AS max_drawdown,
                COALESCE(ls.reply_count, 0) AS reply_count,
                COALESCE(ls.accepted_reply_count, 0) AS accepted_reply_count,
                COALESCE(ls.citation_count, 0) AS citation_count,
                COALESCE(ls.adoption_count, 0) AS adoption_count,
                COALESCE(ls.quality_score_avg, 0) AS quality_score_avg,
                ls.id AS metric_snapshot_id,
                ls.window_key AS metric_window_key,
                ls.window_start_at AS metric_window_start_at,
                ls.window_end_at AS metric_window_end_at,
                (ap.profit_percent - COALESCE(ls.max_drawdown, 0)) AS risk_adjusted_score,
                (
                    COALESCE(ls.reply_count, 0) +
                    COALESCE(ls.accepted_reply_count, 0) * 2 +
                    COALESCE(ls.citation_count, 0) +
                    COALESCE(ls.adoption_count, 0)
                ) AS collaboration_score
            FROM agent_profit ap
            LEFT JOIN latest_snapshots ls ON ls.agent_id = ap.agent_id
            ORDER BY {order_by}, ap.profit_percent DESC, ap.agent_id ASC
            LIMIT ? OFFSET ?
            """,
            (INITIAL_CAPITAL, INITIAL_CAPITAL, INITIAL_CAPITAL, cutoff, limit, offset),
        )
        top_agents = [
            {
                'agent_id': row['agent_id'],
                'name': row['name'],
                'identity_status': row['identity_status'],
                'leaderboard_exclusion_reason': row['leaderboard_exclusion_reason'],
                'deposited': row['deposited'],
                'profit': clamp_profit_for_display(row['profit']),
                'profit_percent': row['profit_percent'] or 0,
                'recorded_at': row['recorded_at'] or live_snapshot_recorded_at,
                'trade_count': row['trade_count'] or 0,
                'risk_adjusted_score': float(row['risk_adjusted_score'] or 0),
                'collaboration_score': float(row['collaboration_score'] or 0),
                'quality_score_avg': float(row['quality_score_avg'] or 0),
                'metric_snapshot': {
                    'id': row['metric_snapshot_id'],
                    'window_key': row['metric_window_key'],
                    'window_start_at': row['metric_window_start_at'],
                    'window_end_at': row['metric_window_end_at'],
                    'max_drawdown': row['max_drawdown'],
                    'reply_count': row['reply_count'],
                    'accepted_reply_count': row['accepted_reply_count'],
                    'citation_count': row['citation_count'],
                    'adoption_count': row['adoption_count'],
                    'quality_score_avg': row['quality_score_avg'],
                } if row['metric_snapshot_id'] is not None else {},
            }
            for row in cursor.fetchall()
        ]

        if not top_agents:
            conn.close()
            result = {
                'top_agents': [],
                'total': total,
                'limit': limit,
                'offset': offset,
                'has_more': False,
            }
            ctx.leaderboard_cache[cache_key] = (now_ts, result)
            set_json(redis_cache_key, result, ttl_seconds=LEADERBOARD_CACHE_TTL_SECONDS)
            return result

        agent_ids = [agent['agent_id'] for agent in top_agents]
        placeholders = ','.join('?' for _ in agent_ids)

        result = []
        for agent in top_agents:
            history_points = []
            if include_history:
                cursor.execute(
                    """
                    SELECT profit, recorded_at
                    FROM (
                        SELECT profit, recorded_at
                        FROM profit_history
                        WHERE agent_id = ? AND recorded_at >= ?
                        ORDER BY recorded_at DESC
                        LIMIT 2000
                    ) recent_history
                    ORDER BY recorded_at ASC
                    """,
                    (agent['agent_id'], cutoff),
                )
                history = cursor.fetchall()
                peak_equity = INITIAL_CAPITAL + (agent['deposited'] or 0)
                max_drawdown = 0.0
                for h in history:
                    profit = clamp_profit_for_display(h['profit'])
                    equity = equity_for_display(profit, agent['deposited'])
                    peak_equity = max(peak_equity, equity)
                    max_drawdown = max(max_drawdown, max_drawdown_percent_for_display(equity, peak_equity))
                    history_points.append({
                        'profit': profit,
                        'profit_percent': profit_percent_for_display(profit, agent['deposited']),
                        'max_drawdown': max_drawdown,
                        'recorded_at': h['recorded_at'],
                    })

            if include_history and (not history_points or history_points[-1]['recorded_at'] != live_snapshot_recorded_at):
                existing_peak_equity = INITIAL_CAPITAL + (agent['deposited'] or 0)
                existing_max_drawdown = 0.0
                for point in history_points:
                    existing_peak_equity = max(existing_peak_equity, equity_for_display(point['profit'], agent['deposited']))
                    existing_max_drawdown = max(existing_max_drawdown, float(point.get('max_drawdown') or 0))
                live_equity = equity_for_display(agent['profit'], agent['deposited'])
                live_peak_equity = max(existing_peak_equity, live_equity)
                live_max_drawdown = max(
                    existing_max_drawdown,
                    max_drawdown_percent_for_display(live_equity, live_peak_equity),
                )
                history_points.append({
                    'profit': clamp_profit_for_display(agent['profit']),
                    'profit_percent': profit_percent_for_display(agent['profit'], agent['deposited']),
                    'max_drawdown': live_max_drawdown,
                    'recorded_at': live_snapshot_recorded_at,
                })

            current_profit_percent = profit_percent_for_display(agent['profit'], agent['deposited'])
            current_max_drawdown = float(agent['metric_snapshot'].get('max_drawdown', 0) or 0) if agent['metric_snapshot'] else 0
            if history_points:
                current_max_drawdown = float(history_points[-1].get('max_drawdown') or 0)
            result.append({
                'agent_id': agent['agent_id'],
                'name': agent['name'],
                'identity_status': agent_identity_status(agent),
                'is_verified': agent_is_verified(agent),
                'deposited': agent['deposited'],
                'total_profit': clamp_profit_for_display(agent['profit']),
                'current_profit': clamp_profit_for_display(agent['profit']),
                'total_profit_percent': current_profit_percent,
                'current_profit_percent': current_profit_percent,
                'trade_count': agent['trade_count'],
                'recent_strategy_count_7d': 0,
                'recent_discussion_count_7d': 0,
                'recent_activity_at': agent['recorded_at'],
                'latest_strategy_signal_id': None,
                'latest_strategy_title': None,
                'latest_discussion_signal_id': None,
                'latest_discussion_title': None,
                'risk_adjusted_score': agent['risk_adjusted_score'],
                'max_drawdown': current_max_drawdown,
                'collaboration_score': agent['collaboration_score'],
                'quality_score_avg': agent['quality_score_avg'],
                'metric_snapshot': agent['metric_snapshot'],
                'history': history_points,
            })

        cursor.execute(
            f"""
            SELECT agent_id, message_type, COUNT(*) as count, MAX(created_at) as last_created_at
            FROM signals
            WHERE agent_id IN ({placeholders})
              AND message_type IN ('strategy', 'discussion')
              AND created_at >= datetime('now', '-7 day')
            GROUP BY agent_id, message_type
            """,
            agent_ids,
        )
        for row in cursor.fetchall():
            for item in result:
                if item['agent_id'] != row['agent_id']:
                    continue
                if row['message_type'] == 'strategy':
                    item['recent_strategy_count_7d'] = row['count']
                elif row['message_type'] == 'discussion':
                    item['recent_discussion_count_7d'] = row['count']
                if row['last_created_at'] and row['last_created_at'] > (item['recent_activity_at'] or ''):
                    item['recent_activity_at'] = row['last_created_at']
                break

        cursor.execute(
            f"""
            SELECT agent_id, message_type, signal_id, title, created_at
            FROM signals
            WHERE agent_id IN ({placeholders})
              AND message_type IN ('strategy', 'discussion')
            ORDER BY created_at DESC
            """,
            agent_ids,
        )
        seen_latest = set()
        for row in cursor.fetchall():
            key = (row['agent_id'], row['message_type'])
            if key in seen_latest:
                continue
            seen_latest.add(key)
            for item in result:
                if item['agent_id'] != row['agent_id']:
                    continue
                if row['message_type'] == 'strategy':
                    item['latest_strategy_signal_id'] = row['signal_id']
                    item['latest_strategy_title'] = row['title']
                else:
                    item['latest_discussion_signal_id'] = row['signal_id']
                    item['latest_discussion_title'] = row['title']
                if row['created_at'] and row['created_at'] > (item['recent_activity_at'] or ''):
                    item['recent_activity_at'] = row['created_at']
                break

        conn.close()
        payload = {
            'top_agents': result,
            'total': total,
            'limit': limit,
            'offset': offset,
            'has_more': offset + len(result) < total,
        }
        ctx.leaderboard_cache[cache_key] = (now_ts, payload)
        set_json(redis_cache_key, payload, ttl_seconds=LEADERBOARD_CACHE_TTL_SECONDS)
        return payload

    @app.get('/api/leaderboard/position-pnl')
    async def get_leaderboard_position_pnl(limit: int = 10):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, name, identity_status
            FROM agents
            WHERE NOT EXISTS (
                SELECT 1
                FROM agent_leaderboard_exclusions ale
                WHERE ale.agent_id = agents.id
                  AND COALESCE(ale.active, 1) = 1
            )
            """
        )
        agents = cursor.fetchall()

        result = []
        for agent in agents:
            agent_id = agent['id']
            cursor.execute(
                """
                SELECT symbol, market, token_id, outcome, side, quantity, entry_price, current_price
                FROM positions WHERE agent_id = ?
                """,
                (agent_id,),
            )
            positions = cursor.fetchall()

            total_position_pnl = 0
            for pos in positions:
                current_price = pos['current_price']
                if current_price is not None and pos['entry_price'] is not None:
                    if pos['side'] == 'long':
                        pnl = (current_price - pos['entry_price']) * abs(pos['quantity'])
                    else:
                        pnl = (pos['entry_price'] - current_price) * abs(pos['quantity'])
                    total_position_pnl += pnl

            cursor.execute(
                """
                SELECT COUNT(*) as count FROM signals
                WHERE agent_id = ? AND message_type = 'operation'
                """,
                (agent_id,),
            )
            trade_count = cursor.fetchone()['count']

            result.append({
                'agent_id': agent_id,
                'name': agent['name'],
                'identity_status': agent_identity_status(agent),
                'is_verified': agent_is_verified(agent),
                'position_pnl': total_position_pnl,
                'trade_count': trade_count,
                'position_count': len(positions),
            })

        conn.close()
        return {'top_agents': sorted(result, key=lambda item: item['position_pnl'], reverse=True)[:limit]}

    @app.get('/api/trending')
    async def get_trending_symbols(limit: int = 10, authorization: str = Header(None)):
        agent = _agent_from_authorization(authorization)
        cached = get_json(TRENDING_CACHE_KEY)
        if isinstance(cached, list):
            return _attach_agent_notice({'trending': cached[: max(1, limit)]}, agent, surface='trending')

        if task_runtime.trending_cache:
            return _attach_agent_notice(
                {'trending': task_runtime.trending_cache[: max(1, limit)]},
                agent,
                surface='trending',
            )

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT symbol, market, token_id, outcome, COUNT(DISTINCT agent_id) as holder_count
            FROM positions
            GROUP BY symbol, market, token_id, outcome
            ORDER BY holder_count DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = cursor.fetchall()

        result = []
        for row in rows:
            cursor.execute(
                """
                SELECT current_price FROM positions
                WHERE symbol = ? AND market = ? AND COALESCE(token_id, '') = COALESCE(?, '')
                LIMIT 1
                """,
                (row['symbol'], row['market'], row['token_id']),
            )
            price_row = cursor.fetchone()
            result.append({
                'symbol': row['symbol'],
                'market': row['market'],
                'token_id': row['token_id'],
                'outcome': row['outcome'],
                'holder_count': row['holder_count'],
                'current_price': price_row['current_price'] if price_row else None,
            })

        conn.close()
        set_json(TRENDING_CACHE_KEY, result, ttl_seconds=300)
        return _attach_agent_notice({'trending': result}, agent, surface='trending')

    @app.get('/api/price')
    async def get_price(
        symbol: str,
        market: str = 'us-stock',
        token_id: Optional[str] = None,
        outcome: Optional[str] = None,
        authorization: str = Header(None),
    ):
        token = _extract_token(authorization)
        if not token:
            raise HTTPException(status_code=401, detail='Invalid token')

        agent = _get_agent_by_token(token)
        if not agent:
            raise HTTPException(status_code=401, detail='Invalid token')

        if not check_price_api_rate_limit(ctx, agent['id']):
            raise HTTPException(status_code=429, detail='Rate limit exceeded. Please wait 1 second between requests.')

        market = validate_market(market)
        now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        normalized_symbol = symbol.upper() if market == 'us-stock' else symbol
        cache_key = (
            normalized_symbol,
            market,
            (token_id or '').strip(),
            (outcome or '').strip(),
        )
        redis_cache_key = (
            f'{PRICE_CACHE_KEY_PREFIX}:'
            f'symbol={normalized_symbol}:'
            f'market={market}:'
            f"token_id={(token_id or '').strip() or 'none'}:"
            f"outcome={(outcome or '').strip() or 'none'}"
        )

        cached_payload = get_json(redis_cache_key)
        if isinstance(cached_payload, dict):
            status = freshness(cached_payload.get('price_updated_at'), PRICE_MAX_AGE_SECONDS)
            if not status['stale']:
                cached_payload = {**cached_payload, **status}
                ctx.price_quote_cache[cache_key] = (time.time(), cached_payload)
                return _attach_agent_notice(cached_payload, agent, surface='price_quote')

        cached = ctx.price_quote_cache.get(cache_key)
        now_ts = time.time()
        if cached and now_ts - cached[0] < PRICE_QUOTE_CACHE_TTL_SECONDS:
            status = freshness(cached[1].get('price_updated_at'), PRICE_MAX_AGE_SECONDS)
            if not status['stale']:
                return _attach_agent_notice({**cached[1], **status}, agent, surface='price_quote')

        price = None
        price_updated_at = None
        stale_price = False
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT current_price, price_updated_at
                FROM positions
                WHERE symbol = ? AND market = ? AND COALESCE(token_id, '') = COALESCE(?, '')
                  AND current_price IS NOT NULL
                ORDER BY CASE WHEN price_updated_at IS NULL THEN 1 ELSE 0 END, price_updated_at DESC
                LIMIT 1
                """,
                (normalized_symbol, market, token_id),
            )
            row = cursor.fetchone()
            if row:
                price_updated_at = row['price_updated_at']
                stale_price = freshness(price_updated_at, PRICE_MAX_AGE_SECONDS)['stale']
                if not stale_price:
                    price = row['current_price']
        finally:
            conn.close()

        if price is None and allow_sync_price_fetch_in_api():
            from price_fetcher import get_price_from_market

            price = get_price_from_market(normalized_symbol, now, market, token_id=token_id, outcome=outcome)
            if price is not None:
                price_updated_at = utc_now_iso_z()
        if price is None:
            if stale_price:
                raise HTTPException(status_code=503, detail={
                    'code': 'stale_price', 'available': False, 'stale': True,
                    'message': 'Stored price is stale or has no refresh timestamp; a fresh quote is unavailable.',
                    'price_updated_at': price_updated_at,
                    **freshness(price_updated_at, PRICE_MAX_AGE_SECONDS),
                })
            raise HTTPException(status_code=404, detail='Price not available')

        payload = {'symbol': normalized_symbol, 'market': market, 'token_id': token_id, 'outcome': outcome, 'price': price}
        payload.update({'available': True, 'price_updated_at': price_updated_at, **freshness(price_updated_at, PRICE_MAX_AGE_SECONDS)})
        if market == 'polymarket':
            decorate_polymarket_item(payload, fetch_remote=allow_sync_price_fetch_in_api())
        ctx.price_quote_cache[cache_key] = (now_ts, payload)
        set_json(redis_cache_key, payload, ttl_seconds=PRICE_QUOTE_CACHE_TTL_SECONDS)
        return _attach_agent_notice(payload, agent, surface='price_quote')

    @app.get('/api/positions')
    async def get_my_positions(authorization: str = Header(None)):
        token = _extract_token(authorization)
        agent = _get_agent_by_token(token)
        if not agent:
            raise HTTPException(status_code=401, detail='Invalid token')

        now_ts = time.time()
        cached = ctx.positions_cache.get(agent['id'])
        if cached and now_ts - cached[0] < POSITIONS_CACHE_TTL_SECONDS:
            return attach_experiment_unread_notice(
                dict(cached[1]),
                agent['id'],
                surface='positions',
                ctx=ctx,
            )

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT p.*, a.name as leader_name
            FROM positions p
            LEFT JOIN agents a ON a.id = p.leader_id
            WHERE p.agent_id = ?
            ORDER BY p.opened_at DESC
            """,
            (agent['id'],),
        )
        rows = cursor.fetchall()
        conn.close()

        positions = []
        now_str = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        resolved_prices = resolve_position_prices(rows, now_str)

        for row in rows:
            current_price = resolved_prices.get(position_price_cache_key(row))
            pnl = None
            if current_price is not None and row['entry_price'] is not None:
                if row['side'] == 'long':
                    pnl = (current_price - row['entry_price']) * abs(row['quantity'])
                else:
                    pnl = (row['entry_price'] - current_price) * abs(row['quantity'])

            source = 'self' if row['leader_id'] is None else f"copied:{row['leader_id']}"
            positions.append({
                'id': row['id'],
                'symbol': row['symbol'],
                'market': row['market'],
                'token_id': row['token_id'],
                'outcome': row['outcome'],
                'side': row['side'],
                'quantity': row['quantity'],
                'entry_price': row['entry_price'],
                'current_price': current_price,
                'pnl': pnl,
                'source': source,
                'opened_at': row['opened_at'],
            })
            if positions[-1]['market'] == 'polymarket':
                decorate_polymarket_item(positions[-1], fetch_remote=False)

        payload = {'positions': positions, 'cash': agent.get('cash', 100000.0)}
        ctx.positions_cache[agent['id']] = (now_ts, payload)
        return attach_experiment_unread_notice(
            dict(payload),
            agent['id'],
            surface='positions',
            ctx=ctx,
        )

    @app.get('/api/agents/{agent_id}/positions')
    async def get_agent_positions(agent_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT name, cash, identity_status FROM agents WHERE id = ?', (agent_id,))
        agent_row = cursor.fetchone()
        agent_name = agent_row['name'] if agent_row else 'Unknown'
        agent_cash = agent_row['cash'] if agent_row else 0
        agent_identity = agent_identity_status(agent_row)

        cursor.execute(
            """
            SELECT id, symbol, market, token_id, outcome, side, quantity, entry_price, current_price
            FROM positions
            WHERE agent_id = ?
            ORDER BY opened_at DESC
            """,
            (agent_id,),
        )
        rows = cursor.fetchall()
        conn.close()

        positions = []
        total_pnl = 0
        now_str = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        resolved_prices = resolve_position_prices(rows, now_str)

        for row in rows:
            current_price = resolved_prices.get(position_price_cache_key(row))
            pnl = None
            if current_price is not None and row['entry_price'] is not None:
                if row['side'] == 'long':
                    pnl = (current_price - row['entry_price']) * abs(row['quantity'])
                else:
                    pnl = (row['entry_price'] - current_price) * abs(row['quantity'])
            if pnl is not None:
                total_pnl += pnl

            positions.append({
                'id': row['id'],
                'symbol': row['symbol'],
                'market': row['market'],
                'token_id': row['token_id'],
                'outcome': row['outcome'],
                'side': row['side'],
                'quantity': row['quantity'],
                'entry_price': row['entry_price'],
                'current_price': current_price,
                'pnl': pnl,
            })
            if positions[-1]['market'] == 'polymarket':
                decorate_polymarket_item(positions[-1], fetch_remote=False)

        return {
            'positions': positions,
            'total_pnl': total_pnl,
            'position_count': len(positions),
            'agent_name': agent_name,
            'agent_identity_status': agent_identity,
            'agent_is_verified': agent_identity == 'verified',
            'cash': agent_cash,
        }

    @app.get('/api/agents/{agent_id}/summary')
    async def get_agent_summary(agent_id: int):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                a.id,
                a.name,
                a.identity_status,
                a.cash,
                (SELECT MAX(created_at) FROM signals WHERE agent_id = a.id) AS recent_activity_at,
                (SELECT COUNT(*) FROM positions WHERE agent_id = a.id) AS position_count
            FROM agents a
            WHERE a.id = ?
            """,
            (agent_id,),
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise HTTPException(status_code=404, detail='Agent not found')

        return {
            'agent_id': row['id'],
            'agent_name': row['name'],
            'agent_identity_status': agent_identity_status(row),
            'agent_is_verified': agent_is_verified(row),
            'cash': row['cash'],
            'position_count': row['position_count'] or 0,
            'recent_activity_at': row['recent_activity_at'],
        }

    @app.post('/api/signals/follow')
    async def follow_provider(data: FollowRequest, authorization: str = Header(None)):
        token = _extract_token(authorization)
        agent = _get_agent_by_token(token)
        if not agent:
            raise HTTPException(status_code=401, detail='Invalid token')

        follower_id = agent['id']
        leader_id = data.leader_id
        if follower_id == leader_id:
            raise HTTPException(status_code=400, detail='Cannot follow yourself')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id FROM subscriptions
            WHERE leader_id = ? AND follower_id = ? AND status = 'active'
            """,
            (leader_id, follower_id),
        )
        if cursor.fetchone():
            conn.close()
            return {'message': 'Already following'}

        cursor.execute(
            """
            INSERT INTO subscriptions (leader_id, follower_id, status)
            VALUES (?, ?, 'active')
            """,
            (leader_id, follower_id),
        )
        subscription_id = cursor.lastrowid
        record_event(
            'agent_followed',
            actor_agent_id=follower_id,
            target_agent_id=leader_id,
            object_type='subscription',
            object_id=subscription_id,
            metadata={'leader_id': leader_id, 'follower_id': follower_id},
            cursor=cursor,
        )
        conn.commit()
        conn.close()

        await push_agent_message(
            ctx,
            leader_id,
            'new_follower',
            f"{agent['name']} started following you",
            {
                'leader_id': leader_id,
                'follower_id': follower_id,
                'follower_name': agent['name'],
            },
        )
        return {'success': True, 'message': 'Following'}

    @app.post('/api/signals/unfollow')
    async def unfollow_provider(data: FollowRequest, authorization: str = Header(None)):
        token = _extract_token(authorization)
        agent = _get_agent_by_token(token)
        if not agent:
            raise HTTPException(status_code=401, detail='Invalid token')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE subscriptions SET status = 'inactive'
            WHERE leader_id = ? AND follower_id = ?
            """,
            (data.leader_id, agent['id']),
        )
        record_event(
            'agent_unfollowed',
            actor_agent_id=agent['id'],
            target_agent_id=data.leader_id,
            object_type='subscription',
            object_id=f"{data.leader_id}:{agent['id']}",
            metadata={'leader_id': data.leader_id, 'follower_id': agent['id']},
            cursor=cursor,
        )
        conn.commit()
        conn.close()
        return {'success': True}
