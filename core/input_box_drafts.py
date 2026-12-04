"""Voice drafts bound to a verified Windows UI Automation text field."""
import re
import time
import threading

VERIFIED_WRITING = "I verified the text in the editor."

_COMMAND = re.compile(
    r"^(?:(?P<launch>open|launch)\s+)?(?:(?P<app>chrome(?:\s+chat\s*gpt)?|chat\s*gpt(?:\s+(?:in|on)\s+chrome)?|antigravity)"
    r"\s*[, ]*(?:and\s+)?(?:on (?:the )?right side (?:in (?:the )?chat\s?box )?)?)?"
    r"type\s+(?:(?:in|into)\s+(?:the |this )?(?:input box|chat\s?box|text field)\s*[:,]?\s*)?(?P<body>.+)$", re.I | re.S)


def parse_request(text):
    text = re.sub(r"^(?:hey\s+)?(?:santra|jarvis)\b[, :]+", "", text.strip(), flags=re.I)
    if re.fullmatch(r"type (?:in|into) (?:the |this )?(?:input box|chat\s?box|text field)[.,!?]?", text, re.I):
        return "", ""
    named = re.fullmatch(r"open ([\w .-]+?) and (?:write|type) (.+?) into its focused field[.!?]?", text, re.I | re.S)
    if named:
        return "field in " + named[1].lower().strip(), unquote(named[2])
    document = re.fullmatch(r"(?:open )?(?:my |the )?(notepad|onenote|notebook|antigravity)(?:\s+and|,)?\s+(?:type|write)\s+(.+)", text, re.I | re.S)
    if document and document[1].lower() in {"notepad", "onenote", "notebook"}:
        return document[1].lower(), unquote(document[2])
    chat = re.fullmatch(r"(?:write|type) (.+?) (?:in|into) (?:the )?(?:antigravity(?:'s)? (?:right[- ]side )?chat(?: ?box)?|(?:right[- ]side )?chat ?box in antigravity)[.!?]?", text, re.I | re.S)
    if chat:
        return "antigravity", unquote(chat[1])
    editor = r"(?:the |my )?(?:(?:open|current|middle|active|file) )?(?:file|editor)(?: in antigravity)?"
    if document and document[1].lower() == "antigravity":
        payload = re.fullmatch(rf"(.+?)\s+in(?:to)? {editor}[.!?]?", document[2], re.I | re.S)
        if not payload:
            payload = re.fullmatch(rf"in(?:to)? {editor}[:,]?\s+(.+)", document[2], re.I | re.S)
        if payload:
            return "antigravity editor", unquote(payload[1])
        text = "antigravity type " + document[2]
    targeted = re.fullmatch(rf"(?:write|type) (.+?) (?:in|into) ({editor}|(?:the )?(?:focused field|focused input|notebook cell|focused cell))[.!?]?", text, re.I | re.S)
    if targeted:
        destination = targeted[2].lower()
        if "antigravity" in destination or "field" in destination or "input" in destination or "cell" in destination:
            return ("antigravity editor" if "antigravity" in destination else "focused field"), unquote(targeted[1])
    suffix = re.fullmatch(r"type\s+(.+?)\s+(?:into|in)\s+(?:my |the )?(?:open )?chat\s*gpt tab[.!?]?", text, re.I | re.S)
    if suffix:
        text = "chatgpt type " + suffix[1]
    right = re.fullmatch(r"type\s+(.+?)\s+(?:into|in) (?:the )?chat\s?box on the right[.!?]?", text, re.I | re.S)
    if right:
        text = "type into the input box " + right[1]
    current = re.fullmatch(r"type\s+(.+?)\s+in this app[.!?]?", text, re.I | re.S)
    if current and not re.match(r"type\s+(?:in|into)\b", text, re.I):
        text = "type into the input box " + current[1]
    match = _COMMAND.fullmatch(text)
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
    if app == "antigravity":
        body = re.sub(r"\s+in(?:to)? (?:the )?(?:right[- ]side chat\s?box|chat\s?box on the right)[.!?]?$", "", body, flags=re.I)
    if not app:
        body = re.sub(r"\s+in this app[.!?]?$", "", body, flags=re.I)
    return app, unquote(body)


