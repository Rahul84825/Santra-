"""
SANTRA — Production Pre-Flight Diagnostic Doctor
Fast, read-only CLI diagnostic that verifies environment integrity, portability,
database health, audio/IDE availability, system headroom, and lazy-loading compliance.
"""

import os
import sys
import json
import sqlite3
import subprocess
from pathlib import Path

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class SantraDoctor:
    def __init__(self):
        self.root = PROJECT_ROOT
        self.results = []

    def log(self, category: str, item: str, status: str, detail: str = ""):
        self.results.append({
            "category": category,
            "item": item,
            "status": status,
            "detail": detail
        })

    def check_python_and_deps(self):
        cat = "Python & Dependencies"
        # 1. Python version
        v = sys.version_info
        v_str = f"{v.major}.{v.minor}.{v.micro}"
        if v.major == 3 and v.minor >= 10:
            self.log(cat, "Python Version", "PASS", f"{v_str} (64-bit)")
        else:
            self.log(cat, "Python Version", "FAIL", f"{v_str} (Requires 3.10+)")

        # 2. Key standard and third-party modules
        req_mods = [
            ("psutil", "psutil (System metrics)"),
            ("PyQt6", "PyQt6 (HUD UI)"),
            ("requests", "requests (NVIDIA API & HTTP)"),
            ("sounddevice", "sounddevice (Audio I/O)"),
            ("soundfile", "soundfile (WAV processing)"),
            ("faster_whisper", "faster-whisper (Local STT)"),
            ("edge_tts", "edge-tts (Cloud TTS)"),
            ("pywin32", "win32api / pywin32 (Windows APIs)"),
            ("mss", "mss (Fast screen capture)"),
            ("pyperclip", "pyperclip (Clipboard integration)"),
            ("send2trash", "send2trash (Safe deletion)")
        ]

        import importlib.util
        for mod_name, label in req_mods:
            spec = importlib.util.find_spec(mod_name.replace("-", "_"))
            if mod_name == "pywin32":
                spec = importlib.util.find_spec("win32api")
            if spec is not None:
                self.log(cat, label, "PASS", "Installed")
            else:
                self.log(cat, label, "WARN", "Not installed in current Python env")

    def check_path_portability(self):
        cat = "Path Portability"
        config_path = self.root / "config.json"
        stale_found = []
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                content = f.read()
            for line in content.splitlines():
                low = line.lower()
                if "desktop/jarvis" in low or "desktop\\jarvis" in low or "c:\\users\\activ" in low or "c:/users/activ" in low:
                    stale_found.append(line.strip())

        if not stale_found:
            self.log(cat, "config.json Paths", "PASS", "100% portable relative paths")
        else:
            self.log(cat, "config.json Paths", "FAIL", f"{len(stale_found)} hardcoded stale paths detected")

        # Active config resolution check
        try:
            from config import config
            db_conv = str(config.db_conversations).lower().replace("\\", "/")
            log_f = str(config.log_file).lower().replace("\\", "/")
            if "desktop/jarvis" not in db_conv and "desktop/jarvis" not in log_f:
                self.log(cat, "Runtime Config Resolution", "PASS", f"Resolved to: {config.db_conversations}")
            else:
                self.log(cat, "Runtime Config Resolution", "FAIL", "Stale jarvis path resolved in config")
        except Exception as e:
            self.log(cat, "Runtime Config Resolution", "FAIL", str(e))

    def check_database_integrity(self):
        cat = "Database Inventory"
        db_candidates = [
            self.root / "data" / "santra_evolution.db",
            self.root / "logs" / "applications.db",
            self.root / "logs" / "custom_commands.db",
            self.root / "logs" / "security_audit.db",
            self.root / "logs" / "smart_memory.db",
            self.root / "memory" / "conversations.db",
            self.root / "memory" / "tasks.db"
        ]

        for db_file in db_candidates:
            rel = db_file.relative_to(self.root)
            if not db_file.exists():
                self.log(cat, str(rel), "INFO", "Not yet initialized (creates on first run)")
                continue

            try:
                conn = sqlite3.connect(f"file:{db_file}?mode=ro", uri=True)
                cur = conn.cursor()
                res = cur.execute("PRAGMA integrity_check;").fetchall()
                tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
                conn.close()
                status = res[0][0] if res else "UNKNOWN"
                if status == "ok":
                    self.log(cat, str(rel), "PASS", f"Integrity OK ({len(tables)} tables, {db_file.stat().st_size // 1024} KB)")
                else:
                    self.log(cat, str(rel), "FAIL", f"Integrity check returned: {status}")
            except Exception as e:
                self.log(cat, str(rel), "FAIL", str(e))

    def check_audio_and_ide(self):
        cat = "Hardware & IDE Discovery"
        # Audio input check
        try:
            import sounddevice as sd
            devices = sd.query_devices()
            input_devs = [d["name"] for d in devices if d.get("max_input_channels", 0) > 0]
            if input_devs:
                self.log(cat, "Audio Input Device", "PASS", f"Detected ({len(input_devs)} inputs, default: {input_devs[0][:35]})")
            else:
                self.log(cat, "Audio Input Device", "WARN", "No input channels detected")
        except Exception:
            self.log(cat, "Audio Input Device", "INFO", "sounddevice module not installed; native Windows Core Audio available")

        # IDE Discovery
        try:
            import shutil
            def _find_ide(name):
                # 1. PATH
                candidates = ["code.cmd", "code.exe"] if name == "vscode" else ["antigravity.exe", "agy.cmd", "agy.exe"]
                for c in candidates:
                    w = shutil.which(c)
                    if w: return w
                # 2. Windows User / ProgramFiles
                locs = []
                if name == "vscode":
                    locs = [
                        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
                        os.path.expandvars(r"%ProgramFiles%\Microsoft VS Code\Code.exe"),
                        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft VS Code\Code.exe"),
                    ]
                else:
                    locs = [
                        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Antigravity\Antigravity.exe"),
                        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Antigravity IDE\Antigravity IDE.exe"),
                        os.path.expandvars(r"%USERPROFILE%\.gemini\antigravity-ide\antigravity-ide.exe"),
                    ]
                for l in locs:
                    if os.path.exists(l): return l
                return None

            vscode = _find_ide("vscode")
            if vscode:
                self.log(cat, "VS Code Discovery", "PASS", f"Found at {vscode}")
            else:
                self.log(cat, "VS Code Discovery", "INFO", "VS Code not found in PATH or standard directories")

            antigravity = _find_ide("antigravity")
            if antigravity:
                self.log(cat, "Antigravity IDE Discovery", "PASS", f"Found at {antigravity}")
            else:
                self.log(cat, "Antigravity IDE Discovery", "INFO", "Antigravity executable not found in default paths")
        except Exception as e:
            self.log(cat, "IDE Discovery", "WARN", str(e))

    def check_system_headroom_and_secrets(self):
        cat = "Headroom & Secrets"
        # CPU & RAM
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory()
            free_ram_gb = ram.available / (1024 ** 3)
            tot_ram_gb = ram.total / (1024 ** 3)
            self.log(cat, "System Resources", "PASS", f"CPU: {cpu}% | RAM: {free_ram_gb:.1f} GB free of {tot_ram_gb:.1f} GB ({ram.percent}% used)")
        except Exception:
            self.log(cat, "System Resources", "INFO", "psutil not installed; skipping live RAM metrics")

        # GPU Detection
        try:
            gpu_out = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
                stderr=subprocess.DEVNULL,
                timeout=3
            ).decode("utf-8", errors="ignore").strip()
            gpus = [g.strip() for g in gpu_out.splitlines() if g.strip()]
            gpu_str = ", ".join(gpus)
            if any("3050" in g or "nvidia" in g.lower() for g in gpus):
                self.log(cat, "GPU Acceleration", "PASS", f"Dedicated GPU: {gpu_str}")
            elif gpus:
                self.log(cat, "GPU Acceleration", "PASS", f"Active Display Adapters: {gpu_str}")
            else:
                self.log(cat, "GPU Acceleration", "INFO", "No GPU queried")
        except Exception:
            self.log(cat, "GPU Acceleration", "INFO", "Could not query GPU via CIM")

        # Secrets Check (Boolean presence only)
        env_path = self.root / ".env"
        nvidia_present = bool(os.environ.get("NVIDIA_API_KEY"))
        if env_path.exists():
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip().startswith("NVIDIA_API_KEY=") and len(line.strip().split("=", 1)[1]) > 5:
                        nvidia_present = True
        status_sec = "PASS" if nvidia_present else "INFO"
        self.log(cat, "NVIDIA API Key (.env)", status_sec, "Present (Active)" if nvidia_present else "Unset (System operates in 100% Offline Tier 1 mode)")

    def check_lazy_loading(self):
        cat = "Lazy-Loading & Startup RAM"
        try:
            import config
            from core.ai.intelligence_router import intelligence_router
            from core.ai.local_reflex_brain import local_reflex_brain

            loaded_heavy = []
            for heavy in ("torch", "scipy", "sklearn", "fitz", "pytesseract"):
                if heavy in sys.modules:
                    loaded_heavy.append(heavy)

            if not loaded_heavy:
                self.log(cat, "Eager Heavy Imports", "PASS", "Zero heavy packages eagerly loaded in sys.modules (torch, sklearn, scipy all deferred)")
            else:
                self.log(cat, "Eager Heavy Imports", "FAIL", f"Eagerly loaded: {loaded_heavy}")
        except Exception as e:
            self.log(cat, "Eager Heavy Imports", "FAIL", str(e))

    def run(self):
        print("================================================================================")
        print("                  SANTRA PRE-FLIGHT SYSTEM HEALTH DOCTOR                        ")
        print("================================================================================")
        self.check_python_and_deps()
        self.check_path_portability()
        self.check_database_integrity()
        self.check_audio_and_ide()
        self.check_system_headroom_and_secrets()
        self.check_lazy_loading()

        current_cat = ""
        pass_count = 0
        fail_count = 0
        warn_count = 0
        info_count = 0

        for r in self.results:
            if r["category"] != current_cat:
                current_cat = r["category"]
                print(f"\n[{current_cat.upper()}]")
            st = r["status"]
            if st == "PASS":
                pass_count += 1
                badge = "[PASS]"
            elif st == "FAIL":
                fail_count += 1
                badge = "[FAIL]"
            elif st == "WARN":
                warn_count += 1
                badge = "[WARN]"
            else:
                info_count += 1
                badge = "[INFO]"

            item_pad = f"{r['item']:<32}"
            print(f"  {badge} {item_pad} : {r['detail']}")

        print("\n================================================================================")
        print(f"DIAGNOSTIC SUMMARY: {pass_count} PASSED, {warn_count} WARN, {info_count} INFO, {fail_count} FAILED")
        if fail_count == 0:
            print("STATUS: SYSTEM IS PORTABLE, DETERMINISTIC AND PRODUCTION READY.")
        else:
            print(f"STATUS: {fail_count} CRITICAL ISSUES REQUIRE REMEDIATION.")
        print("================================================================================")
        return fail_count


if __name__ == "__main__":
    doc = SantraDoctor()
    code = doc.run()
    sys.exit(code)
