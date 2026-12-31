import tempfile
import unittest
from pathlib import Path

from flora.storage import Storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = Storage(Path(self.temp_dir.name) / "flora.sqlite3")

    def tearDown(self):
        self.store.close()
        self.temp_dir.cleanup()

    def test_member_data_is_isolated_by_guild(self):
        first = self.store.add_message(100, 7, 100, 20, 45)
        second = self.store.add_message(200, 7, 100, 20, 45)
        self.assertEqual(first["xp"], 20)
        self.assertEqual(second["xp"], 20)
        self.assertEqual(first["messages"], 1)
        self.assertEqual(second["messages"], 1)

    def test_message_cooldown_counts_messages_without_awarding_xp(self):
        first = self.store.add_message(100, 7, 100, 20, 45)
        second = self.store.add_message(100, 7, 110, 20, 45)
        self.assertEqual(first["xp"], 20)
        self.assertEqual(second["xp"], 20)
        self.assertEqual(second["messages"], 2)

    def test_voice_minute_adds_voice_time_and_xp(self):
        self.store.add_message(100, 7, 100, 20, 45)
        result = self.store.add_voice_minute(100, 7, 6)
        self.assertEqual(result["voice_minutes"], 1)
        self.assertEqual(result["xp"], 26)


if __name__ == "__main__":
    unittest.main()
