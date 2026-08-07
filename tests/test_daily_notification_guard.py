import importlib.util
from pathlib import Path
import sys
import unittest


MODULE_PATH = Path(__file__).parents[1] / "trendradar" / "notification" / "dedup.py"
SPEC = importlib.util.spec_from_file_location("trendradar_notification_dedup_test", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)
DailyNotificationGuard = MODULE.DailyNotificationGuard


class MemoryExecutionStorage:
    def __init__(self):
        self.records = set()

    def has_period_executed(self, date_str, period_key, action):
        return (date_str, period_key, action) in self.records

    def record_period_execution(self, date_str, period_key, action):
        self.records.add((date_str, period_key, action))
        return True


class DailyNotificationGuardTests(unittest.TestCase):
    def test_success_lock_blocks_later_trigger_on_same_day(self):
        storage = MemoryExecutionStorage()
        guard = DailyNotificationGuard(storage, lambda: "2026-08-07")

        self.assertFalse(guard.already_sent())
        self.assertTrue(guard.mark_sent())
        self.assertTrue(guard.already_sent())

    def test_new_day_is_not_blocked(self):
        storage = MemoryExecutionStorage()
        current_date = ["2026-08-07"]
        guard = DailyNotificationGuard(storage, lambda: current_date[0])

        guard.mark_sent()
        current_date[0] = "2026-08-08"
        self.assertFalse(guard.already_sent())

    def test_disabled_guard_never_blocks(self):
        storage = MemoryExecutionStorage()
        guard = DailyNotificationGuard(
            storage, lambda: "2026-08-07", enabled=False
        )

        self.assertTrue(guard.mark_sent())
        self.assertFalse(guard.already_sent())
        self.assertEqual(storage.records, set())


if __name__ == "__main__":
    unittest.main()