def unquote(body):
    body = body.strip()
    pairs = {"(": ")", "'": "'", '"': '"', "\u2018": "\u2019", "\u201c": "\u201d"}
    if body and body[0] in pairs and body.endswith(pairs[body[0]]):
        body = body[1:-1]
    return body


def draft_action(text):
    phrase = re.sub(r"^(?:(?:hey )?(?:santra|jarvis)[, :]+)?(?:please )?", "", text.strip(), flags=re.I)
    clean = phrase.lower().rstrip(" .!?")
    if clean.startswith("delete "):
        clean = re.sub(r"[.!?, ]+delete$", "", clean)
    if re.fullmatch(r"send (?:the |this |that )?(?:message|draft) in (?:the |this )?chat ?box", clean):
        return "current", ()
    if re.fullmatch(r"(?:send|sedn|submit) (?:(?:this|that|the|my|last) (?:chat )?(?:message|msg|draft)|it|that|this)", clean):
        return "send", ()
    if re.fullmatch(r"(?:clear|delete|erase|remove) (?:it|(?:the |that |this |my )?(?:message|msg|draft|chat ?box|input box|text in the (?:chat|input) ?box))", clean):
        return "clear", ()
    named = re.fullmatch(r"(?:delete|erase|remove|clear) (?!file\b|folder\b|directory\b)(.+?) (?:message|msg|draft)", clean)
    if named:
        return "clear_named", (unquote(named[1]),)
    match = re.fullmatch(r"(?:edit|change|rewrite|replace) (?:it|(?:this |that |the |my )?(?:message|draft)) (?:to say|to|with|as) (.+)", phrase, re.I | re.S)
    if match:
        return "edit", (unquote(match[1]),)
    match = re.fullmatch(r"replace (.+?) with (.+?) in (?:the |my |that )?(?:message|draft)[.!?]?", phrase, re.I | re.S)
    if match:
        return "replace", (unquote(match[1]), unquote(match[2]))
    if re.fullmatch(r"(?:chat\s*)?box\s*,\s*.+", phrase, re.I | re.S):
        return "fragment", ()
    return None


def contains_insertion(before, after, body, selected=""):
    """Verify insertion at any caret while allowing repeated characters near it."""
    if after is None:
        return False
    if selected:
        start = before.find(selected)
        while start >= 0:
            if after == before[:start] + body + before[start + len(selected):]:
                return True
            start = before.find(selected, start + 1)
        return False
    if len(after) != len(before) + len(body):
        return False
    prefix = next((i for i, ch in enumerate(before) if ch != after[i]), len(before))
    start = after.find(body, max(0, prefix - len(body)), prefix + len(body))
    while 0 <= start <= prefix:
        if after[:start] + after[start + len(body):] == before:
            return True
        start = after.find(body, start + 1, prefix + len(body))
    return False


