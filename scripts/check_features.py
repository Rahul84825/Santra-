"""Run Santra's catalog, component, integration and desktop checks in a disposable checkout."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LEVELS = {
    "catalog": ["registered_feature_routes", "feature_contracts", "capability_registry"],
    "components": """audio_resampler transcriber command_normalizer local_reflex_brain speech_commands_json
        conversation_manager session_memory local_response_engine multi_command_parser phonetic_normalization
        provider_manager ai_provider_interface battery_telemetry_service project_registry config
        platform_manager linux_platform response_brevity command_response_registry""".split(),
    "integration": """voice_feature_integration smart_sleep_mode indian_accent_wakeword_regression
        screen_understanding domain_preservation_and_speech_accuracy runtime_stability_regression
        silence_and_hallucination_prevention audio_loop_and_feedback_regression command_vs_conversation_routing
        jarvis_conversation audio_device_hotswap no_provider_mode educational_quality
        browser_manager screen_gui_crud spotify_integration virtual_lab_regression
        alee_stage1 alee_stage2 alee_stage3 alee_stage4 alee_stage5 alee_stage6_integration""".split(),
    "operations": """filesystem_manager terminal_manager universal_voice_typing universal_typing_deep_reliability
        message_workflow_ask_before_send project_intelligence_and_file_engineering
        project_intelligence_deep_relationships workspace_interaction_system universal_desktop_interaction
        browser_intent_automation stage2_unified_routing_regression application_resolver
        track_b_social track_c_agentic_execution file_creation_and_memory universal_command_system_regression""".split(),
    "desktop": ["hud_ui", "panel_visibility_and_headless", "tts_playback_hardening"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", choices=LEVELS, action="append", help="Repeat to select multiple levels")
    args = parser.parse_args()
    failed = []
    with tempfile.TemporaryDirectory(prefix="santra-check-") as tmp:
        checkout = Path(tmp) / "Santra"
        checkout.mkdir()
        for name in ("core", "ui", "modules", "memory", "config", "docs", "tests", "scripts"):
            shutil.copytree(ROOT / name, checkout / name, ignore=shutil.ignore_patterns(
                "__pycache__", "*.db*", "*.pyc", "*.sqlite*", ".env"))
        for name in ("main.py", "launcher.py", "config.py", "config.json", "README.md", "requirements.txt"):
            shutil.copy2(ROOT / name, checkout / name)
        for name in ("logs", "data", "screenshots"):
            (checkout / name).mkdir()
        env = dict(os.environ, QT_QPA_PLATFORM="offscreen", HF_HUB_OFFLINE="1", PYTHONIOENCODING="utf-8")
        for level in args.level or LEVELS:
            print(f"Running {level}", flush=True)
            names = ["tests.test_" + name for name in LEVELS[level]]
            result = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *names], cwd=checkout, env=env)
            if result.returncode:
                failed.append(level)
    print("Failed levels: " + ", ".join(failed) if failed else "All selected levels passed.")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
