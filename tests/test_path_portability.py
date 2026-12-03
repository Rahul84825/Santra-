"""
Unit Tests for Path Portability and Zero Hardcoded Stale Paths.
Verifies config.py, config.json, and runtime directories resolve dynamically
with 0 occurrences of hardcoded 'Desktop/jarvis' or 'C:/Users/activ'.
"""

import os
import json
import unittest
from pathlib import Path

from config import Config, BASE_DIR, LOGS_DIR, MEMORY_DIR, DATA_DIR, CONFIG_DIR
from core.os.project_registry import ProjectRegistry


class TestPathPortability(unittest.TestCase):

    def test_01_base_directories_exist_and_match(self):
        """Verifies BASE_DIR resolves to current repo root dynamically."""
        self.assertTrue(BASE_DIR.exists())
        self.assertTrue(LOGS_DIR.exists())
        self.assertTrue(MEMORY_DIR.exists())
        self.assertEqual(BASE_DIR.name.lower(), "santra")

    def test_02_config_json_zero_stale_hardcoded_paths(self):
        """Verifies config.json contains zero hardcoded 'jarvis' or 'C:\\Users\\activ' paths."""
        config_path = BASE_DIR / "config.json"
        self.assertTrue(config_path.exists())

        with open(config_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        low = raw_text.lower()
        self.assertNotIn("desktop/jarvis", low.replace("\\", "/"))
        self.assertNotIn("c:/users/activ", low.replace("\\", "/"))

    def test_03_config_runtime_paths_resolved_to_base_dir(self):
        """Verifies that Config object resolves relative paths against BASE_DIR."""
        cfg = Config()
        conv_db = Path(cfg.db_conversations).resolve()
        task_db = Path(cfg.db_tasks).resolve()
        log_f = Path(cfg.log_file).resolve()
        links_p = Path(cfg.links_path).resolve()

        self.assertTrue(BASE_DIR in conv_db.parents or conv_db.parent == MEMORY_DIR)
        self.assertTrue(BASE_DIR in task_db.parents or task_db.parent == MEMORY_DIR)
        self.assertTrue(BASE_DIR in log_f.parents or log_f.parent == LOGS_DIR)
        self.assertTrue(BASE_DIR in links_p.parents or links_p.parent == CONFIG_DIR)

    def test_04_project_registry_portability(self):
        """Verifies project registry loads and resolves '.' to BASE_DIR."""
        pr = ProjectRegistry()
        santra_path = pr.get_project_path("santra")
        jarvis_path = pr.get_project_path("jarvis")

        self.assertIsNotNone(santra_path)
        self.assertEqual(Path(santra_path).resolve(), BASE_DIR)
        self.assertIsNotNone(jarvis_path)
        self.assertEqual(Path(jarvis_path).resolve(), BASE_DIR)


if __name__ == "__main__":
    unittest.main()
