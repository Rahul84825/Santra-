"""Regressions at the microphone, command router, and screen-reader boundaries."""

import threading
import unittest
from unittest.mock import Mock, patch

import numpy as np

from core.jarvis_runtime import JarvisRuntime
from core.listener import SpeechListener
from core.vision.models import ScreenContext


class TestVoiceFeatureIntegration(unittest.TestCase):
    def test_quiet_short_greeting_survives_trailing_silence(self):
        listener = SpeechListener(silence_duration=0.8)
        listener._running = True
        listener._ambient_rms = 0.001
        listener._resample_needed = False
        saved = threading.Event()
        captured = []

        def save(samples):
            captured.append(samples)
            saved.set()

        quiet = np.zeros((512, 1), dtype=np.float32)
        speech = np.full_like(quiet, 0.014)
        frames = [quiet] * 47 + [speech] * 5 + [quiet] * 35
        with patch.object(listener, "_save_and_dispatch", side_effect=save):
            for index, frame in enumerate(frames):
                with patch("core.listener.time.time", return_value=100 + index * 0.032):
                    listener._audio_callback(frame, len(frame), None, None)
            self.assertTrue(saved.wait(1))
        self.assertEqual(len(captured), 1)
        self.assertGreater(listener._speech_window_rms(captured[0]), 0.01)

    def test_greeting_and_screen_reader_reach_speech(self):
        context = ScreenContext(window_title="Editor", extracted_text="The build passed.")
        with patch("core.jarvis_runtime.SpeechListener"):
            runtime = JarvisRuntime()
        runtime.tts_manager.speak = Mock(return_value=True)
        runtime._process_command_worker("hello")
        self.assertIn("sir", runtime.tts_manager.speak.call_args.args[0].lower())
        with patch("core.vision.screen_understanding.screen_understanding_engine.capture_screen_context",
                   return_value=context) as capture:
            runtime._process_command_worker("Please explain what is on my screen")
            capture.assert_called_once()
            self.assertIn("The build passed", runtime.current_speech_text)
            self.assertIn("build passed", runtime.tts_manager.speak.call_args.args[0])

    def test_sleep_voice_command_keeps_sleeping(self):
        with patch("core.jarvis_runtime.SpeechListener"):
            runtime = JarvisRuntime()
        runtime.tts_manager.speak = Mock()
        runtime._process_command_worker("enter sleep mode")
        self.assertEqual(runtime.current_status, "SLEEPING")
        runtime._update_status("STANDBY")
        self.assertEqual(runtime.current_status, "SLEEPING")

    def test_sleeping_wake_detector_preserves_trailing_command(self):
        with patch("core.jarvis_runtime.SpeechListener"):
            runtime = JarvisRuntime()
        runtime.current_status = "SLEEPING"
        with patch.object(runtime, "wake_up") as wake, patch.object(runtime, "process_command") as dispatch:
            runtime._on_wakeword("Hey Samtra, open Chrome.")
            wake.assert_called_once_with(source="wakeword_with_command")
            dispatch.assert_called_once_with("open Chrome.")

    def test_dictating_a_screen_question_does_not_capture_the_screen(self):
        from core.ai.intelligence_router import intelligence_router
        request = intelligence_router.route("type what is on my screen")
        self.assertNotEqual(request.intent, "SCREEN_ANALYSIS")
