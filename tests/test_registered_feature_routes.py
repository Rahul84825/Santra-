import unittest

from core.ai.intelligence_router import intelligence_router
from core.tool_registry import tool_registry
from ui.panels.command_palette_dialog import CommandPaletteDialog


# Expected public router result for each editable palette command.
ROUTES = dict(line.split(maxsplit=1) for line in '''open_app OPEN_APP open
application.launch OPEN_APP open
close_app CLOSE_APP close
switch_window WINDOW_CONTROL switch
application.properties APPLICATION.PROPERTIES open_properties
application.install_dir APPLICATION.INSTALL_DIR open_install_dir
application.settings APPLICATION.SETTINGS open_settings
application.metadata APPLICATION.METADATA metadata
application.status APPLICATION.STATUS is_installed
application.list_installed APPLICATION.LIST_INSTALLED list_all
application.refresh APPLICATION.REFRESH refresh
desktop.get_context DESKTOP.GET_CONTEXT desktop.get_context
desktop.enter_text GUI_TYPE_TEXT type_into_input_box
desktop.search_in_app DESKTOP_INTERACTION.SEARCH_APP search_in_app
desktop.replace_selection DESKTOP_INTERACTION.REPLACE_SELECTION replace_selection
desktop.send_message DESKTOP_INTERACTION.SEND_MESSAGE send_message
open_browser OPEN_APP open
open_website BROWSER_ACTION open_url
browser_tab_control BROWSER_TAB_CONTROL list_tabs
browser_action BROWSER_TAB_CONTROL reload_page
web_search WEB_SEARCH search
youtube_search WEB_SEARCH search
site_search WEB_SEARCH search
local_search LOCAL_SEARCH search_files
open_search_result FOLLOW_UP open_result_index
verify_page_loaded VERIFY_PAGE_LOADED verify_page_loaded
write_to_notepad WRITE_TO_NOTEPAD write_to_notepad
media_control MEDIA_CONTROL next_track
youtube_control YOUTUBE_CONTROL play_pause
spotify_control SPOTIFY_CONTROL current_track
spotify.playback SPOTIFY_CONTROL pause
spotify.playlist SPOTIFY_CONTROL create_playlist
spotify.playlist.delete SPOTIFY_CONTROL delete_playlist
spotify.playlist.replace SPOTIFY_CONTROL replace_playlist
spotify.account SPOTIFY_CONTROL profile
list_directory FS_LIST_DIRECTORY list_directory
create_folder FS_CREATE_FOLDER create_folder
write_file FILE_MANAGEMENT.CREATE_FILE create_file
read_file FS_READ_FILE read_file
open_folder FILE_ACCESS open_folder
volume_control SYSTEM_CONTROL volume_up
take_screenshot SCREENSHOT take_screenshot
lock_pc SYSTEM_CONTROL lock_pc
sleep_pc SYSTEM_CONTROL sleep_pc
restart_pc SYSTEM_CONTROL restart_pc
shutdown_pc SYSTEM_CONTROL shutdown_pc
system_metrics SYSTEM_CONTROL metrics
startup_control SYSTEM_CONTROL startup_status
standby_control SYSTEM_CONTROL enter_standby
run_terminal TERMINAL_EXECUTE run_command
check_port TERMINAL_EXECUTE check_port
switch_project PROJECT_CONTROL switch_project
draft_content CONTENT_GENERATION draft_email
explain_concept informational_question explain
calculate_math MATH_CALCULATION calculate
time_date_query LOCAL_REFLEX local_reflex
explain_tool_execution EXPLAIN_TOOL_EXECUTION explain
memory_control MEMORY_CONTROL save
tell_joke SOCIAL_HUMOR tell_joke
fun_fact SOCIAL_HUMOR fun_fact
playful_roast SOCIAL_HUMOR roast
set_personality SOCIAL_PERSONALITY set_tone
dynamic_help HELP show_help
workspace.launch WORKSPACE.LAUNCH launch
power.scheme POWER_CONTROL report
battery.status SYSTEM_TELEMETRY battery_info
screen.analyze SCREEN_ANALYSIS capture_screen_context
screen.explain SCREEN.EXPLAIN screen.explain
files.create FS_CREATE_FILE create_file
files.search FILE_MANAGEMENT.SEARCH search_files
files.open FILE_ACCESS open_file
project.inspect PROJECT.INSPECT project.inspect
ai.get_providers AI_MANAGEMENT.LIST_PROVIDERS list_providers
ai.update_provider AI.UPDATE_PROVIDER ai.update_provider
ai.cache_stats AI.CACHE_STATS ai.cache_stats
ai.clear_cache AI_MANAGEMENT.CLEAR_CACHE clear_cache
ai.forget_cache AI.FORGET_CACHE ai.forget_cache
panel_visibility SHOW_PANEL show_panel
typing.start TYPING.START typing.start
typing.stop TYPING.STOP typing.stop
typing.pause TYPING.PAUSE typing.pause
typing.resume TYPING.RESUME typing.resume
typing.feed_speech TYPING.FEED_SPEECH typing.feed_speech
typing.correct TYPING.CORRECT typing.correct
message.prepare MESSAGE.PREPARE message.prepare
message.approve_send MESSAGE.APPROVE_SEND message.approve_send
message.cancel MESSAGE.CANCEL message.cancel
project.scan PROJECT.SCAN project.scan
project.explain PROJECT.EXPLAIN project.explain
project.search_code PROJECT.SEARCH_CODE project.search_code
project.find_symbol PROJECT.FIND_SYMBOL project.find_symbol
project.find_dependencies PROJECT.FIND_DEPENDENCIES project.find_dependencies
project.create_file PROJECT.CREATE_FILE project.create_file
project.patch_file PROJECT.PATCH_FILE project.patch_file
project.rollback_patch PROJECT.ROLLBACK_PATCH project.rollback_patch'''.splitlines())


