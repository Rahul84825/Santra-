"""Voice drafts bound to a verified Windows UI Automation text field."""
import re
import time

_COMMAND = re.compile(
    r"^(?:(?P<launch>open|launch)\s+)?(?:(?P<app>chrome(?:\s+chatgpt)?|chatgpt(?:\s+in\s+chrome)?|antigravity)"
    r"\s*[, ]*(?:and\s+)?(?:on (?:the )?right side (?:in (?:the )?chat\s?box )?)?)?"
    r"type\s+(?:(?:in|into)\s+(?:the |this )?(?:input box|chat\s?box|text field)\s*[:,]?\s*)?(?P<body>.+)$", re.I | re.S)


def parse_request(text):
    match = _COMMAND.fullmatch(text.strip())
    if not match:
        return None
    app = (match["app"] or "").lower()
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
        import win32gui
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        uia = comtypes.client.CreateObject(module.CUIAutomation, interface=module.IUIAutomation)
        hwnd = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(hwnd).lower()
        if app and ("antigravity" if app == "antigravity" else "chatgpt" if "chatgpt" in app else "chrome") not in title:
            return None
        root = uia.ElementFromHandle(hwnd)
        condition = uia.CreatePropertyCondition(module.UIA_ControlTypePropertyId, module.UIA_EditControlTypeId)
        edits = root.FindAll(module.TreeScope_Descendants, condition)
        candidates = []
        for idx in range(edits.Length):
            element = edits.GetElement(idx)
            if element.CurrentIsPassword or element.CurrentIsOffscreen or not element.CurrentIsEnabled:
                continue
            name = f"{element.CurrentName} {element.CurrentAutomationId}".lower()
            composer = any(word in name for word in ("prompt", "chat input", "ask anything", "message", "ask a question", "ask follow"))
            if any(word in name for word in ("address and search", "omnibox", "search tabs")):
                continue
            if right_side:
                bounds = element.CurrentBoundingRectangle
                left, _, right, _ = win32gui.GetWindowRect(hwnd)
                if bounds.left + bounds.right < left + right:
                    continue
            if composer or (app in ("", "chrome") and element.CurrentHasKeyboardFocus):
                candidates.append(element)
        focused = [element for element in candidates if element.CurrentHasKeyboardFocus]
        if len(focused) == 1:
            return hwnd, focused[0]
        if len(candidates) == 1:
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
                    or self._value(field) != value):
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
        field.SetFocus()
        if hwnd != win32gui.GetForegroundWindow() or not field.CurrentHasKeyboardFocus:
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
                if current != before and body in current and hwnd == win32gui.GetForegroundWindow():
                    self.pending = hwnd, tuple(field.GetRuntimeId()), current, win32gui.GetWindowText(hwnd), time.monotonic()
                    return "Your draft is in the input box. Should I send it?"
                time.sleep(.05)
        finally:
            if pyperclip.paste() == body:
                pyperclip.copy(clipboard)
        return "I could not verify the draft in the input box. Please check the field."

    @staticmethod
    def _value(field):
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        try:
            return field.GetCurrentPattern(module.UIA_ValuePatternId).QueryInterface(module.IUIAutomationValuePattern).CurrentValue
        except Exception:
            return field.GetCurrentPattern(module.UIA_TextPatternId).QueryInterface(module.IUIAutomationTextPattern).DocumentRange.GetText(-1)
