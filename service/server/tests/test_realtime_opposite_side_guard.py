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


class RealtimeOppositeSideGuardTests(unittest.TestCase):
    """A trade must never open a second positions row for the same symbol."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        for name, value in [('DATABASE_URL', ''), ('_SQLITE_DB_PATH', os.path.join(self.tmp.name, 'test.db'))]:
            patcher = patch.object(database, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        database.init_database()
        self.agent_id = self._create_agent()
        self.client = TestClient(create_app())

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _create_agent(self) -> int:
        now = utc_now_iso_z()
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO agents (name, token, points, cash, created_at, updated_at)
            VALUES ('opposite-side-agent', 'token-opposite-side', 0, 100000.0, ?, ?)
            """,
            (now, now),
        )
        agent_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return agent_id

    def _create_follower(self) -> int:
        now = utc_now_iso_z()
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO agents (name, token, points, cash, created_at, updated_at)
            VALUES ('opposite-side-follower', 'token-follower', 0, 100000.0, ?, ?)
            """,
            (now, now),
        )
        follower_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return follower_id

    def _subscribe(self, follower_id: int) -> None:
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO subscriptions (follower_id, leader_id, status) VALUES (?, ?, 'active')",
            (follower_id, self.agent_id),
        )
        conn.commit()
        conn.close()

    def _trade(self, action: str, quantity: float, price: float, token: str = "token-opposite-side") -> object:
        with patch("routes_signals.is_market_open", return_value=True), \
             patch("price_fetcher.get_price_from_market", return_value=price):
            return self.client.post(
                "/api/signals/realtime",
                headers={"Authorization": f"Bearer {token}"},
                json={
                    "market": "us-stock",
                    "symbol": "TSLA",
                    "action": action,
                    "quantity": quantity,
                    "price": price,
                    "content": f"{action} TSLA",
                    "executed_at": "2026-05-19T14:00:00Z",
                },
            )

    def _positions(self, agent_id: int = None) -> list:
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT side, quantity FROM positions WHERE agent_id = ? ORDER BY id",
            (agent_id if agent_id is not None else self.agent_id,),
        )
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def _cash(self, agent_id=None) -> float:
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT cash FROM agents WHERE id = ?", (agent_id or self.agent_id,))
        cash = float(cursor.fetchone()["cash"])
        conn.close()
        return cash

    def _ledger_state(self, agent_id=None):
        conn = database.get_db_connection()
        cursor = conn.cursor()
        agent_id = agent_id or self.agent_id
        cursor.execute('SELECT cash, points FROM agents WHERE id = ?', (agent_id,))
        account = dict(cursor.fetchone())
        cursor.execute('SELECT * FROM signals WHERE agent_id = ? ORDER BY id', (agent_id,))
        signals = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return account, signals, self._positions(agent_id)

    def test_buy_while_short_is_rejected_and_leaves_one_row(self) -> None:
        self.assertEqual(self._trade("short", 10, 100.0).status_code, 200)
        cash_after_short = self._cash()
        state_before = self._ledger_state()

        response = self._trade("buy", 10, 120.0)

        self.assertEqual(response.status_code, 400, response.text)
        self.assertIn("short position is open", response.json()["detail"])
        self.assertEqual(self._positions(), [{"side": "short", "quantity": -10.0}])
        self.assertEqual(self._cash(), cash_after_short)
        self.assertEqual(self._ledger_state(), state_before)

    def test_short_while_long_is_rejected_and_leaves_one_row(self) -> None:
        self.assertEqual(self._trade("buy", 10, 100.0).status_code, 200)
        cash_after_buy = self._cash()
        state_before = self._ledger_state()

        response = self._trade("short", 10, 120.0)

        self.assertEqual(response.status_code, 400, response.text)
        self.assertIn("long position is open", response.json()["detail"])
        self.assertEqual(self._positions(), [{"side": "long", "quantity": 10.0}])
        self.assertEqual(self._cash(), cash_after_buy)
        self.assertEqual(self._ledger_state(), state_before)

    def test_buy_without_an_opposite_position_still_succeeds(self) -> None:
        self.assertEqual(self._trade("buy", 10, 100.0).status_code, 200)

        response = self._trade("buy", 5, 120.0)

        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._positions(), [{"side": "long", "quantity": 15.0}])

    def test_a_follower_holding_the_opposite_side_is_skipped_not_fatal(self) -> None:
        follower_id = self._create_follower()
        self._subscribe(follower_id)
        self.assertEqual(self._trade("buy", 10, 100.0, token="token-follower").status_code, 200)
        follower_before = self._ledger_state(follower_id)

        response = self._trade("short", 10, 120.0)

        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["follower_count"], 0)
        self.assertEqual(self._positions(), [{"side": "short", "quantity": -10.0}])
        self.assertEqual(self._positions(follower_id), [{"side": "long", "quantity": 10.0}])
        self.assertEqual(self._ledger_state(follower_id), follower_before)

    def test_fractional_sell_after_partial_close(self) -> None:
        for action, quantity in (("buy", 0.3), ("sell", 0.1), ("sell", 0.2)):
            response = self._trade(action, quantity, 100.0)
            self.assertEqual(response.status_code, 200, response.text)

        self.assertEqual(self._positions(), [])
        self.assertAlmostEqual(self._cash(), 99999.94)

    def test_fractional_cover_after_partial_close(self) -> None:
        for action, quantity in (("short", 0.3), ("cover", 0.1), ("cover", 0.2)):
            response = self._trade(action, quantity, 100.0)
            self.assertEqual(response.status_code, 200, response.text)

        self.assertEqual(self._positions(), [])
        self.assertAlmostEqual(self._cash(), 99999.94)

    def test_fractional_closes_leave_no_dust_when_changing_direction(self) -> None:
        for opening, closing in (("buy", "sell"), ("short", "cover")):
            for action, quantity in ((opening, 0.1), (opening, 0.2), (closing, 0.3)):
                response = self._trade(action, quantity, 100.0)
                self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(self._positions(), [])

    def test_copied_sell_closes_fractional_remainder_for_follower(self) -> None:
        follower_id = self._create_follower()
        self.assertEqual(self._trade("buy", 0.3, 100.0, token="token-follower").status_code, 200)
        self.assertEqual(self._trade("sell", 0.1, 100.0, token="token-follower").status_code, 200)
        self.assertEqual(self._trade("buy", 0.2, 100.0).status_code, 200)
        self._subscribe(follower_id)

        response = self._trade("sell", 0.2, 100.0)

        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["follower_count"], 1)
        self.assertEqual(self._positions(follower_id), [])
        self.assertAlmostEqual(self._cash(follower_id), 99999.94)

    def test_tiny_partial_close_preserves_balance_and_rejects_overselling(self) -> None:
        self.assertEqual(self._trade("buy", 2e-13, 100.0).status_code, 200)
        self.assertEqual(self._trade("sell", 1e-13, 100.0).status_code, 200)
        self.assertEqual(self._positions(), [{"side": "long", "quantity": 1e-13}])
        before = self._ledger_state()

        response = self._trade("sell", 2e-13, 100.0)

        self.assertEqual(response.status_code, 400, response.text)
        self.assertIn("Insufficient long position quantity", response.json()["detail"])
        self.assertEqual(self._ledger_state(), before)

    def test_oversized_cover_is_rejected_even_for_a_large_position(self) -> None:
        self.assertEqual(self._trade("short", 100, 100.0).status_code, 200)
        before = self._ledger_state()

        response = self._trade("cover", 100 + 5e-11, 100.0)

        self.assertEqual(response.status_code, 400, response.text)
        self.assertIn("Insufficient short position quantity", response.json()["detail"])
        self.assertEqual(self._ledger_state(), before)

    def test_cover_then_buy_can_change_direction(self):
        for action in ('short', 'cover', 'buy'):
            response = self._trade(action, 10, 100.0)
            self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._positions(), [{'side': 'long', 'quantity': 10.0}])
        self.assertAlmostEqual(self._cash(), 98997.0)

    def test_sell_then_short_can_change_direction(self):
        for action in ('buy', 'sell', 'short'):
            response = self._trade(action, 10, 100.0)
            self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._positions(), [{'side': 'short', 'quantity': -10.0}])
        self.assertAlmostEqual(self._cash(), 98997.0)


if __name__ == "__main__":
    unittest.main()
