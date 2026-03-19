"""
config/settings.py
──────────────────
Single source of truth for every configurable parameter.
Edit only this file — nothing else has hardcoded values.
"""

import os

# ── Base paths ────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR    = os.path.join(BASE_DIR, "data")
MODELS_DIR  = os.path.join(BASE_DIR, "models")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")   # face images
LOGS_DIR    = os.path.join(BASE_DIR, "logs")

# ── Dataset files (add your JSON files here) ──────────────────────────────────
QA_EN_PATH  = os.path.join(DATA_DIR, "home_assistant_dataset.json")
QA_AR_PATH  = os.path.join(DATA_DIR, "home_assistant_dataset_ar.json")

# ── Face model files ──────────────────────────────────────────────────────────
TRAINER_PATH = os.path.join(MODELS_DIR, "trainer.yml")
LABELS_PATH  = os.path.join(MODELS_DIR, "labels.pkl")

# ── Audio ─────────────────────────────────────────────────────────────────────
SAMPLE_RATE  = 16000   # Hz  — Vosk requires 16 kHz
CHANNELS     = 1       # mono

# ── Vosk STT ─────────────────────────────────────────────────────────────────
# Place your extracted Vosk model folders inside models/
# English : vosk-model-small-en-us-0.15   (~50 MB)
# Arabic  : vosk-model-ar-mgb2-0.4        (~320 MB)  ← handles Darija too
#
# Both models are loaded at startup.
# The active language (set by voice command or face detection) controls
# which model is used for each transcription turn.
# Default STT_LANG = "ar" means Arabic model is used by default.
STT_LANG              = "ar"   # "en" or "ar" — default model to load first
VOSK_MODEL_EN         = os.path.join(MODELS_DIR, "vosk-model-small-en-us-0.15")
VOSK_MODEL_AR         = os.path.join(MODELS_DIR, "vosk-model-ar-mgb2-0.4")
VOSK_SILENCE_SEC      = 1.5    # seconds of silence → end of speech
VOSK_MAX_SEC          = 15     # hard recording timeout

# ── TTS ───────────────────────────────────────────────────────────────────────
TTS_VOICE_EN  = "en-US-AriaNeural"
TTS_VOICE_AR  = "ar-SA-HamedNeural"
AUDIO_OUTPUT  = os.path.join(BASE_DIR, "output.mp3")

# ── Face recognition ─────────────────────────────────────────────────────────
FACE_SIZE              = (200, 200)
UNKNOWN_THRESHOLD      = 70     # confidence ≥ this  →  unknown
COLLECT_SAMPLES        = 30     # images collected per person
CASCADE_SCALE          = 1.2
CASCADE_NEIGHBORS      = 5
CASCADE_MIN_SIZE       = (80, 80)
FACE_COOLDOWN_SEC      = 10     # seconds between repeated greetings (same person)
FACE_ABSENT_SEC        = 60     # seconds absent before greeting again on return

# ── Arduino serial ────────────────────────────────────────────────────────────
# Set to the COM port where Arduino is connected.
# Windows : "COM3"  (check Device Manager → Ports)
# Linux   : "/dev/ttyACM0"  or  "/dev/ttyUSB0"
# Leave empty string "" to disable jaw movement.
ARDUINO_PORT  = "COM3"    # ← change this to your port
ARDUINO_BAUD  = 9600

# ── Camera ────────────────────────────────────────────────────────────────────
CAMERA_INDEX   = 0    # try 1 if 0 fails

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_LEVEL      = "INFO"
