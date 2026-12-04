# Windows feature verification, 4 December 2026

Santra on Windows, Python 3.14. Each of the 95 registered command-palette phrases passed its routing assertion. The table records the strongest additional evidence collected for that feature. Some examples use different data or applications from the palette phrase.

Live means a Windows or browser outcome was observed. Local browser means a real Chrome window with a disposable submission endpoint. Runtime means the text command returned a result with microphone and audio playback substituted. Fixture means controlled local data or UI. Adapter means a downstream service or OS effect was simulated.

| Feature | Palette command | Verification | Observed outcome or limit |
|---|---|---|---|
| `open_app` | open notepad | Adapter | Launch, existing-window and process-termination cases with OS calls intercepted. |
| `application.launch` | launch calculator | Adapter | Launch, existing-window and process-termination cases with OS calls intercepted. |
| `close_app` | close notepad | Adapter | Launch, existing-window and process-termination cases with OS calls intercepted. |
| `switch_window` | switch window to Chrome | Live | Switched between Chrome and Antigravity on this desktop. |
| `application.properties` | show properties of Chrome | Adapter | Checked Windows properties, install-directory and browser-settings dispatch. |
| `application.install_dir` | open installation folder of Chrome | Adapter | Checked Windows properties, install-directory and browser-settings dispatch. |
| `application.settings` | open settings for Chrome | Adapter | Checked Windows properties, install-directory and browser-settings dispatch. |
| `application.metadata` | show metadata for Chrome | Live | Read the installed application registry on this PC. |
| `application.status` | is Chrome installed | Live | Read the installed application registry on this PC. |
| `application.list_installed` | list installed applications | Live | Read the installed application registry on this PC. |
| `application.refresh` | refresh installed apps | Fixture | Updated the registry from a changed discovery fixture. |
| `desktop.get_context` | what is my active window | Live | Identified the Chrome foreground window and other visible applications. |
| `desktop.enter_text` | type hello | Live | Read the exact inserted text back in Antigravity and ChatGPT. |
| `desktop.search_in_app` | search for hello in this application | Adapter | Verified the query or replacement and mode passed to the text service. |
| `desktop.replace_selection` | replace selected text with hello | Adapter | Verified the query or replacement and mode passed to the text service. |
| `desktop.send_message` | send this message | Local browser | Counted one submission after switching away, returning and repeating the send command. |
| `open_browser` | open Chrome | Live | Opened Chrome and verified the ChatGPT host in the selected tab. |
| `open_website` | open github.com | Live | Opened Chrome and verified the ChatGPT host in the selected tab. |
| `browser_tab_control` | list tabs | Adapter | Named-tab matching and tab enumeration exercised with a browser fixture. |
| `browser_action` | refresh the page | Adapter | Reload command reached the browser adapter once. |
| `web_search` | search Google for python | Live | Checked the selected Google results URL contained the ChatGPT query. |
| `youtube_search` | search YouTube for jazz | Adapter | Verified provider-specific search destinations and encoding. |
| `site_search` | search GitHub for pandas | Adapter | Verified provider-specific search destinations and encoding. |
| `local_search` | find files named report | Fixture | Found report.py in a temporary selected project. |
| `open_search_result` | open first search result | Adapter | Verified navigation to just the selected available result. |
| `verify_page_loaded` | check if the page loaded | Adapter | Verified the readyState query and handling of a complete document. |
| `write_to_notepad` | write hello in Notepad | Fixture | Compared the document passed to the application launcher with exact dictated text. |
| `media_control` | next track | Adapter | Observed next-track virtual key down and up. Player playback requires a live check. |
| `youtube_control` | pause youtube | Adapter | Checked play/pause dispatch and the failure response when the browser cannot take focus. |
| `spotify_control` | what is playing on Spotify | Adapter | Checked idle playback, pause and profile through a simulated Spotify service. |
| `spotify.playback` | pause Spotify | Adapter | Checked idle playback, pause and profile through a simulated Spotify service. |
| `spotify.playlist` | create a Spotify playlist called Sunday | Adapter | Simulated playlist operations, including confirmation and pinning the approved playlist. |
| `spotify.playlist.delete` | delete Spotify playlist Sunday | Adapter | Simulated playlist operations, including confirmation and pinning the approved playlist. |
| `spotify.playlist.replace` | replace tracks in Spotify playlist Sunday with spotify:track:4uLU6hMCjMI75M1A2tKUQC | Adapter | Simulated playlist operations, including confirmation and pinning the approved playlist. |
| `spotify.account` | show my Spotify profile | Adapter | Checked idle playback, pause and profile through a simulated Spotify service. |
| `list_directory` | list files in current directory | Fixture | Temporary directory listing, file contents, atomic write or indexed lookup checked by filesystem tests. |
| `create_folder` | create folder reports | Fixture | Ran the desktop command against a temporary desktop directory and checked the resulting path. |
| `write_file` | save file notes.txt with content Meeting notes | Fixture | Temporary directory listing, file contents, atomic write or indexed lookup checked by filesystem tests. |
| `read_file` | read file notes.txt | Fixture | Temporary directory listing, file contents, atomic write or indexed lookup checked by filesystem tests. |
| `open_folder` | open downloads | Adapter | Checked standard Windows folder launch. |
| `volume_control` | volume up | Adapter | Exercised volume or screenshot handling in the OS control suite. |
| `take_screenshot` | take a screenshot | Adapter | Exercised volume or screenshot handling in the OS control suite. |
| `lock_pc` | lock computer | Adapter | Checked dispatch using intercepted system calls. Physical power and lock outcomes remain untested. |
| `sleep_pc` | put my computer to sleep | Adapter | Checked dispatch using intercepted system calls. Physical power and lock outcomes remain untested. |
| `restart_pc` | restart computer | Adapter | Checked dispatch using intercepted system calls. Physical power and lock outcomes remain untested. |
| `shutdown_pc` | shutdown computer | Adapter | Checked dispatch using intercepted system calls. Physical power and lock outcomes remain untested. |
| `system_metrics` | show system metrics | Live | Read the requested system state on this PC. |
| `startup_control` | check startup status | Live | Read the requested system state on this PC. |
| `standby_control` | enter standby | Fixture | Local reflex sleep action checked. Hands-free wake and resume on this microphone remain unverified. |
| `run_terminal` | run terminal command git status | Fixture | Ran a simple local command and checked its result. |
| `check_port` | check port 5000 | Live | Read the requested system state on this PC. |
| `switch_project` | switch project to Santra | Fixture | Set and retrieved the selected project from a test registry. |
| `draft_content` | draft an email about the meeting | Fixture | Generated a meeting email with the local template while AI availability was disabled. |
| `explain_concept` | explain binary search | Blocked | The runtime reported that external providers were unavailable for “explain binary search”. No generated answer verified. |
| `calculate_math` | calculate 25 times 4 | Runtime | Received 100, a local time, or an explanation of the available session history. |
| `time_date_query` | what time is it | Runtime | Received 100, a local time, or an explanation of the available session history. |
| `explain_tool_execution` | explain your last action | Runtime | Received 100, a local time, or an explanation of the available session history. |
| `memory_control` | remember my favorite color is blue | Fixture | Saved a memory via the executor and queried a temporary profile for the value. |
| `tell_joke` | tell me a joke | Runtime | Returned nonempty HUD text and called the speech interface after repairing the missing display update. |
| `fun_fact` | tell me a fun fact | Runtime | Returned nonempty HUD text and called the speech interface after repairing the missing display update. |
| `playful_roast` | roast me | Runtime | Returned nonempty HUD text and called the speech interface after repairing the missing display update. |
| `set_personality` | be professional | Fixture | Verified tone changes and local personality command dispatch. |
| `dynamic_help` | what can you do | Runtime | All four requested help phrases returned the local catalogue and called the speech interface. |
| `workspace.launch` | launch study workspace | Adapter | Checked launch sequence, confirmation and recovery with application launch adapters. |
| `power.scheme` | show power plan | Live | Read the requested system state on this PC. |
| `battery.status` | what is my battery percentage | Live | Read the requested system state on this PC. |
| `screen.analyze` | analyze my screen | Fixture | Verified capture, OCR, accessible-control extraction, follow-up and failure handling on known inputs. |
| `screen.explain` | explain the second point on my screen | Fixture | Verified capture, OCR, accessible-control extraction, follow-up and failure handling on known inputs. |
| `files.create` | create a file called notes.txt on desktop | Fixture | Ran the desktop command against a temporary desktop directory and checked the resulting path. |
| `files.search` | find file notes.txt | Fixture | Temporary directory listing, file contents, atomic write or indexed lookup checked by filesystem tests. |
| `files.open` | open file notes.txt | Adapter | Resolved notes.txt in a temporary project and checked the path passed to the OS. |
| `project.inspect` | inspect current project | Fixture | Executed against a temporary project with a local index. |
| `ai.get_providers` | list ai providers | Runtime | Listed configured provider metadata or read cache statistics. |
| `ai.update_provider` | set ollama provider model to llama3 | Fixture | Used temporary provider settings and cache. Verified persisted model change and cache handler responses. |
| `ai.cache_stats` | show ai cache stats | Runtime | Listed configured provider metadata or read cache statistics. |
| `ai.clear_cache` | clear ai cache | Fixture | Used temporary provider settings and cache. Verified persisted model change and cache handler responses. |
| `ai.forget_cache` | forget cached response for pandas | Fixture | Used temporary provider settings and cache. Verified persisted model change and cache handler responses. |
| `panel_visibility` | show your panel | Fixture | Qt HUD and panel controller tests checked visibility and dispatch. |
| `typing.start` | start voice typing | Fixture | Voice typing lifecycle, formatted input, corrections and insertion safeguards exercised. Audio capture was simulated. |
| `typing.stop` | stop voice typing | Fixture | Voice typing lifecycle, formatted input, corrections and insertion safeguards exercised. Audio capture was simulated. |
| `typing.pause` | pause voice typing | Fixture | Voice typing lifecycle, formatted input, corrections and insertion safeguards exercised. Audio capture was simulated. |
| `typing.resume` | resume voice typing | Fixture | Voice typing lifecycle, formatted input, corrections and insertion safeguards exercised. Audio capture was simulated. |
| `typing.feed_speech` | dictate hello world | Fixture | Voice typing lifecycle, formatted input, corrections and insertion safeguards exercised. Audio capture was simulated. |
| `typing.correct` | undo last insertion | Fixture | Voice typing lifecycle, formatted input, corrections and insertion safeguards exercised. Audio capture was simulated. |
| `message.prepare` | prepare a message saying hello | Adapter | Checked approval state, refusal after target change, chat/email keyboard dispatch, and cancellation with virtual controls. |
| `message.approve_send` | approve sending the message | Adapter | Checked approval state, refusal after target change, chat/email keyboard dispatch, and cancellation with virtual controls. |
| `message.cancel` | cancel message draft | Adapter | Checked approval state, refusal after target change, chat/email keyboard dispatch, and cancellation with virtual controls. |
| `project.scan` | scan current project | Fixture | Executed against a temporary project with a local index. |
| `project.explain` | explain current project | Fixture | Executed against a temporary project with a local index. |
| `project.search_code` | search project code for main | Fixture | Ran the router and executor against temporary project files and checked results or file contents. |
| `project.find_symbol` | find symbol main | Fixture | Ran the router and executor against temporary project files and checked results or file contents. |
| `project.find_dependencies` | find dependencies of config | Fixture | Ran the router and executor against temporary project files and checked results or file contents. |
| `project.create_file` | create project file example.py with content print(1) | Fixture | Ran the router and executor against temporary project files and checked results or file contents. |
| `project.patch_file` | patch project file example.py replacing alpha with beta | Fixture | Ran the router and executor against temporary project files and checked results or file contents. |
| `project.rollback_patch` | rollback project patch PATCH_ID | Fixture | Ran the router and executor against temporary project files and checked results or file contents. |

