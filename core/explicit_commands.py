"""Explicit desktop command forms whose verbs also occur in unrelated commands."""
import re

REASONING_PREFIX = re.compile(r"^(?:(?:hey )?santra[, ]+)?(?:(?:api|search|reason)\s*[:*]+\s*|reason with nemotron\b[, :]*)(?P<prompt>.+)$", re.I | re.S)

_IDE = r"(?:anti[- ]?gravity|integravity)"
_CHAT = r"(?:chats?|chat ?(?:box|panel|bot|board|window)|agent panel)"
_PANEL = re.compile(
    rf"(?:(?P<verb>open|show|expand|bring up|close|clues|hide|collapse|dismiss) )?"
    rf"(?:the |my )?(?:{_IDE}(?:'s)? )?(?:right[- ]side )?{_CHAT}"
    rf"(?: (?:in|on|of|for) {_IDE})?", re.I)

# Each named capture is passed unchanged to the existing execution handler.
_COMMANDS = (
    (r"(?:snap|slide|move|put|place|change) (?:the )?(?P<target>chrome|antigravity)(?: window)? (?:on|to|in) (?:the )?(?P<side>left|right)(?:[- ]?(?:side|half))?(?: of (?:the |my )?screen)?", "desktop.position", "position"),
    (r"(?:switch|change) to antigravity(?: and (?:make it )?half(?: screen)?)? and (?:slide|move|put|snap) (?:the )?chrome (?:on|to) (?:the )?left(?:[- ]?(?:side|half))?", "desktop.split", "split"),
    (r"(?:put|place|slide|snap|move) (?:the )?chrome (?:on |to )?(?:the )?left(?:[- ]?(?:side|half))? and (?:(?:put|place|slide|snap|move) )?(?:the )?antigravity (?:on |to )?(?:the )?right(?:[- ]?(?:side|half))?", "desktop.split", "split"),
    (r"what (?:are|is) (?:your|ur) capabilities|what can you do", "help", "show_help"),
    (r"open (?:my open )?chat\s*gpt(?: tab)? (?:in|on) (?:a |the )?chrome(?: tab| window)?", "browser.open_chatgpt", "open"),
    (r"search for (?P<query>.+?) in (?P<browser>chrome)", "web_search", "search"),
    (r"what (?:apps|applications|windows) are open", "desktop.list_windows", "list"),
    (r"(?:switch|change) to (?:the )?(?P<target>antigravity|chrome)(?: window)?", "desktop.switch_window", "switch"),
    (r"(?P<action>start|stop|pause|resume) voice typing", "typing.{action}", None),
    (r"open (?:chrome|browser) for page inspection", "open_browser", "inspect_browser"),
    (r"what is (?:my active window|this app)", "desktop.get_context", None),
    (r"find (?:the )?file (?!in project\b)(?P<query>.+)", "file_management.search", "search_files"),
    (r"open (?:the )?file (?P<target>.+)", "file_access", "open_file"),
    (r"write (?P<text>.+?) (?:in|into|to) notepad[.!?]?", "write_to_notepad", "write_to_notepad"),
    (r"save file (?P<filename>.+?) with content (?P<content>.+)", "file_management.create_file", "create_file"),
    (r"find files named (?P<query>.+)", "local_search", "search_files"),
    (r"check (?:whether|if) the page (?:has )?loaded", "verify_page_loaded", None),
    (r"run terminal command (?P<target>.+)", "terminal_execute", "run_command"),
    (r"set (?P<provider_id>[a-z0-9_-]+) provider model to (?P<model>[a-z0-9_./:-]+)", "ai.update_provider", None),
    (r"explain (?:the )?(?:second|first|third|next) point on my screen", "screen.explain", None),
    (r"dictate (?P<text>.+)", "typing.feed_speech", None),
    (r"(?P<command>delete last word|undo last sentence|undo last insertion)", "typing.correct", None),
    (r"(?:prepare a message saying |draft (?:a )?message:\s*)(?P<text>.+)", "message.prepare", None),
    (r"cancel (?:the )?message draft", "message.cancel", None),
    (r"approve sending the message", "message.approve_send", None),
    (r"(?P<action>scan|explain|inspect) (?:the |my )?current project", "project.{action}", None),
    (r"search project code for (?P<query>.+)", "project.search_code", None),
    (r"find symbol (?P<symbol_name>.+)", "project.find_symbol", None),
    (r"find dependencies of (?P<module_name>.+)", "project.find_dependencies", None),
    (r"create (?:a )?project file (?P<file_path>.+?) with content (?P<content>.+)", "project.create_file", None),
    (r"patch project file (?P<file_path>.+?) replacing (?P<target_content>.+?) with (?P<replacement_content>.+)", "project.patch_file", None),
    (r"rollback project patch (?P<patch_id>[\w-]+)", "project.rollback_patch", None),
    (r"create (?:a )?spotify playlist (?:called |named )?(?P<playlist_name>.+)", "spotify_control", "create_playlist"),
    (r"(?:delete|remove) (?:the )?spotify playlist (?P<playlist_name>.+)", "spotify_control", "delete_playlist"),
    (r"replace tracks in spotify playlist (?P<playlist_name>.+?)(?: with (?P<tracks>spotify:track:.+))?", "spotify_control", "replace_playlist"),
    (r"show (?:my )?spotify profile", "spotify_control", "profile"),
    (r"show metadata for (?P<target>.+)", "application.metadata", "metadata"),
    (r"switch window to (?P<target>.+)", "window_control", "switch"),
    (r"switch project to (?P<target>.+)", "project_control", "switch_project"),
    (r"(?:check|show) startup status", "system_control", "startup_status"),
    (r"open (?:the )?first search result", "follow_up", "open_result_index"),
    (r"(?:show|get) (?:my )?ai cache stats", "ai.cache_stats", None),
    (r"forget cached response for (?P<query>.+)", "ai.forget_cache", None),
    (r"remember (?:that )?(?P<target>my .+)", "memory_control", "save"),
    (r"draft an email about (?P<target>.+)", "content_generation", "draft_email"),
    (r"explain (?:your|the) last action", "explain_tool_execution", "explain"),
)


