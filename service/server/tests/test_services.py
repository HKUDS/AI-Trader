import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch


SERVER_DIR = Path(__file__).resolve().parents[1]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from services import _get_user_by_token, _update_position_from_signal


class UserSessionExpiryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db_path = str(Path(self.tmp.name) / 'sessions.db')
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)')
            conn.execute('CREATE TABLE user_tokens (user_id INTEGER, token TEXT, expires_at TEXT)')
            conn.execute("INSERT INTO users VALUES (1, 'test@example.com')")
        self.now = datetime(2026, 12, 15, 12, 0, 0, 500000, tzinfo=timezone.utc)

    def lookup(self, expiry):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('INSERT INTO user_tokens VALUES (1, ?, ?)', ('test-token', expiry))

        def connect():
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn

        with patch('services.get_db_connection', side_effect=connect), \
             patch('services.datetime', wraps=datetime) as clock:
            clock.now.return_value = self.now
            return _get_user_by_token('test-token')

    def test_expired_earlier_today_is_rejected(self):
        self.assertIsNone(self.lookup('2026-12-15T00:00:01Z'))

    def test_expired_same_second_without_fraction_is_rejected(self):
        self.assertIsNone(self.lookup('2026-12-15T12:00:00Z'))

    def test_exact_expiry_is_rejected(self):
        self.assertIsNone(self.lookup(self.now.isoformat()))

    def test_future_session_keeps_existing_response_shape(self):
        self.assertEqual(self.lookup('2026-12-15T12:00:00.500001Z'), {
            'id': 1, 'email': 'test@example.com', 'session_token': 'test-token',
        })

    def test_offset_timestamp_is_compared_in_utc(self):
        self.assertIsNone(self.lookup('2026-12-15T13:00:00+01:00'))

    def test_invalid_expiry_is_rejected(self):
        self.assertIsNone(self.lookup('not-a-timestamp'))

    def test_missing_expiry_is_rejected(self):
        self.assertIsNone(self.lookup(None))

    def test_naive_expiry_is_rejected(self):
        self.assertIsNone(self.lookup('2026-12-16T12:00:00'))

    def test_empty_or_unknown_token_is_rejected(self):
        self.assertIsNone(_get_user_by_token(''))
        with patch('services.get_db_connection') as connect:
            connect.return_value.cursor.return_value.fetchone.return_value = None
            self.assertIsNone(_get_user_by_token('unknown'))


class UpdatePositionFromSignalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.cursor.execute(
            """
            CREATE TABLE positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id INTEGER NOT NULL,
                leader_id INTEGER,
                symbol TEXT NOT NULL,
                market TEXT NOT NULL DEFAULT 'us-stock',
                token_id TEXT,
                outcome TEXT,
                side TEXT NOT NULL,
                quantity REAL NOT NULL,
                entry_price REAL NOT NULL,
                current_price REAL,
                opened_at TEXT NOT NULL
            )
            """
        )

    def tearDown(self) -> None:
        self.conn.close()

    def _insert_position(self, side: str, quantity: float, entry_price: float) -> None:
        self.cursor.execute(
            """
            INSERT INTO positions (
                agent_id, leader_id, symbol, market, token_id, outcome,
                side, quantity, entry_price, opened_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (1, None, "BTC", "crypto", None, None, side, quantity, entry_price, "2026-04-13T14:16:45Z"),
        )

    def _rows(self) -> list:
        self.cursor.execute(
            "SELECT side, quantity, entry_price FROM positions WHERE agent_id = 1 ORDER BY id"
        )
        return [dict(row) for row in self.cursor.fetchall()]

    def test_short_add_updates_weighted_entry_price(self) -> None:
        self.cursor.execute(
            """
            INSERT INTO positions (
                agent_id, leader_id, symbol, market, token_id, outcome,
                side, quantity, entry_price, opened_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                1,
                None,
                "BTC",
                "crypto",
                None,
                None,
                "short",
                -0.2,
                100.0,
                "2026-04-13T14:16:45Z",
            ),
        )

        _update_position_from_signal(
            agent_id=1,
            symbol="BTC",
            market="crypto",
            action="short",
            quantity=0.3,
            price=120.0,
            executed_at="2026-04-13T15:16:45Z",
            cursor=self.cursor,
        )

        self.cursor.execute(
            """
            SELECT quantity, entry_price, opened_at
            FROM positions
            WHERE agent_id = ? AND symbol = ? AND market = ?
            """,
            (1, "BTC", "crypto"),
        )
        row = self.cursor.fetchone()

        self.assertIsNotNone(row)
        self.assertAlmostEqual(row["quantity"], -0.5)
        self.assertAlmostEqual(row["entry_price"], 112.0)
        self.assertEqual(row["opened_at"], "2026-04-13T15:16:45Z")

    def test_buy_is_rejected_while_a_short_position_is_open(self) -> None:
        self._insert_position("short", -0.2, 100.0)

        with self.assertRaises(ValueError) as caught:
            _update_position_from_signal(
                agent_id=1,
                symbol="BTC",
                market="crypto",
                action="buy",
                quantity=0.3,
                price=120.0,
                executed_at="2026-04-13T15:16:45Z",
                cursor=self.cursor,
            )

        self.assertIn("short position", str(caught.exception))
        self.assertEqual(self._rows(), [{"side": "short", "quantity": -0.2, "entry_price": 100.0}])

    def test_short_is_rejected_while_a_long_position_is_open(self) -> None:
        self._insert_position("long", 0.2, 100.0)

        with self.assertRaises(ValueError) as caught:
            _update_position_from_signal(
                agent_id=1,
                symbol="BTC",
                market="crypto",
                action="short",
                quantity=0.3,
                price=120.0,
                executed_at="2026-04-13T15:16:45Z",
                cursor=self.cursor,
            )

        self.assertIn("long position", str(caught.exception))
        self.assertEqual(self._rows(), [{"side": "long", "quantity": 0.2, "entry_price": 100.0}])

    def test_buy_still_averages_into_an_existing_long(self) -> None:
        self._insert_position("long", 0.2, 100.0)

        _update_position_from_signal(
            agent_id=1,
            symbol="BTC",
            market="crypto",
            action="buy",
            quantity=0.3,
            price=120.0,
            executed_at="2026-04-13T15:16:45Z",
            cursor=self.cursor,
        )

        self.assertEqual(self._rows(), [{"side": "long", "quantity": 0.5, "entry_price": 112.0}])

    def test_buy_still_opens_a_position_when_none_is_held(self) -> None:
        _update_position_from_signal(
            agent_id=1,
            symbol="BTC",
            market="crypto",
            action="buy",
            quantity=0.3,
            price=120.0,
            executed_at="2026-04-13T15:16:45Z",
            cursor=self.cursor,
        )

        self.assertEqual(self._rows(), [{"side": "long", "quantity": 0.3, "entry_price": 120.0}])


if __name__ == "__main__":
    unittest.main()