class RegisteredFeatureRoutes(unittest.TestCase):
    def test_every_registered_tool_has_an_executable_phrase(self):
        self.assertEqual(set(ROUTES), {tool.name for tool in tool_registry.list_all_tools()})
        for tool, expected in ROUTES.items():
            with self.subTest(tool=tool):
                phrase = CommandPaletteDialog.TOOL_DISPATCH_PHRASES[tool]
                result = intelligence_router.route(phrase)
                self.assertEqual(f"{result.intent} {result.action}", expected)

class RegisteredFeatureExecution(unittest.TestCase):
    def test_project_operations_use_selected_project(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from core.project_intelligence.context_engine import ProjectContextEngine
        from core.project_intelligence.file_engineer import FileEngineer
        from modules.system.executor import CommandExecutor

        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            (root / "main.py").write_text("import config\ndef main(): pass\n")
            executor = CommandExecutor()
            engine = ProjectContextEngine(str(Path(tmp) / "index.db"))
            journal = FileEngineer(str(Path(tmp) / "journal.jsonl"))

            def run(phrase):
                req = intelligence_router.route(phrase)
                result = executor.execute({**req.entities, "intent": req.intent.lower(), "action": req.action})
                self.assertTrue(result["success"], result)
                return result["data"]

            with patch.object(executor.project_registry, "get_current_project", return_value={"path": str(root)}), \
                 patch("core.project_intelligence.project_context_engine", engine), \
                 patch("core.project_intelligence.file_engineer", journal):
                self.assertTrue(run("find symbol main")["matches"])
                self.assertTrue(run("find dependencies of config")["dependencies"])
                self.assertTrue(run("search project code for main")["matches"])
                run("create project file hello.txt with content Alpha")
                self.assertEqual((root / "hello.txt").read_text(), "Alpha")
                change = run("patch project file hello.txt replacing Alpha with Beta")
                self.assertEqual((root / "hello.txt").read_text(), "Beta")
                self.assertTrue(run("search project code for Beta")["matches"])
                run("rollback project patch " + change["patch_id"])
                self.assertEqual((root / "hello.txt").read_text(), "Alpha")

    def test_draft_must_reach_the_field_before_approval(self):
        from unittest.mock import Mock
        from core.interaction.message_workflow import MessageWorkflowManager
        ctx, entry = Mock(), Mock()
        ctx.get_current_context.return_value.foreground_app = "Editor"
        manager = MessageWorkflowManager(context_service=ctx, entry_service=entry)
        req = intelligence_router.route("Draft message: System update scheduled.")
        self.assertEqual(req.entities["text"], "System update scheduled.")
        entry.enter_text.return_value = {"success": True, "requires_focus": True, "message": "Focus field",
                                         "pending_intent": {"intent": "desktop_interaction.await_focus"}}
        self.assertTrue(manager.prepare_message(req.entities["text"])["requires_focus"])
        self.assertIsNone(manager.get_draft())
        self.assertFalse(manager.process_approval_response("approve sending the message")["sent"])
        entry.enter_text.return_value = {"success": True, "target": "Editor"}
        from unittest.mock import patch
        with patch.object(manager, "_verified_field", return_value=(7, (1,), "Editor")):
            self.assertTrue(manager.prepare_message(req.entities["text"])["requires_approval"])
        self.assertFalse(entry.enter_text.call_args.kwargs["submit"])

    def test_browser_opens_only_the_requested_available_result(self):
        from unittest.mock import Mock, patch
        from core.os.browser_manager import BrowserManager
        browser = BrowserManager()
        browser.cdp = Mock()
        with patch.object(browser, "open_url", return_value={"success": True}) as open_url:
            browser.cdp.evaluate_script.return_value = {"success": False}
            self.assertFalse(browser.open_search_result(0)["success"])
            open_url.assert_not_called()
            browser.cdp.evaluate_script.return_value = {"success": True, "value": ["https://example.org/a", "https://example.org/b"]}
            self.assertTrue(browser.open_search_result(1)["success"])
            open_url.assert_called_once_with("https://example.org/b")

    def test_replacing_playlist_pins_approved_target(self):
        from unittest.mock import Mock, patch
        from modules.system.executor import CommandExecutor
        executor = CommandExecutor()
        req = intelligence_router.route(CommandPaletteDialog.TOOL_DISPATCH_PHRASES["spotify.playlist.replace"])
        with patch("modules.spotify.spotify_service") as spotify:
            spotify.is_connected.return_value = True
            spotify.find_playlist_by_name.return_value = Mock(id="playlist-1", name="Sunday")
            spotify.replace_playlist_tracks.return_value = {"success": True}
            pending = executor.execute(req.entities)
            self.assertTrue(pending["pending_confirmation"])
            spotify.replace_playlist_tracks.assert_not_called()
            self.assertTrue(executor.execute(pending, confirm=True)["success"])
            spotify.find_playlist_by_name.assert_called_once()
            spotify.replace_playlist_tracks.assert_called_once_with("playlist-1", req.entities["tracks"].split())

    def test_power_commands_require_confirmation_and_call_the_requested_adapter(self):
        from unittest.mock import patch
        from modules.system.executor import CommandExecutor
        executor = CommandExecutor()
        for tool in ("sleep_pc", "restart_pc", "shutdown_pc"):
            with self.subTest(tool=tool), patch("modules.system.system_control." + tool, return_value=(True, tool)) as action:
                req = intelligence_router.route(CommandPaletteDialog.TOOL_DISPATCH_PHRASES[tool])
                node = {**req.entities, "intent": req.intent.lower(), "action": req.action}
                self.assertTrue(executor.execute(node)["pending_confirmation"])
                action.assert_not_called()
                self.assertTrue(executor.execute(node, confirm=True)["success"])
                action.assert_called_once_with()

    def test_notepad_opens_document_containing_exact_dictation(self):
        from pathlib import Path
        import tempfile
        from unittest.mock import patch
        from modules.files.file_control import open_text_document
        req = intelligence_router.route("write System update scheduled. in Notepad")
        self.assertEqual(req.intent, "WRITE_TO_NOTEPAD")
        with tempfile.TemporaryDirectory() as tmp, patch.object(tempfile, "tempdir", tmp), patch("subprocess.Popen") as launch:
            import os
            if os.name != "nt":
                self.skipTest("Windows Notepad integration")
            result = open_text_document(req.entities["text"])
            self.assertTrue(result["success"])
            self.assertEqual(Path(result["file_path"]).read_text(), "System update scheduled.")
            launch.assert_called_once_with(["notepad.exe", result["file_path"]])
