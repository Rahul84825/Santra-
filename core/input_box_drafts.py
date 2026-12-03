"""Voice drafts bound to a verified Windows UI Automation text field."""
import re
import time

_COMMAND = re.compile(
    r"^(?:(?P<launch>open|launch)\s+)?(?:(?P<app>chrome(?:\s+chat\s*gpt)?|chat\s*gpt(?:\s+(?:in|on)\s+chrome)?|antigravity)"
    r"\s*[, ]*(?:and\s+)?(?:on (?:the )?right side (?:in (?:the )?chat\s?box )?)?)?"
    r"type\s+(?:(?:in|into)\s+(?:the |this )?(?:input box|chat\s?box|text field)\s*[:,]?\s*)?(?P<body>.+)$", re.I | re.S)


def parse_request(text):
    match = _COMMAND.fullmatch(text.strip())
    if not match:
        return None
    app = re.sub(r"\s+", " ", (match["app"] or "").lower()).strip()
    app = re.sub(r"chat\s+gpt", "chatgpt", app)
    if app.startswith("chatgpt") and "chrome" in app:
        app = "chrome chatgpt"
    if not app and not re.match(r"type\s+(?:in|into)\s+", text.strip(), re.I):
        return None
    body = match["body"].strip()
    if body.lower() in {"into the input box", "in the input box", "into the chatbox"}:
        body = ""
    if body.startswith("(") and body.endswith(")"):
        body = body[1:-1]
    return app, body