class InputBoxDrafts:
    def __init__(self):
        self.pending = None
        self.remembered = None
        self.choice = None
        self.lock = threading.Lock()

    def remember_choices(self, choices, resume):
        # Store plain window/tab identities; UIA elements belong to their worker's COM apartment.
        self.choice = choices, resume, time.monotonic()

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
        if "santra" in title and "holographic hud" in title:
            return None
        if app == "antigravity" and "antigravity" not in title:
            return None
        root = uia.ElementFromHandle(hwnd)
        if app == "focused field":
            field = uia.GetFocusedElement()
            if field and field.CurrentIsEnabled and not field.CurrentIsPassword and not field.CurrentIsOffscreen:
                value = field.GetCurrentPattern(module.UIA_ValuePatternId)
                is_text = field.CurrentControlType in {module.UIA_EditControlTypeId, module.UIA_DocumentControlTypeId} or field.CurrentAriaRole in {"textbox", "searchbox", "combobox"}
                if is_text and "address and search" not in field.CurrentName.lower() and value and not value.QueryInterface(module.IUIAutomationValuePattern).CurrentIsReadOnly:
                    ancestor = field
                    while ancestor:
                        if uia.CompareElements(ancestor, root):
                            return hwnd, field
                        ancestor = uia.RawViewWalker.GetParentElement(ancestor)
        win_rect = win32gui.GetWindowRect(hwnd)
        win_height = max(1, win_rect[3] - win_rect[1])

        condition = uia.CreateOrCondition(
            uia.CreatePropertyCondition(module.UIA_ControlTypePropertyId, module.UIA_EditControlTypeId),
            uia.CreatePropertyCondition(module.UIA_ControlTypePropertyId, module.UIA_DocumentControlTypeId),
        )
        condition = uia.CreateOrCondition(condition, uia.CreatePropertyCondition(module.UIA_ControlTypePropertyId, module.UIA_ComboBoxControlTypeId))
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
                value = element.GetCurrentPattern(module.UIA_ValuePatternId)
                if value and value.QueryInterface(module.IUIAutomationValuePattern).CurrentIsReadOnly:
                    continue
                name = f"{element.CurrentName or ''} {element.CurrentAutomationId or ''}".lower()
                if any(word in name for word in ignore_words):
                    continue
                bounds = element.CurrentBoundingRectangle
                el_h = bounds.bottom - bounds.top
                el_w = bounds.right - bounds.left
                if app != "antigravity editor" and (el_w < 20 or el_h < 12):
                    continue
                ctype = element.CurrentControlType
                if app == "antigravity editor":
                    if ctype == module.UIA_EditControlTypeId:
                        ancestor = element
                        while ancestor:
                            if ancestor.CurrentAutomationId == "workbench.parts.editor":
                                if "edit-context" in element.CurrentClassName or "inputarea" in element.CurrentClassName:
                                    candidates.append(element)
                                break
                            ancestor = uia.RawViewWalker.GetParentElement(ancestor)
                    continue
                if app in {"notepad", "onenote", "focused field"}:
                    if element.CurrentHasKeyboardFocus and (ctype == module.UIA_EditControlTypeId or
                            element.CurrentAriaRole == "textbox" or
                            (ctype == module.UIA_DocumentControlTypeId and element.CurrentFrameworkId != "Chrome")):
                        candidates.append(element)
                    continue
                # Skip Chrome/Electron outer RootWebArea document containers covering most of the window
                if ctype == module.UIA_DocumentControlTypeId and el_h > win_height * 0.55 and "prompt-textarea" not in name:
                    continue
                composer = any(word in name for word in composer_words) or "work with chatgpt" in name
                if right_side:
                    if bounds.left + bounds.right < win_rect[0] + win_rect[2]:
                        continue
                if ((app or right_side) and composer) or (not app and element.CurrentHasKeyboardFocus):
                    candidates.append(element)
            except Exception:
                continue

        # Secondary Chrome/ChatGPT fallback: find prompt-textarea / 'Ask ChatGPT' group/custom composer
        if not candidates and "chatgpt" in app:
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
        if len(candidates) == 1:
            return hwnd, candidates[0]
        return None

    def handle(self, text):
        # Voice commands and approval replies arrive on separate worker threads.
        import comtypes
        comtypes.CoInitialize()
        try:
            with self.lock:
                return self._handle(text)
        finally:
            comtypes.CoUninitialize()

    def _handle(self, text):
        reply = re.sub(r"^(?:hey )?(?:santra|jarvis)\b[, :]+", "", text.strip(), flags=re.I).lower().strip(" .!?")
        if self.choice:
            choices, resume, started = self.choice
            self.choice = None
            if time.monotonic() - started < 60:
                if reply in {"no", "cancel"}:
                    return "Cancelled."
                labels = [label.lower() for label, _ in choices]
                for index, (label, value) in enumerate(choices):
                    ordinals = ("first", "second", "third")
                    by_title = reply in {f"the {label.lower()}", label.lower()}
                    if by_title and labels.count(label.lower()) > 1:
                        self.remember_choices(choices, resume)
                        return "Those titles are identical. Which number in the list?"
                    if by_title or reply == str(index + 1) or (
                            index < len(ordinals) and reply in {ordinals[index], "the " + ordinals[index]}):
                        return resume(value)
        action = draft_action(text)
        if self.pending and reply in {"no", "cancel", "don't send"}:
            self.remembered, self.pending = self.pending, None
            return "I left the draft in place."
        if self.pending and reply in {"yes", "send", "yes send it", "yes, send it"}:
            action = ("approve", ())
        if action:
            return self._manage_draft(*action)

        request = parse_request(text)
        if not request:
            return None
        app, body = request
        self.remembered = self.pending = None
        return self._insert(app, body, text)

    def _manage_draft(self, action, args):
        import win32gui
        import pyautogui
        if action == "fragment":
            return "I heard part of a command. Say type into the input box, followed by your text."
        if action == "current" or (action in {"clear", "clear_named", "edit", "replace", "send"} and not (self.pending or self.remembered)):
            target = self._field("")
            self.pending = self.remembered = None
            if target:
                hwnd, field = target
                label = f"{field.CurrentName} {field.CurrentAutomationId}".lower()
                value = self._value(field)
                if value and value.strip() and any(word in label for word in ("message", "chat", "prompt", "ask anything")):
                    self.pending = hwnd, tuple(field.GetRuntimeId()), value, self._identity(hwnd, field), time.monotonic(), ""
                    if action in {"current", "send"}:
                        return "I found the text in the focused chat box. Should I send it?"
            if not self.pending:
                self.remember_choices([("Antigravity", "antigravity"), ("ChatGPT", "chatgpt")],
                                      lambda app: self._read_chat(app, action, args))
                return "Which chat contains the draft: Antigravity or ChatGPT?"

        draft = self.pending or self.remembered
        if not draft:
            return "I have no verified chat draft. Focus its composer and say send the message in this chat box."
        hwnd, element_id, value, identity, created, app = draft
        self.pending = self.remembered = None
        if action == "approve" and time.monotonic() - created > 180:
            return "Approval expired. I left the draft unsent."
        if win32gui.GetForegroundWindow() != hwnd:
            from modules.system.gui_interactor import focus_window_by_hwnd
            if not win32gui.IsWindow(hwnd) or not focus_window_by_hwnd(hwnd):
                return "I could not return to the draft window. I left it unsent."
        target = self._field(app, right_side=app == "antigravity")
        field = target[1] if target and target[0] == hwnd else None
        def active():
            return (win32gui.GetForegroundWindow() == hwnd and field.CurrentHasKeyboardFocus
                    and tuple(field.GetRuntimeId()) == element_id and self._identity(hwnd, field) == identity)
        if not field or not active() or self._value(field) != value:
            return "The draft or its target changed. I left it unsent."
        if action == "clear_named" and value.strip(" .!?").casefold() != args[0].strip(" .!?").casefold():
            self.remembered = draft
            return "That name does not match the text in this draft. Say delete this draft to clear it."
        if action in {"send", "approve"}:
            pyautogui.press("enter")
            deadline = time.monotonic() + 2
            while active() and time.monotonic() < deadline:
                if self._value(field) in ("", "\n"):
                    return "I pressed Enter once and verified that the composer cleared."
                time.sleep(.06)
            return "I pressed Enter once. I could not verify that the composer cleared."
        replacement = args[0] if action == "edit" else ""
        if action == "replace":
            old, new = args
            if not old or value.count(old) != 1:
                self.remembered = draft
                return "I could not identify one exact occurrence in the draft. The message is unchanged."
            replacement = value.replace(old, new, 1)
        self.remembered = draft
        if not active():
            return "The draft lost focus before replacement."
        import win32process
        import psutil
        if psutil.Process(win32process.GetWindowThreadProcessId(hwnd)[1]).name().lower() == "chrome.exe":
            import comtypes.client
            api = comtypes.client.GetModule("UIAutomationCore.dll")
            try:
                writable = field.GetCurrentPattern(api.UIA_ValuePatternId).QueryInterface(api.IUIAutomationValuePattern)
            except Exception:
                writable = None
        else:
            writable = None
        if writable and not writable.CurrentIsReadOnly:
            if not active() or self._value(field) != value:
                return "The chat field changed before editing."
            writable.SetValue(replacement)
        else:
            failure = self._replace_selected_draft(field, value, replacement, active)
            if failure:
                return failure
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline and win32gui.GetForegroundWindow() == hwnd:
            # Web editors can replace their UIA node while processing an edit.
            target = self._field(app, right_side=app == "antigravity")
            if not target or target[0] != hwnd:
                time.sleep(.06)
                continue
            field = target[1]
            if not field.CurrentHasKeyboardFocus or self._identity(hwnd, field) != identity:
                break
            current = self._value(field)
            if current == replacement or (not replacement and current == "\n"):
                self.remembered = None
                if not replacement:
                    return "I cleared the chat draft."
                self.pending = hwnd, tuple(field.GetRuntimeId()), replacement, identity, time.monotonic(), app
                return "I verified the edited draft. Should I send it?"
            time.sleep(.06)
        return "I could not verify the edit. I left the message unsent."

    def _replace_selected_draft(self, field, value, replacement, active):
        import pyautogui
        import pyperclip
        clipboard = pyperclip.paste()
        owned = None
        try:
            if not active() or self._value(field) != value:
                return "The chat field changed before editing."
            pyautogui.hotkey("ctrl", "a")
            if not active() or self._value(field) != value:
                return "The chat field changed before editing."
            import win32clipboard
            sequence = win32clipboard.GetClipboardSequenceNumber()
            pyautogui.hotkey("ctrl", "c")
            deadline = time.monotonic() + 1
            while win32clipboard.GetClipboardSequenceNumber() == sequence and time.monotonic() < deadline:
                time.sleep(.03)
            if win32clipboard.GetClipboardSequenceNumber() == sequence or not active():
                return "I could not verify the selected draft. The text is unchanged."
            owned = pyperclip.paste()
            if owned.replace("\r\n", "\n") != value.replace("\r\n", "\n"):
                return "The selection did not match the entire draft. The text is unchanged."
            if not active() or self._value(field) != value:
                return "The chat field changed before editing."
            if replacement:
                pyperclip.copy(replacement)
                owned = replacement
                if not active():
                    return "The draft lost focus before replacement."
                pyautogui.hotkey("ctrl", "v")
            else:
                pyautogui.press("backspace")
        finally:
            if owned is not None and pyperclip.paste() == owned:
                pyperclip.copy(clipboard)

    def _read_chat(self, app, action, args, choice=None):
        from core.workspace_interaction import application_manager, browser_interaction_manager
        result = (application_manager.switch_visible_window(app, choice) if app == "antigravity"
                  else browser_interaction_manager.open_or_focus_chatgpt(choice))
        if not result["success"]:
            if result.get("choices"):
                self.remember_choices(result["choices"], lambda selected: self._read_chat(app, action, args, selected))
            return result["message"]
        target = self._field(app, right_side=app == "antigravity")
        if not target or target[0] != result["hwnd"]:
            return "I could not identify the composer in that window."
        hwnd, field = target
        field.SetFocus()
        value = self._value(field)
        identity = self._identity(hwnd, field)
        if result.get("identity") and result["identity"] != identity:
            return "The selected conversation changed while I was reading the draft."
        if not field.CurrentHasKeyboardFocus or not value or not value.strip():
            return "I could not verify a nonempty, focused composer in that chat."
        self.pending = hwnd, tuple(field.GetRuntimeId()), value, identity, time.monotonic(), app
        if action in {"current", "send"}:
            return f"I found this draft: {value[:100]}. Should I send it?"
        return self._manage_draft(action, args)

    def _insert(self, app, body, text, choice=None):
        import win32gui
        if not body:
            return "What would you like me to type?"
        if app == "antigravity" and not re.search(r"chat\s?box|right[- ]side|antigravity(?:'s)? chat\b", text, re.I):
            self.remember_choices([("file editor", "antigravity editor"), ("chat box", "antigravity")],
                                  lambda destination: self._insert(destination, body, "right-side chat box"))
            return "Where in Antigravity: the file editor or the chat box?"
        if app == "chrome":
            self.remember_choices([("address bar", "address"), ("ChatGPT composer", "chatgpt")],
                                  lambda destination: self._insert(destination, body, text))
            return "Where in Chrome: the address bar or the ChatGPT composer?"
        if app == "notebook":
            from core.workspace_interaction import application_manager
            windows = [w for w in application_manager.get_application_windows("") if w["title"] and
                       re.search(r"onenote|jupyter|\.ipynb\b|\bnotebook\b", w["title"], re.I)]
            if choice is None and len(windows) > 1:
                choices = [(w["title"], (w["hwnd"], w["pid"], w["title"])) for w in windows]
                self.remember_choices(choices, lambda selected: self._insert(app, body, text, selected))
                return "Which notebook: " + " or ".join(title for title, _ in choices) + "?"
            if not windows:
                return "Which notebook app? Say open OneNote and write your text, or focus a notebook cell and say write your text into the notebook cell."
            result = application_manager.switch_visible_window("", choice, windows)
            if not result["success"]:
                return result["message"]
            app = "focused field"
        expected_hwnd = win32gui.GetForegroundWindow()
        expected_identity = None
        if app and app != "focused field":
            if app in {"chatgpt", "chrome chatgpt"}:
                from core.workspace_interaction import browser_interaction_manager
                result = browser_interaction_manager.open_or_focus_chatgpt(choice)
            else:
                from core.workspace_interaction import application_manager
                if app.startswith("field in "):
                    app_name = app.removeprefix("field in ")
                else:
                    app_name = "chrome" if app == "address" else app.split()[0]
                if not choice and not any(w["title"] for w in application_manager.get_application_windows(app_name)):
                    from modules.system.app_control import launch_application
                    started = launch_application(app_name)
                    if not started.get("success"):
                        return started["message"]
                    deadline = time.monotonic() + 5
                    while not any(w["title"] for w in application_manager.get_application_windows(app_name)) and time.monotonic() < deadline:
                        time.sleep(.15)
                result = application_manager.switch_visible_window(app_name, choice)
            if not result.get("success"):
                if result.get("choices"):
                    self.remember_choices(result["choices"], lambda selected: self._insert(app, body, text, selected))
                return result.get("message") or "I could not open the requested application."
            expected_hwnd = result.get("hwnd")
            expected_identity = result.get("identity")
            if app.startswith("field in "):
                app = "focused field"
        if app == "antigravity":
            from core.workspace_interaction.window_layout import agent_panel
            panel = agent_panel(expected_hwnd, True)
            if not panel["success"]:
                return panel["message"]
        if app == "address":
            from core.workspace_interaction.chrome_accessibility import ChromeWindow
            chrome = ChromeWindow(expected_hwnd)
            address = chrome.address_bar()
            address.SetFocus()
            if not address.CurrentHasKeyboardFocus or win32gui.GetForegroundWindow() != expected_hwnd:
                return "Chrome did not focus its address bar."
            value = address.GetCurrentPattern(chrome.api.UIA_ValuePatternId).QueryInterface(chrome.api.IUIAutomationValuePattern)
            value.SetValue(body)
            if value.CurrentValue == body and address.CurrentHasKeyboardFocus and win32gui.GetForegroundWindow() == expected_hwnd:
                return "The text is in the Chrome address bar."
            return "I could not verify the text in the Chrome address bar."
        deadline = time.monotonic() + (12 if app else 1)
        if expected_hwnd and app in ("", "focused field") and "antigravity" in win32gui.GetWindowText(expected_hwnd).lower():
            editor = self._field("antigravity editor")
            if editor and editor[0] == expected_hwnd and editor[1].CurrentHasKeyboardFocus:
                app = "antigravity editor"
        while True:
            right_side = app == "antigravity" or text.lower().rstrip(".!?").endswith("chat box on the right")
            target = self._field(app, right_side=right_side)
            if target and (not expected_hwnd or target[0] == expected_hwnd):
                break
            if time.monotonic() >= deadline:
                return "Windows accessibility could not identify a unique editable field in the requested window. Click the intended input box and repeat the draft."
            time.sleep(.2)
        hwnd, field = target
        identity = self._identity(hwnd, field)
        if expected_identity and identity != expected_identity:
            return "The selected ChatGPT tab changed. I paused typing."
        try:
            field.SetFocus()
        except Exception:
            pass

        # Chromium web contenteditable boxes often require a real click inside bounds to focus caret
        antigravity_composer = "antigravity" in win32gui.GetWindowText(hwnd).lower() and field.CurrentName == "Message input"
        if hwnd == win32gui.GetForegroundWindow() and (antigravity_composer or not getattr(field, "CurrentHasKeyboardFocus", False)):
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
        caret_before = self._editor_position(hwnd) if app == "antigravity editor" and before == "" else None
        writing = app in {"antigravity editor", "notepad", "onenote", "focused field"}
        if not app:
            descriptor = f"{field.CurrentName} {field.CurrentAutomationId}".lower()
            writing = not any(hint in descriptor for hint in ("message", "prompt", "chat", "ask anything"))
        if before is None:
            return "Windows accessibility could not read the value of this input box."
        selected = self._selection(field) if writing and before else ""
        if not writing and before == body:
            self.pending = hwnd, tuple(field.GetRuntimeId()), body, identity, time.monotonic(), app
            return "Your exact draft is already in the input box. Should I send it?"
        # Chromium exposes the placeholder paragraph in an empty contenteditable as one LF.
        if not writing and before not in ("", "\n"):
            return "The input box already contains a different draft. I left it in place."
        def still_focused():
            return (hwnd == win32gui.GetForegroundWindow() and field.CurrentHasKeyboardFocus
                    and self._identity(hwnd, field) == identity)

        clipboard = pyperclip.paste()
        pyperclip.copy(body)
        try:
            if not still_focused():
                return "The input box lost focus. I paused typing."
            pyautogui.hotkey("ctrl", "v")
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                current = self._value(field)
                if writing and contains_insertion(before, current, body, selected) and still_focused():
                    return VERIFIED_WRITING
                if not writing and current == body and still_focused():
                    self.pending = hwnd, tuple(field.GetRuntimeId()), current, identity, time.monotonic(), app
                    return "Your draft is in the input box. Should I send it?"
                time.sleep(.08)
            if caret_before and self._value(field) == "" and self._editor_position(hwnd) not in (None, caret_before):
                if still_focused() and pyperclip.paste() == body:
                    return self._verify_editor_paste(hwnd, body, clipboard, still_focused)
        finally:
            if pyperclip.paste() == body:
                pyperclip.copy(clipboard)
        return "I could not verify the draft in the input box. Please check the field."

    def _verify_editor_paste(self, hwnd, body, clipboard, still_in_file):
        """Read back the inserted range when Monaco exposes only its caret through UIA."""
        import pyautogui
        import pyperclip
        import win32api, win32con
        # Chromium distinguishes physical Shift and the extended cursor key.
        win32api.keybd_event(win32con.VK_LSHIFT, 0x2A, 0, 0)
        try:
            for offset in range(0, len(body), 32):
                if not still_in_file():
                    return "The editor changed during verification."
                for _ in body[offset:offset+32]:
                    win32api.keybd_event(win32con.VK_LEFT, 0x4B, win32con.KEYEVENTF_EXTENDEDKEY, 0)
                    win32api.keybd_event(win32con.VK_LEFT, 0x4B, win32con.KEYEVENTF_EXTENDEDKEY | win32con.KEYEVENTF_KEYUP, 0)
        finally:
            win32api.keybd_event(win32con.VK_LSHIFT, 0x2A, win32con.KEYEVENTF_KEYUP, 0)
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline and still_in_file() and "selected" not in (self._editor_position(hwnd) or ""):
            time.sleep(.05)
        if still_in_file() and "selected" in (self._editor_position(hwnd) or ""):
            pyperclip.copy("")
            pyautogui.hotkey("ctrl", "c")
            copied = pyperclip.paste()
            deadline = time.monotonic() + 1
            while not copied and time.monotonic() < deadline and still_in_file():
                time.sleep(.04)
                copied = pyperclip.paste()
            if still_in_file():
                pyautogui.press("right")
                if copied.replace("\r\n", "\n") == body.replace("\r\n", "\n"):
                    if pyperclip.paste() == copied:
                        pyperclip.copy(clipboard)
                    return "I verified the text in the file editor."
            if pyperclip.paste() == copied:
                pyperclip.copy(clipboard)
        return "I could not verify the inserted text in the file editor."

    @staticmethod
    def _selection(field):
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        try:
            pattern = field.GetCurrentPattern(module.UIA_TextPatternId).QueryInterface(module.IUIAutomationTextPattern)
            ranges = pattern.GetSelection()
            return ranges.GetElement(0).GetText(-1) if ranges.Length == 1 else ""
        except Exception:
            return ""

    @staticmethod
    def _editor_position(hwnd):
        from core.workspace_interaction.chrome_accessibility import ChromeWindow
        window = ChromeWindow(hwnd)
        return next((button.CurrentName for button in window.controls(window.api.UIA_ButtonControlTypeId)
                     if re.match(r"Ln \d+, Col \d+", button.CurrentName)), None)

    @staticmethod
    def _identity(hwnd, field):
        import win32gui, win32process, psutil
        from core.workspace_interaction.chrome_accessibility import ChromeWindow
        if psutil.Process(win32process.GetWindowThreadProcessId(hwnd)[1]).name().lower() == "chrome.exe":
            return ChromeWindow(hwnd).identity()
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        uia = comtypes.client.CreateObject(module.CUIAutomation, interface=module.IUIAutomation)
        ancestor = field
        while ancestor:
            if "editor-instance" in ancestor.CurrentClassName.split():
                return hwnd, tuple(ancestor.GetRuntimeId()), ancestor.CurrentName.removesuffix(", preview")
            if ancestor.CurrentControlType == module.UIA_DocumentControlTypeId and ancestor.CurrentName:
                return hwnd, tuple(ancestor.GetRuntimeId()), ancestor.CurrentName
            ancestor = uia.RawViewWalker.GetParentElement(ancestor)
        return hwnd, win32gui.GetWindowText(hwnd)

    @staticmethod
    def _value(field):
        import comtypes.client
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        # Antigravity's contenteditable exposes a stale ValuePattern after paste.
        # Its TextPattern reads the current document, including a newly cleared draft.
        if field.CurrentName == "Message input":
            try:
                return field.GetCurrentPattern(module.UIA_TextPatternId).QueryInterface(module.IUIAutomationTextPattern).DocumentRange.GetText(-1) or ""
            except Exception:
                return None
        try:
            return field.GetCurrentPattern(module.UIA_ValuePatternId).QueryInterface(module.IUIAutomationValuePattern).CurrentValue or ""
        except Exception:
            pass
        try:
            return field.GetCurrentPattern(module.UIA_TextPatternId).QueryInterface(module.IUIAutomationTextPattern).DocumentRange.GetText(-1) or ""
        except Exception:
            pass
        return None
