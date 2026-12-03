"""
Unit Tests for Two-Tier Local Reflex Brain (Tier 1 Offline Core).
Asserts sub-2ms latency, zero VRAM usage, time-aware greetings, identity, status,
and deterministic reflex classification.
"""

import unittest
import time
from core.ai.local_reflex_brain import LocalReflexBrain, local_reflex_brain


class TestLocalReflexBrain(unittest.TestCase):

    def setUp(self):
        self.brain = LocalReflexBrain()

    def test_01_can_handle_coverage(self):
        """Verifies fast-path pattern recognition."""
        valid_queries = [
            "hello santra", "hey santra", "hi", "namaste", "good morning",
            "who are you", "what is your name", "what can you do", "help",
            "how are you", "are you online", "system status",
            "thanks", "thank you", "good job",
            "goodbye", "bye", "stand down", "sleep mode",
            "what time is it", "today's date", "system telemetry", "alee status"
        ]
        for q in valid_queries:
            self.assertTrue(self.brain.can_handle(q), f"Failed to handle: {q}")

    def test_02_negative_queries_escalate_to_tier2(self):
        """Ensures technical doubts, coding queries, and research escalate to Tier 2."""
        tier2_queries = [
            "Explain binary search algorithm in C++",
            "Write a Python script to parse JSON",
            "What is the price of RTX 4060 in India?",
            "How does backpropagation work in neural networks?",
            "Search web for latest quantum computing breakthroughs"
        ]
        for q in tier2_queries:
            self.assertFalse(self.brain.can_handle(q), f"Should NOT handle: {q}")

    def test_03_sub_2ms_latency_and_zero_vram(self):
        """Verifies execution latency is under 2.0ms with 0 VRAM usage."""
        queries = ["who are you", "what can you do", "what time is it", "thanks", "how are you"]
        for q in queries:
            res = self.brain.respond(q)
            self.assertTrue(res["handled"])
            self.assertEqual(res["vram_bytes"], 0)
            self.assertLess(res["latency_ms"], 2.0, f"Latency exceeded 2.0ms: {res['latency_ms']:.3f}ms on '{q}'")

    def test_04_time_aware_greeting(self):
        """Verifies time-aware salutations."""
        res = self.brain.respond("hello santra")
        self.assertIn("sir", res["text"].lower())
        self.assertIn("santra", res["text"].lower())
        self.assertEqual(res["intent"], "GREETING")

    def test_05_identity_and_capabilities(self):
        """Verifies identity and capability disclosure."""
        res_id = self.brain.respond("who are you")
        self.assertIn("santra", res_id["text"].lower())
        self.assertEqual(res_id["intent"], "IDENTITY")

        res_cap = self.brain.respond("what can you do")
        self.assertIn("windows", res_cap["text"].lower())
        self.assertEqual(res_cap["intent"], "CAPABILITIES")

    def test_06_sleep_action(self):
        """Verifies sleep mode trigger."""
        res = self.brain.respond("go to sleep")
        self.assertEqual(res["action"], "sleep")
        self.assertEqual(res["intent"], "SLEEP")


if __name__ == "__main__":
    unittest.main()
