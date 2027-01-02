import unittest
from pathlib import Path


class SecurityPolicyTests(unittest.TestCase):
    def test_private_reporting_and_fallback(self):
        root = Path(__file__).resolve().parents[1]
        policy = (root / "SECURITY.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/HKUDS/AI-Trader/security/advisories/new", policy)
        self.assertIn("https://github.com/HKUDS/AI-Trader/issues/new", policy)
        self.assertNotIn("support@ai4trade.ai", policy)