class InputBoxDrafts:
    def __init__(self):
        self.pending = None

    @staticmethod
    def _field(app, right_side=False):
        import os
        import win32gui
        import win32process
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        uia = comtypes.client.CreateObject(module.CUIAutomation, interface=module.IUIAutomation)
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd or win32process.GetWindowThreadProcessId(hwnd)[1] == os.getpid():
            return None
        title = win32gui.GetWindowText(hwnd).lower()
        if app and ("antigravity" if app == "antigravity" else "chatgpt" if "chatgpt" in app else "chrome") not in title:
            return None
        root = uia.ElementFromHandle(hwnd)
        win_rect = win32gui.GetWindowRect(hwnd)
        win_height = max(1, win_rect[3] - win_rect[1])

        condition = uia.CreateOrCondition(
            uia.CreatePropertyCondition(module.UIA_ControlTypePropertyId, module.UIA_EditControlTypeId),
            uia.CreatePropertyCondition(module.UIA_ControlTypePropertyId, module.UIA_DocumentControlTypeId),
        )
        edits = root.FindAll(module.TreeScope_Descendants, condition)
        candidates = []
        composer_words = ("prompt", "chat input", "ask anything", "ask chatgpt", "message chatgpt",
                          "prompt-textarea", "message", "ask a question", "ask follow", "type a message")
        ignore_words = ("address and search", "omnibox", "search tabs", "bookmarks", "extension")

        for idx in range(edits.Length):
            element = edits.GetElement(idx)
            try:
                if element.CurrentIsPassword or element.CurrentIsOffscreen or not element.CurrentIsEnabled:
                    continue
                name = f"{element.CurrentName or ''} {element.CurrentAutomationId or ''}".lower()
                if any(word in name for word in ignore_words):
                    continue
                bounds = element.CurrentBoundingRectangle
                el_h = bounds.bottom - bounds.top
                el_w = bounds.right - bounds.left
                if el_w < 20 or el_h < 12:
                    continue
                ctype = element.CurrentControlType
                # Skip Chrome/Electron outer RootWebArea document containers covering most of the window
                if ctype == module.UIA_DocumentControlTypeId and el_h > win_height * 0.55 and "prompt-textarea" not in name:
                    continue
                composer = any(word in name for word in composer_words)
                if right_side:
                    if bounds.left + bounds.right < win_rect[0] + win_rect[2]:
                        continue
                if composer or (app in ("", "chrome") and element.CurrentHasKeyboardFocus):
                    candidates.append(element)
            except Exception:
                continue

        # Secondary Chrome/ChatGPT fallback: find prompt-textarea / 'Ask ChatGPT' group/custom composer
        if not candidates and ("chatgpt" in app or "chatgpt" in title):
            try:
                all_cond = uia.CreateTrueCondition()
                desc = root.FindAll(module.TreeScope_Descendants, all_cond)
                limit = min(desc.Length, 400)
                for idx in range(limit):
                    element = desc.GetElement(idx)
                    try:
                        if element.CurrentIsOffscreen or not element.CurrentIsEnabled:
                            continue
                        auto_id = (element.CurrentAutomationId or "").lower()
                        el_name = (element.CurrentName or "").lower()
                        if any(w in el_name for w in ignore_words):
                            continue
                        bounds = element.CurrentBoundingRectangle
                        el_h = bounds.bottom - bounds.top
                        el_w = bounds.right - bounds.left
                        if el_w < 80 or not (18 <= el_h <= 260):
                            continue
                        is_prompt_id = auto_id == "prompt-textarea" or "prompt-textarea" in auto_id
                        is_prompt_name = any(w in el_name for w in ("ask chatgpt", "ask anything", "message chatgpt"))
                        # Keep elements in the bottom 60% of Chrome viewport so page headings don't false-match
                        in_lower_half = (bounds.top + bounds.bottom) >= (win_rect[1] + win_rect[3])
                        if is_prompt_id or (is_prompt_name and in_lower_half):
                            candidates.append(element)
                            if is_prompt_id:
                                break
                    except Exception:
                        continue
            except Exception:
                pass

        focused = [element for element in candidates if getattr(element, "CurrentHasKeyboardFocus", False)]
        if len(focused) == 1:
            return hwnd, focused[0]
        if candidates:
            # Prefer prompt-textarea or the lowest composer on screen
            def _score(el):
                try:
                    aid = (el.CurrentAutomationId or "").lower()
                    b = el.CurrentBoundingRectangle
                    return (2 if "prompt-textarea" in aid else 0, (b.top + b.bottom))
                except Exception:
                    return (0, 0)
            candidates.sort(key=_score, reverse=True)
            return hwnd, candidates[0]
        return None

    def handle(self, text):
        # Voice commands and approval replies arrive on separate worker threads.
        import comtypes
        comtypes.CoInitialize()
        try:
            return self._handle(text)
        finally:
            comtypes.CoUninitialize()

    def _handle(self, text):
        import win32gui
        reply = text.lower().strip(" .!?")
        if self.pending and reply in {"yes", "send", "yes send it", "yes, send it", "send it", "no", "cancel", "don't send"}:
            hwnd, element_id, value, title, created = self.pending
            self.pending = None
            if reply in {"no", "cancel", "don't send"}:
                return "I left the draft in place."
            current_target = self._field("")
            field = current_target[1] if current_target and current_target[0] == hwnd else None
            if (not field or tuple(field.GetRuntimeId()) != element_id or time.monotonic() - created > 180 or win32gui.GetForegroundWindow() != hwnd
                    or win32gui.GetWindowText(hwnd) != title or not field.CurrentHasKeyboardFocus
                    or (value and self._value(field) != value)):
                return "The draft or its target changed. I left it unsent."
            import pyautogui
            pyautogui.press("enter")
            return "I pressed Enter in the verified input box."

        request = parse_request(text)
        if not request:
            return None
        app, body = request
        self.pending = None
        if not body:
            return "What would you like me to type?"
        if app:
            if "chatgpt" in app:
                from core.workspace_interaction import browser_interaction_manager
                result = browser_interaction_manager.open_or_focus_chatgpt()
            else:
                from modules.system.app_control import launch_application
                result = launch_application(app)
            if not result.get("success"):
                return result.get("message") or "I could not open the requested application."
        deadline = time.monotonic() + (6 if app else 1)
        while True:
            target = self._field(app, right_side="right side" in text.lower().split("type", 1)[0])
            if target:
                break
            if time.monotonic() >= deadline:
                return "Click the intended input box, then say type into the input box followed by your draft."
            time.sleep(.2)
        hwnd, field = target
        try:
            field.SetFocus()
        except Exception:
            pass

        win_title_low = (win32gui.GetWindowText(hwnd) or "").lower()
        # Chromium web contenteditable boxes often require a real click inside bounds to focus caret
        if not getattr(field, "CurrentHasKeyboardFocus", False) or "chrome" in win_title_low or "chatgpt" in win_title_low:
            try:
                b = field.CurrentBoundingRectangle
                if b.right > b.left and b.bottom > b.top:
                    import pyautogui
                    pyautogui.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
                    time.sleep(0.1)
            except Exception:
                pass

        # Refresh active UIA element after click in case focus moved from wrapper/<p> to editable div
        try:
            import comtypes.client
            module = comtypes.client.GetModule("UIAutomationCore.dll")
            uia = comtypes.client.CreateObject(module.CUIAutomation, interface=module.IUIAutomation)
            focused_now = uia.GetFocusedElement()
            if focused_now and getattr(focused_now, "CurrentHasKeyboardFocus", False):
                ancestor = focused_now
                walker = uia.RawViewWalker
                while ancestor:
                    if uia.CompareElements(ancestor, field):
                        field = focused_now
                        break
                    ancestor = walker.GetParentElement(ancestor)
        except Exception:
            pass

        if hwnd != win32gui.GetForegroundWindow() or not getattr(field, "CurrentHasKeyboardFocus", False):
            return "The input box lost focus. I paused typing."
        import pyperclip
        import pyautogui
        before = self._value(field)
        clipboard = pyperclip.paste()
        pyperclip.copy(body)
        try:
            pyautogui.hotkey("ctrl", "v")
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                current = self._value(field)
                if current and current != before and body in current and hwnd == win32gui.GetForegroundWindow():
                    self.pending = hwnd, tuple(field.GetRuntimeId()), current, win32gui.GetWindowText(hwnd), time.monotonic()
                    return "Your draft is in the input box. Should I send it?"
                time.sleep(.08)
        finally:
            if pyperclip.paste() == body:
                pyperclip.copy(clipboard)
        return "I could not verify the draft in the input box. Please check the field."

    @staticmethod
    def _value(field):
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        try:
            return field.GetCurrentPattern(module.UIA_ValuePatternId).QueryInterface(module.IUIAutomationValuePattern).CurrentValue or ""
        except Exception:
            pass
        try:
            return field.GetCurrentPattern(module.UIA_TextPatternId).QueryInterface(module.IUIAutomationTextPattern).DocumentRange.GetText(-1) or ""
        except Exception:
            pass
        return ""
