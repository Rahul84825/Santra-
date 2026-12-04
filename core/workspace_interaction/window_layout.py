"""Place visible Windows applications and control Antigravity's Agent panel."""
import time

from .application_manager import application_manager


def agent_panel(hwnd, visible):
    import comtypes
    from .chrome_accessibility import ChromeWindow
    comtypes.CoInitialize()
    try:
        window = ChromeWindow(hwnd)
        controls = [c for c in window.controls(window.api.UIA_CheckBoxControlTypeId)
                    if c.CurrentName.startswith("Toggle Agent") and not c.CurrentIsOffscreen]
        if len(controls) != 1:
            return {"success": False, "message": "Antigravity did not expose its Agent panel switch."}
        toggle = controls[0].GetCurrentPattern(window.api.UIA_TogglePatternId).QueryInterface(window.api.IUIAutomationTogglePattern)
        if toggle.CurrentToggleState != int(visible):
            toggle.Toggle()
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            try:
                for control in window.controls(window.api.UIA_CheckBoxControlTypeId):
                    if control.CurrentName.startswith("Toggle Agent") and control.GetCurrentPropertyValue(window.api.UIA_ToggleToggleStatePropertyId) == int(visible):
                        return {"success": True, "message": "Antigravity chat is open." if visible else "Antigravity chat is closed."}
            except comtypes.COMError:
                # Opening the panel can replace the accessibility tree mid-read.
                pass
            time.sleep(.05)
        return {"success": False, "message": "Antigravity did not change its Agent panel state."}
    finally:
        comtypes.CoUninitialize()


def run_layout(intent, node, chosen=None):
    import win32api, win32con, win32gui
    if intent == "desktop.split" and node.get("confirm_pair") and not (chosen or {}).get("confirmed"):
        return {"success": False, "message": "Split Chrome on the left and Antigravity on the right?",
                "choices": [("yes", {"confirmed": True})]}
    verb = (chosen or {}).get("panel_verb", node.get("verb", "")).lower()
    if intent == "desktop.agent_panel" and verb == "ask":
        return {"success": False, "message": "Open or close the Antigravity chat box?",
                "choices": [(v, {"panel_verb": v}) for v in ("open", "close")]}
    requests = ([("chrome", "left"), ("antigravity", "right")] if intent == "desktop.split"
                else [(node.get("target") or "antigravity", node.get("side"))])
    targets = []
    for name, side in requests:
        result = application_manager.switch_visible_window(name.lower(), (chosen or {}).get(name.lower()))
        if not result["success"]:
            if result.get("choices"):
                result["choices"] = [(label, {**(chosen or {}), name.lower(): identity})
                                     for label, identity in result["choices"]]
            return result
        targets.append((name, side, result["hwnd"]))
    if intent == "desktop.agent_panel":
        return agent_panel(targets[0][2], verb in {"open", "show"})
    monitor = win32api.MonitorFromWindow(targets[0][2], win32con.MONITOR_DEFAULTTONEAREST)
    left, top, right, bottom = win32api.GetMonitorInfo(monitor)["Work"]
    middle = (left + right) // 2
    placed = []
    for name, side, hwnd in targets:
        x, end = (left, middle) if side.lower() == "left" else (middle, right)
        if win32gui.GetWindowPlacement(hwnd)[1] == win32con.SW_SHOWMAXIMIZED:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetWindowPos(hwnd, 0, x, top, end-x, bottom-top, win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE)
        if win32gui.GetWindowRect(hwnd) != (x, top, end, bottom):
            return {"success": False, "message": " ".join(placed + [f"{name} did not fit the {side} half."])}
        placed.append(f"Placed {name} on the {side} half.")
    return {"success": True, "message": " ".join(placed)}
