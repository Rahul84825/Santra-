"""Inspect Chrome's native tab strip and verify the selected page without debugging flags."""
import time
from urllib.parse import urlsplit


class ChromeWindow:
    def __init__(self, hwnd):
        import comtypes.client
        self.hwnd = hwnd
        self.api = comtypes.client.GetModule("UIAutomationCore.dll")
        self.uia = comtypes.client.CreateObject(self.api.CUIAutomation, interface=self.api.IUIAutomation)
        self.root = self.uia.ElementFromHandle(hwnd)

    def controls(self, kind):
        condition = self.uia.CreatePropertyCondition(self.api.UIA_ControlTypePropertyId, kind)
        elements = self.root.FindAll(self.api.TreeScope_Descendants, condition)
        return [elements.GetElement(i) for i in range(elements.Length)]

    def tabs(self):
        tabs = self.controls(self.api.UIA_TabItemControlTypeId)
        # Web apps can expose their own tab lists inside the page.
        tabs = [t for t in tabs if t.CurrentAutomationId.startswith("view_")]
        if not tabs:
            raise RuntimeError("Chrome did not expose its tab strip to Windows accessibility.")
        return tabs

    def select(self, tab):
        pattern = tab.GetCurrentPattern(self.api.UIA_SelectionItemPatternId)
        pattern.QueryInterface(self.api.IUIAutomationSelectionItemPattern).Select()
        if not tab.GetCurrentPropertyValue(self.api.UIA_SelectionItemIsSelectedPropertyId):
            raise RuntimeError("Chrome did not select the requested tab.")

    def address_bar(self):
        for edit in self.controls(self.api.UIA_EditControlTypeId):
            if edit.CurrentAutomationId.startswith("view_") and edit.CurrentName == "Address and search bar":
                return edit
        raise RuntimeError("Chrome did not expose the selected tab address.")

    def selected_url(self):
        edit = self.address_bar()
        value = edit.GetCurrentPropertyValue(self.api.UIA_ValueValuePropertyId)
        if edit.CurrentHasKeyboardFocus:
            # The user may be editing the address. Read the committed page instead.
            for doc in self.controls(self.api.UIA_DocumentControlTypeId):
                if doc.CurrentAutomationId == "RootWebArea" and not doc.CurrentIsOffscreen:
                    url = doc.GetCurrentPropertyValue(self.api.UIA_ValueValuePropertyId)
                    if url:
                        return url
            raise RuntimeError("Chrome did not expose the loaded page address.")
        if not value:
            return "chrome://newtab/"
        return value if "://" in value else "https://" + value

    def identity(self):
        tab = next(t for t in self.tabs() if t.GetCurrentPropertyValue(self.api.UIA_SelectionItemIsSelectedPropertyId))
        return self.hwnd, tuple(tab.GetRuntimeId()), self.selected_url()


def is_chatgpt(url):
    page = urlsplit(url)
    return page.scheme == "https" and page.hostname in ("chatgpt.com", "chat.openai.com")


def open_verified_chatgpt(manager, choice=None):
    import win32gui
    from modules.system.gui_interactor import focus_window_by_hwnd
    windows = [w for w in manager.detect_chrome_windows() if w["title"] and w["process_name"] == "chrome.exe"]
    matches = []
    try:
        for window in windows:
            chrome = ChromeWindow(window["hwnd"])
            tabs = chrome.tabs()
            selected = next(t for t in tabs if t.GetCurrentPropertyValue(chrome.api.UIA_SelectionItemIsSelectedPropertyId))
            try:
                for tab in tabs:
                    chrome.select(tab)
                    if is_chatgpt(chrome.selected_url()):
                        matches.append((chrome, tab, chrome.identity()))
            finally:
                chrome.select(selected)
        if choice is not None:
            if matches:
                matches = [item for item in matches if item[2] == choice]
                if not matches:
                    raise RuntimeError("The selected ChatGPT conversation changed.")
            else:
                windows = [w for w in windows if (w["hwnd"], w["pid"], w["title"]) == choice]
                if not windows:
                    raise RuntimeError("The selected Chrome window or conversation changed.")
        if len(matches) > 1:
            choices = [(tab.CurrentName, identity) for _, tab, identity in matches]
            return {"success": False, "choices": choices, "message": "Which ChatGPT tab: " + " or ".join(t for t, _ in choices) + "?"}
        if matches:
            chrome, tab, expected = matches[0]
            focus_window_by_hwnd(chrome.hwnd)
            chrome.select(tab)
            identity = chrome.identity()
            if win32gui.GetForegroundWindow() == chrome.hwnd and identity == expected:
                return {"success": True, "hwnd": chrome.hwnd, "identity": identity, "message": "Activated your ChatGPT tab in Chrome."}
        else:
            if len(windows) > 1:
                choices = [(w["title"], (w["hwnd"], w["pid"], w["title"])) for w in windows]
                return {"success": False, "choices": choices, "message": "Which Chrome window: " + " or ".join(t for t, _ in choices) + "?"}
            if windows:
                focus_window_by_hwnd(windows[0]["hwnd"])
                if win32gui.GetForegroundWindow() != windows[0]["hwnd"]:
                    raise RuntimeError("Windows did not foreground the Chrome window.")
            opened = manager.app_mgr.open_chatgpt_in_chrome()
            if not opened.get("success"):
                return opened
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                hwnd = win32gui.GetForegroundWindow()
                if (not windows or hwnd == windows[0]["hwnd"]) and any(w["hwnd"] == hwnd for w in manager.detect_chrome_windows()):
                    try:
                        identity = ChromeWindow(hwnd).identity()
                        if is_chatgpt(identity[2]):
                            return {"success": True, "hwnd": hwnd, "identity": identity, "message": "Opened ChatGPT in Chrome."}
                    except (RuntimeError, StopIteration):
                        pass
                time.sleep(.2)
    except Exception as error:
        return {"success": False, "message": f"Could not inspect or select the Chrome tab: {error}"}
    return {"success": False, "message": "I could not verify ChatGPT as the selected tab in the foreground Chrome window."}