def explicit_command(text):
    phrase = re.sub(r"^(?:hey\s+)?(?:santra|jarvis)\b[, :]+", "", text.strip(), flags=re.I)
    panel_phrase = re.sub(r"[,\s]+", " ", phrase.strip(" .!?")).strip()
    if re.fullmatch(r"split (?:them |the windows )?(?:in )?side[- ]?by[- ]?side", panel_phrase, re.I):
        return dict(intent="desktop.split", action="split", confirm_pair=True, confidence=1.0, raw_text=text)
    # Limit the heard-as "integrity" alias to a two-window layout request.
    if re.fullmatch(rf"(?:split|arrange) (?:the )?chrome and (?:the )?(?:{_IDE}|integrity)(?: (?:in )?side[- ]?by[- ]?side)?", panel_phrase, re.I):
        return dict(intent="desktop.split", action="split", confidence=1.0, raw_text=text)
    panel = _PANEL.fullmatch(panel_phrase)
    if panel:
        verb = (panel["verb"] or "").lower()
        return dict(intent="desktop.agent_panel", action="set_visibility", confidence=1.0,
                    verb=("ask" if not verb else "show" if verb in {"open", "show", "expand", "bring up"} else "hide"),
                    raw_text=text)
    for pattern, name, action in _COMMANDS:
        match = re.fullmatch(pattern, phrase, re.IGNORECASE)
        if not match:
            match = re.fullmatch(pattern, phrase.rstrip(".!?"), re.IGNORECASE)
        if match:
            args = {key: value for key, value in match.groupdict().items() if value is not None}
            intent = name.format(action=args.pop("action", "").lower())
            if intent == "screen.explain":
                args["query"] = phrase
            if action == "open_result_index":
                args["target"] = "1"
            if intent == "message.approve_send":
                args["user_utterance"] = phrase
            return dict(intent=intent, action=action or intent, confidence=1.0, raw_text=text, **args)
    return None
