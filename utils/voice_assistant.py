"""
Voice Assistant Module
Optional TTS/STT integration using pyttsx3 and speech_recognition.
Runs in background threads to avoid blocking the GUI.
"""

import threading

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False


class VoiceAssistant:
    """Thread-safe voice assistant for BMI app."""

    def __init__(self):
        self._tts_engine = None
        self._lock = threading.Lock()
        self._speaking = False
        self._enabled = TTS_AVAILABLE

    def _get_engine(self):
        if not TTS_AVAILABLE:
            return None
        if self._tts_engine is None:
            try:
                engine = pyttsx3.init()
                engine.setProperty("rate", 165)
                engine.setProperty("volume", 0.9)
                # Try to pick a nicer voice
                voices = engine.getProperty("voices")
                for v in voices:
                    if "female" in v.name.lower() or "zira" in v.name.lower():
                        engine.setProperty("voice", v.id)
                        break
                self._tts_engine = engine
            except Exception:
                self._enabled = False
                return None
        return self._tts_engine

    def speak(self, text: str):
        """Speak text in a background thread."""
        if not self._enabled:
            return
        def _run():
            with self._lock:
                engine = self._get_engine()
                if engine:
                    try:
                        self._speaking = True
                        engine.say(text)
                        engine.runAndWait()
                    except Exception:
                        pass
                    finally:
                        self._speaking = False
        t = threading.Thread(target=_run, daemon=True)
        t.start()

    def speak_bmi_result(self, name: str, bmi: float, category: str):
        msg = (f"Hello {name}. Your BMI is {bmi:.1f}, which is categorized as {category}. "
               "Check the health insights for personalized recommendations.")
        self.speak(msg)

    def speak_greeting(self, name: str):
        msg = f"Welcome back, {name}! Your health dashboard is ready."
        self.speak(msg)

    def stop(self):
        if self._tts_engine:
            try:
                self._tts_engine.stop()
            except Exception:
                pass

    @property
    def available(self):
        return TTS_AVAILABLE

    # ── Speech Recognition ─────────────────────────────────────────────────

    def listen_command(self, callback):
        """
        Listen for a voice command and call callback(text).
        Runs in a background thread.
        """
        if not STT_AVAILABLE:
            callback(None)
            return

        def _run():
            recognizer = sr.Recognizer()
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
                text = recognizer.recognize_google(audio).lower()
                callback(text)
            except Exception:
                callback(None)

        t = threading.Thread(target=_run, daemon=True)
        t.start()

    @staticmethod
    def parse_command(text: str) -> str:
        """Map recognized text to app commands."""
        if not text:
            return "unknown"
        t = text.lower()
        if any(w in t for w in ["calculate", "bmi", "compute"]):
            return "calculate"
        if any(w in t for w in ["history", "records"]):
            return "history"
        if any(w in t for w in ["dashboard", "home"]):
            return "dashboard"
        if any(w in t for w in ["analytics", "insights"]):
            return "analytics"
        if any(w in t for w in ["report", "pdf"]):
            return "report"
        if any(w in t for w in ["settings", "preferences"]):
            return "settings"
        return "unknown"
