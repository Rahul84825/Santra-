import unittest
from unittest.mock import MagicMock, patch

from core.input_box_drafts import InputBoxDrafts, parse_request
from modules.system import gui_interactor, screen_perception


class InputBoxRequests(unittest.TestCase):
    def test_layout_and_panel_transcripts_route_offline(self):
        from core.explicit_commands import explicit_command
        for phrase, intent, verb in [
            ("Split Chrome and Antigravity side-by-side.", "desktop.split", None),
            ("Split Chrome and Integrity, side-by-side.", "desktop.split", None),
            ("Split Chrome, and Antigravity, side by side.", "desktop.split", None),
            ("Split in sideby side.", "desktop.split", None),
            ("Slide Chrome on the left side.", "desktop.position", None),
            ("Santra, Clues, ChatBox, in Antigravity.", "desktop.agent_panel", "hide"),
            ("Open Antigravity Chatboard.", "desktop.agent_panel", "show"),
            ("Chatbox.", "desktop.agent_panel", "ask"),
        ]:
            with self.subTest(phrase=phrase):
                node = explicit_command(phrase)
                self.assertEqual((node["intent"], node.get("verb")), (intent, verb))

    def test_transcribed_draft_followups(self):
        from core.input_box_drafts import draft_action
        self.assertEqual(draft_action("Send that."), ("send", ()))
        self.assertEqual(draft_action("Delete that message. Delete."), ("clear", ()))
        self.assertEqual(draft_action("Delete Raul Chaudhary message."), ("clear_named", ("raul chaudhary",)))
        self.assertIsNone(draft_action("Delete file named message"))
        self.assertEqual(parse_request("Type into the chatbox."), ("", ""))

    def test_no_keeps_explicit_reference_but_external_edits_invalidate_it(self):
        import time
        drafts = InputBoxDrafts()
        field = MagicMock(CurrentHasKeyboardFocus=True)
        field.GetRuntimeId.return_value = [2]
        drafts.pending = 7, (2,), "original", "conversation", time.monotonic(), "chatgpt"
        drafts.handle("No")
        self.assertIsNone(drafts.pending)
        self.assertIsNotNone(drafts.remembered)
        with patch.object(drafts, "_field", return_value=(7, field)), \
             patch.object(drafts, "_identity", return_value="conversation"), \
             patch.object(drafts, "_value", return_value="manually changed"), \
             patch("win32gui.GetForegroundWindow", return_value=7), patch("pyautogui.press") as press:
            self.assertIn("unsent", drafts.handle("send that message"))
            self.assertIsNone(drafts.remembered)
            press.assert_not_called()

    def test_file_editor_and_notebook_payloads(self):
        for command, target in [
            ("Open Antigravity and type 'Alpha and Beta!' in the open file", "antigravity editor"),
            ("Write 'Alpha and Beta!' into the middle editor in Antigravity", "antigravity editor"),
            ("Open Notepad and write 'Alpha and Beta!'", "notepad"),
            ("Write 'Alpha and Beta!' into the notebook cell", "focused field"),
        ]:
            with self.subTest(command=command):
                self.assertEqual(parse_request(command), (target, "Alpha and Beta!"))

    def test_insertion_readback_preserves_surrounding_text(self):
        from core.input_box_drafts import contains_insertion
        self.assertTrue(contains_insertion("left right", "left new right", "new "))
        self.assertTrue(contains_insertion("aaaa", "aaabaa", "ab"))
        self.assertFalse(contains_insertion("old", "new", "new"))

    def test_reasoning_prefix_preserves_query_and_browser_search(self):
        from core.ai.intelligence_router import intelligence_router
        for prefix in ["api: ", "search** ", "reason with Nemotron "]:
            req = intelligence_router.route(prefix + "Compare ABC and DEF.")
            self.assertEqual((req.action, req.target), ("answer_with_nemotron", "Compare ABC and DEF."))
        self.assertEqual(intelligence_router.route("search for ABC in Chrome").intent, "WEB_SEARCH")

    def test_named_drafts_preserve_raw_payload(self):
        for command, app in [
            ("Santra, ChatGPT, type ‘Alpha and Beta!’", "chatgpt"),
            ("type ‘Alpha and Beta!’ into my open ChatGPT tab", "chatgpt"),
            ("open ChatGPT in Chrome and type ‘Alpha and Beta!’", "chrome chatgpt"),
            ("open Antigravity and type ‘Alpha and Beta!’ in the right-side chat box", "antigravity"),
        ]:
            with self.subTest(command=command):
                self.assertEqual(parse_request(command), (app, "Alpha and Beta!"))

    def test_different_conversation_cannot_consume_send_approval(self):
        import time
        drafts = InputBoxDrafts()
        field = MagicMock()
        field.GetRuntimeId.return_value = [1, 2]
        field.CurrentHasKeyboardFocus = True
        drafts.pending = 7, (1, 2), "draft", (7, (9,), "/c/old"), time.monotonic(), "chatgpt"
        with patch.object(drafts, "_field", return_value=(7, field)), \
             patch.object(drafts, "_identity", return_value=(7, (9,), "/c/new")), \
             patch("win32gui.GetForegroundWindow", return_value=7), patch("pyautogui.press") as press:
            self.assertIn("unsent", drafts.handle("Yes, send it"))
            self.assertIsNone(drafts.handle("Yes, send it"))
            press.assert_not_called()

    def test_open_chatgpt_verifies_the_foreground_after_launch(self):
        from core.workspace_interaction.chrome_accessibility import open_verified_chatgpt
        manager = MagicMock()
        manager.detect_chrome_windows.side_effect = [[], [{"hwnd": 17}]]
        manager.app_mgr.open_chatgpt_in_chrome.return_value = {"success": True}
        with patch("win32gui.GetForegroundWindow", return_value=17), \
             patch("core.workspace_interaction.chrome_accessibility.ChromeWindow") as window:
            window.return_value.identity.return_value = (17, (4,), "https://chatgpt.com/")
            self.assertTrue(open_verified_chatgpt(manager)["success"])
            manager.app_mgr.open_chatgpt_in_chrome.assert_called_once()
            window.return_value.identity.assert_called_once()

    def test_clarification_accepts_visible_title_or_ordinal(self):
        drafts = InputBoxDrafts()
        choices = [("First project", 123), ("Second project", 456)]
        for answer in ("Second project", "the second"):
            drafts.remember_choices(choices, lambda hwnd: hwnd)
            self.assertEqual(drafts.handle(answer), 456)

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
