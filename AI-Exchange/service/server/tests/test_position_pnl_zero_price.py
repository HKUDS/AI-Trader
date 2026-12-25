import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient


SERVER_DIR = Path(__file__).resolve().parents[1]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

import database
from routes import create_app
from routes_shared import utc_now_iso_z


class ZeroPricePnlTests(unittest.TestCase):
    """Regression: a valid current_price of 0.0 must not be treated as 'no price'.

    Polymarket outcome tokens resolve to exactly 0.0 when the outcome loses.
    The PnL endpoints previously guarded with `if current_price and ...`, so a
    0.0 price was falsy and the position's mark-to-market loss was silently
    dropped, overstating position PnL and leaderboard rank. The authoritative
    leaderboard SQL distinguishes NULL from 0.0, so the Python endpoints must too.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        for name, value in [('DATABASE_URL', ''), ('_SQLITE_DB_PATH', os.path.join(self.tmp.name, 'test.db'))]:
            patcher = patch.object(database, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        for target, value in [('routes_shared.allow_sync_price_fetch_in_api', False),
                              ('routes_signals.get_json', None)]:
            patcher = patch(target, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch('routes_signals.set_json')
        patcher.start()
        self.addCleanup(patcher.stop)
        database.init_database()
        self.client = TestClient(create_app())

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _create_agent(self, name: str, cash: float = 100000.0) -> int:
        now = utc_now_iso_z()
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO agents (name, token, points, cash, created_at, updated_at)
            VALUES (?, ?, 0, ?, ?, ?)
            """,
            (name, f"token-{name}", cash, now, now),
        )
        agent_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return agent_id

    def _insert_position(self, agent_id, *, entry_price, current_price, quantity, side="long"):
        now = utc_now_iso_z()
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO positions
            (agent_id, symbol, market, token_id, outcome, side, quantity, entry_price, current_price, opened_at)
            VALUES (?, 'WINYES', 'polymarket', 'tok-1', 'Yes', ?, ?, ?, ?, ?)
            """,
            (agent_id, side, quantity, entry_price, current_price, now),
        )
        conn.commit()
        conn.close()

    def test_zero_current_price_loss_is_counted(self):
        # Long 100 tokens bought at 0.60; outcome lost so the token now trades at 0.0.
        # Expected PnL = (0.0 - 0.60) * 100 = -60.0 (a full loss), not 0.
        agent_id = self._create_agent("loser")
        self._insert_position(agent_id, entry_price=0.60, current_price=0.0, quantity=100)

        resp = self.client.get("/api/leaderboard/position-pnl")
        self.assertEqual(resp.status_code, 200)
        rows = {r["agent_id"]: r for r in resp.json()["top_agents"]}
        self.assertAlmostEqual(rows[agent_id]["position_pnl"], -60.0, places=6)

        resp = self.client.get(f"/api/agents/{agent_id}/positions")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertAlmostEqual(body["total_pnl"], -60.0, places=6)
        self.assertAlmostEqual(body["positions"][0]["pnl"], -60.0, places=6)

    def _assert_all_endpoints(self, *, side, entry_price, current_price, expected):
        agent_id = self._create_agent('pnl-agent')
        self._insert_position(agent_id, entry_price=entry_price, current_price=current_price,
                              quantity=-100 if side == 'short' else 100, side=side)
        conn = database.get_db_connection()
        conn.cursor().execute('''
            INSERT INTO signals (signal_id, agent_id, message_type, market, symbol, timestamp, created_at)
            VALUES (1, ?, 'operation', 'polymarket', 'WINYES', 1, ?)
        ''', (agent_id, utc_now_iso_z()))
        conn.commit()
        conn.close()

        mine = self.client.get('/api/positions', headers={'Authorization': 'Bearer token-pnl-agent'})
        public = self.client.get(f'/api/agents/{agent_id}/positions')
        grouped = self.client.get('/api/signals/grouped')
        leaderboard = self.client.get('/api/leaderboard/position-pnl')
        for response in (mine, public, grouped, leaderboard):
            self.assertEqual(response.status_code, 200, response.text)
        for row in (mine.json()['positions'][0], public.json()['positions'][0],
                    grouped.json()['agents'][0]['positions'][0]):
            if expected is None:
                self.assertIsNone(row['pnl'])
            else:
                self.assertAlmostEqual(row['pnl'], expected)
        total = 0 if expected is None else expected
        self.assertAlmostEqual(public.json()['total_pnl'], total)
        self.assertAlmostEqual(grouped.json()['agents'][0]['position_pnl'], total)
        self.assertAlmostEqual(leaderboard.json()['top_agents'][0]['position_pnl'], total)

    def test_zero_price_long_loss_across_all_endpoints(self):
        self._assert_all_endpoints(side='long', entry_price=0.6, current_price=0, expected=-60)

    def test_zero_price_short_profit_across_all_endpoints(self):
        self._assert_all_endpoints(side='short', entry_price=0.6, current_price=0, expected=60)

    def test_zero_entry_price_is_not_missing(self):
        self._assert_all_endpoints(side='long', entry_price=0, current_price=0.6, expected=60)

    def test_missing_price_remains_unknown(self):
        self._assert_all_endpoints(side='long', entry_price=0.6, current_price=None, expected=None)

    def test_break_even_is_explicit_zero(self):
        self._assert_all_endpoints(side='long', entry_price=0.6, current_price=0.6, expected=0)


if __name__ == "__main__":
    unittest.main()
