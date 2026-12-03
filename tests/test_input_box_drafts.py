import unittest
from unittest.mock import MagicMock, patch

from core.input_box_drafts import parse_request
from modules.system import gui_interactor, screen_perception


class InputBoxRequests(unittest.TestCase):
    def test_preserves_dictation_before_command_splitting(self):
        for phrase, app in [
            ("open chrome and type", "chrome"),
            ("Chrome ChatGPT type", "chrome chatgpt"),
            ("open Chrome chat GPT, type", "chrome chatgpt"),
            ("open chat gpt on chrome and type", "chrome chatgpt"),
            ("open Antigravity and on right side in chatbox type", "antigravity"),
            ("type into the input box", ""),
        ]:
            with self.subTest(phrase=phrase):
                self.assertEqual(parse_request(phrase + " (Alpha and Beta!)"), (app, "Alpha and Beta!"))

    def test_leaves_unrelated_commands_to_existing_router(self):
        for phrase in ("type hello in Notepad", "open chrome", "send it"):
            self.assertIsNone(parse_request(phrase))

    def test_browser_root_document_rejected_while_prompt_accepted(self):
        root_doc = MagicMock()
        root_doc.ControlTypeName = "DocumentControl"
        root_doc.ControlType = 50030
        root_doc.Name = "ChatGPT: Chat, Work, Create & Code with AI"
        root_doc.AutomationId = "RootWebArea"
        root_rect = MagicMock()
        root_rect.left, root_rect.top, root_rect.right, root_rect.bottom = 0, 80, 768, 980
        root_rect.width.return_value = 768
        root_rect.height.return_value = 900
        root_doc.BoundingRectangle = root_rect

        self.assertFalse(
            screen_perception._is_editable_control(root_doc, window_title="ChatGPT - Google Chrome")
        )

        prompt_doc = MagicMock()
        prompt_doc.ControlTypeName = "DocumentControl"
        prompt_doc.ControlType = 50030
        prompt_doc.Name = "Ask ChatGPT"
        prompt_doc.AutomationId = "prompt-textarea"
        prompt_rect = MagicMock()
        prompt_rect.left, prompt_rect.top, prompt_rect.right, prompt_rect.bottom = 120, 620, 640, 668
        prompt_rect.width.return_value = 520
        prompt_rect.height.return_value = 48
        prompt_doc.BoundingRectangle = prompt_rect

        self.assertTrue(
            screen_perception._is_editable_control(prompt_doc, window_title="ChatGPT - Google Chrome")
        )

    def test_chrome_no_edit_box_never_center_clicks_or_fakes_success(self):
        with patch("modules.system.gui_interactor.get_top_visible_window", return_value=(77777, "Google Chrome")), \
             patch("modules.system.gui_interactor.focus_window_by_hwnd", return_value=True), \
             patch("modules.system.gui_interactor.find_active_input_box", return_value=(False, None, "Google Chrome")), \
             patch("modules.system.gui_interactor.pyautogui.click") as mock_click:

            res = gui_interactor.type_into_input_box(
                text="System update schedule",
                auto_locate=True,
                submit=False,
            )

            self.assertFalse(res["success"])
            self.assertFalse(res["input_box_found"])
            mock_click.assert_not_called()
