"""
test_database.py — модульные тесты для класса Database (модуль «Чувства»)
по требованиям Темы 1.4 учебной практики.
Автор: Сорокин К. Д., группа ИП1-31, 2026
"""
import gc
import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from database import Database


class TestDatabase(unittest.TestCase):
    """Набор модульных тестов (Т1–Т8) для проверки работы с БД SQLite."""

    def setUp(self):
        """Создаёт чистую временную БД перед каждым тестом."""
        self.temp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        os.environ["FLET_APP_STORAGE_DATA"] = self.temp_dir.name
        self.db = Database()

    def tearDown(self):
        """Освобождает ресурсы и удаляет временную директорию после теста."""
        self.db = None
        gc.collect()
        self.temp_dir.cleanup()

    def test_T1_get_all_emotions(self):
        """Т1 (корректный): проверка заполнения справочника уникальными эмоциями."""
        emotions = self.db.get_all_emotions()
        self.assertEqual(len(emotions), 100)
        names = [name for _, name in emotions]
        self.assertEqual(len(names), len(set(names)))

    def test_T2_has_entry_today_empty(self):
        """Т2 (граничный): пустая таблица записей возвращает False."""
        self.assertFalse(self.db.has_entry_today())

    def test_T3_T4_save_and_check_today_entry(self):
        """Т3, Т4 (корректные): сохранение записи за сегодня и повторная проверка."""
        self.db.save_today_entry([1, 2, 3])
        self.assertTrue(self.db.has_entry_today())

    def test_T5_duplicate_daily_entry_raises(self):
        """Т5 (некорректный): повторная запись в один день вызывает IntegrityError."""
        self.db.save_today_entry([1])
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.save_today_entry([2])

    def test_T6_invalid_emotion_id_raises(self):
        """Т6 (некорректный): несуществующий ID эмоции вызывает IntegrityError."""
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.save_today_entry([99999])

    def test_T7_get_history_empty(self):
        """Т7 (граничный): пустая БД возвращает пустой список истории."""
        self.assertEqual(self.db.get_history(), [])

    def test_T8_get_history_order(self):
        """Т8 (корректный): история сортируется по убыванию даты."""
        conn = self.db._get_connection()
        try:
            conn.execute(
                "INSERT INTO daily_entries (id, entry_date, created_at) "
                "VALUES (1, '2026-11-30', '2026-11-30 10:00:00')"
            )
            conn.execute(
                "INSERT INTO entry_emotions (entry_id, emotion_id) VALUES (1, 1)"
            )
            conn.execute(
                "INSERT INTO daily_entries (id, entry_date, created_at) "
                "VALUES (2, '2026-12-02', '2026-12-02 12:00:00')"
            )
            conn.execute(
                "INSERT INTO entry_emotions (entry_id, emotion_id) VALUES (2, 2), (2, 3)"
            )
            conn.commit()
        finally:
            conn.close()

        history = self.db.get_history()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0][0], "2026-12-02")
        self.assertEqual(history[1][0], "2026-11-30")
        self.assertIn(",", history[0][1])


if __name__ == "__main__":
    unittest.main()
