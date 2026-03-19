"""
core/speech.py
──────────────
STT  — Vosk dual-model (EN model for English, AR model for Arabic/Darija)
TTS  — Edge TTS  (free Microsoft neural voices, EN + AR)

Key fix: both Vosk models are loaded. The active language from state.py
controls which model transcribes each turn. This solves the bug where
the AR model transcribed English speech into Arabic characters, making
every utterance look like Arabic to the language detector.

SpeechQueue runs in a daemon thread so TTS never blocks anything.
"""

import asyncio
import json
import logging
import os
import queue
import threading

import sounddevice as sd
import soundfile as sf
import edge_tts
import nest_asyncio

nest_asyncio.apply()

from config.settings import (
    SAMPLE_RATE, CHANNELS,
    VOSK_MODEL_EN, VOSK_MODEL_AR,
    VOSK_SILENCE_SEC, VOSK_MAX_SEC,
    TTS_VOICE_EN, TTS_VOICE_AR,
    AUDIO_OUTPUT,
)

logger = logging.getLogger(__name__)

# ── Dual Vosk model cache ─────────────────────────────────────────────────────
_models: dict[str, object] = {}   # "en" → Model, "ar" → Model
_model_lock = threading.Lock()


def _get_vosk_model(lang: str):
    """Lazy-load and cache a Vosk model for the given language."""
    with _model_lock:
        if lang in _models:
            return _models[lang]

        from vosk import Model, SetLogLevel
        SetLogLevel(-1)

        path = VOSK_MODEL_AR if lang == "ar" else VOSK_MODEL_EN

        if not os.path.exists(path):
            raise FileNotFoundError(
                f"\n\n❌  Vosk model not found: {path}\n"
                "Download from https://alphacephei.com/vosk/models\n"
                f"Extract so that folder exists: {path}\n"
            )

        logger.info("Loading Vosk model [%s]: %s", lang, path)
        model = Model(path)
        _models[lang] = model
        logger.info("Vosk [%s] ready.", lang)
        return model


def preload_vosk_models() -> None:
    """
    Load both models at startup in background threads so neither
    causes a delay when the user first speaks.
    """
    for lang in ("ar", "en"):
        path = VOSK_MODEL_AR if lang == "ar" else VOSK_MODEL_EN
        if os.path.exists(path):
            t = threading.Thread(
                target=_get_vosk_model, args=(lang,), daemon=True,
                name=f"VoskLoader-{lang}"
            )
            t.start()
        else:
            logger.warning("Vosk model [%s] not found — will skip.", lang)


# ── STT ───────────────────────────────────────────────────────────────────────

def listen_and_transcribe(lang: str = "ar") -> str:
    """
    Stream microphone in real-time using the model for *lang*.
    Returns transcribed text the moment the user stops speaking.

    lang: "en" or "ar" — controls which Vosk model is used.
    Using the correct model per language is critical:
      - AR model transcribes Arabic/Darija correctly
      - EN model transcribes English correctly
      - Using AR model for English speech produces garbled Arabic output
    """
    from vosk import KaldiRecognizer

    model       = _get_vosk_model(lang)
    recognizer  = KaldiRecognizer(model, SAMPLE_RATE)
    recognizer.SetWords(True)

    block_size    = 4000
    max_blocks    = int(VOSK_MAX_SEC    * SAMPLE_RATE / block_size)
    silence_limit = int(VOSK_SILENCE_SEC * SAMPLE_RATE / block_size)

    collected   = ""
    silence_cnt = 0
    total_cnt   = 0

    logger.debug("Vosk [%s]: listening…", lang)

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=block_size,
        dtype="int16",
        channels=CHANNELS,
    ) as stream:
        while total_cnt < max_blocks:
            data, _ = stream.read(block_size)
            total_cnt += 1

            if recognizer.AcceptWaveform(bytes(data)):
                result = json.loads(recognizer.Result())
                text   = result.get("text", "").strip()
                if text:
                    collected = text
                    break
                else:
                    silence_cnt += 1
                    if silence_cnt >= silence_limit:
                        break
            else:
                partial = json.loads(
                    recognizer.PartialResult()
                ).get("partial", "").strip()
                if partial:
                    silence_cnt = 0

        if not collected:
            final     = json.loads(recognizer.FinalResult())
            collected = final.get("text", "").strip()

    logger.info("Transcribed [%s]: '%s'", lang, collected)
    return collected


# ── TTS ───────────────────────────────────────────────────────────────────────

def _is_arabic(text: str) -> bool:
    return any("\u0600" <= ch <= "\u06FF" for ch in text)


async def _synthesise(text: str, lang: str = "auto") -> None:
    if lang == "ar":
        voice = TTS_VOICE_AR
    elif lang == "en":
        voice = TTS_VOICE_EN
    else:
        # auto — detect from text content
        voice = TTS_VOICE_AR if _is_arabic(text) else TTS_VOICE_EN
    comm = edge_tts.Communicate(text, voice=voice)
    await comm.save(AUDIO_OUTPUT)


def _play(lang: str = "auto") -> None:
    """Play the synthesised audio file and move the jaw in sync."""
    from core.jaw import jaw   # imported here to avoid circular import at module level

    try:
        data, sr = sf.read(AUDIO_OUTPUT)

        # Start jaw BEFORE playing — the delay inside jaw.start() absorbs
        # the TTS startup latency so jaw and voice arrive together
        jaw.start(lang)

        sd.play(data, sr)
        sd.wait()

        # Audio finished — stop jaw immediately
        jaw.stop()

    except Exception as exc:
        logger.error("Audio playback error: %s", exc)
        try:
            from core.jaw import jaw
            jaw.stop()
        except Exception:
            pass


def speak_now(text: str, lang: str = "auto") -> None:
    """Synthesise and immediately play (blocks until done)."""
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(_synthesise(text, lang))
        _play(lang)
    except Exception as exc:
        logger.error("TTS error: %s", exc)


# ── Non-blocking speech queue ─────────────────────────────────────────────────

class SpeechQueue:
    """Enqueue text → daemon thread plays it without blocking anything."""

    def __init__(self):
        self._q      = queue.Queue()
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def enqueue(self, text: str, lang: str = "auto") -> None:
        """Non-blocking — returns immediately."""
        if text:
            self._q.put((text, lang))

    def enqueue_no_overlap(self, text: str, lang: str = "auto") -> None:
        """Drop if queue is busy — avoids stacking greetings."""
        if text and self._q.empty():
            self._q.put((text, lang))

    def stop(self) -> None:
        self._q.put(None)

    def _worker(self) -> None:
        while True:
            item = self._q.get()
            if item is None:
                break
            text, lang = item
            try:
                speak_now(text, lang)
            except Exception as exc:
                logger.error("SpeechQueue worker: %s", exc)
            self._q.task_done()


# Singleton — import this everywhere
speech_queue = SpeechQueue()
