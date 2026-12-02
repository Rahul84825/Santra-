import unittest

from core.input_box_drafts import parse_request


class InputBoxRequests(unittest.TestCase):
    def test_preserves_dictation_before_command_splitting(self):
        for phrase, app in [
            ("open chrome and type", "chrome"),
            ("Chrome ChatGPT type", "chrome chatgpt"),
            ("open Antigravity and on right side in chatbox type", "antigravity"),
            ("type into the input box", ""),
        ]:
            with self.subTest(phrase=phrase):
                self.assertEqual(parse_request(phrase + " (Alpha and Beta!)"), (app, "Alpha and Beta!"))

    def test_leaves_unrelated_commands_to_existing_router(self):
        for phrase in ("type hello in Notepad", "open chrome", "send it"):
            self.assertIsNone(parse_request(phrase))