## Commands from the reported failures

| Command | What was verified |
|---|---|
| Split Chrome and Integrity, side-by-side. | The scoped recognition alias reached the local layout handler. Windows reported Chrome on the left and Antigravity on the right. |
| Split Chrome, and Antigravity, side by side. | Both real window rectangles matched the requested halves. With two Chrome windows, Santra requested a window title. |
| Split in sideby side. | The text entry point proposed Chrome and Antigravity and accepted “No” to cancel. |
| Close chatbox. Open Antigravity chats. | Issued separately. Each reported the observed state of the Agent panel toggle. |
| Edit the message to Rahul Chaudhary. | The Antigravity right-side composer returned the exact replacement through UI Automation TextPattern. Its ValuePattern still held the old text. |
| Delete Raul Chaudhary message. | Left the differently spelled “Rahul Chaudhary.” draft in place and requested clarification. |
| Delete that message. Delete. | Read back the cleared composer. The filesystem handler was bypassed. |
| Send that. | A disposable Chrome page counted one submission. A repeated request left the count at one. An independent Chrome check changed the field after approval preparation and verified that the alternate message handler withheld Enter. |
| Type ‘System update scheduled.’ into my open ChatGPT tab | Verified the selected chatgpt.com tab, exact text and unchanged tab count. “No” left the draft in place. |

During a repeat Chrome edit test, a selection shortcut produced an unexpected character and Santra stopped the edit. Chrome fields exposing a writable accessibility value now use that interface for replacement. Three consecutive replacements returned the exact requested text on the local page. Clearing and a subsequent approved submission also passed.

## Release checks still open

- Record real microphone sessions with Indian-accent English, background noise, interruptions and wake-word recovery. Listen to the actual spoken feedback and verify the HUD text during those sessions.
- Check voice-only recovery with users who rely on assistive input, including ambiguous window titles, an inaccessible field, a changed draft and overlapping speech. Check HUD placement on narrow screens and performance across an extended session.
- Validate connected-provider answers, Spotify account and playback effects, live notebooks and the hardware effects marked above in a disposable release environment.
- Only the local browser page accepted a test submission. The real ChatGPT test draft was left unsent.
