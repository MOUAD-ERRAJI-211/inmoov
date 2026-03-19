"""
main.py
────────
InMoov Smart Home Assistant — entry point.

Starts:
  1. SpeechQueue daemon thread  (already running from import)
  2. Voice assistant thread     (background)
  3. Camera loop                (main thread — OpenCV requirement)

Usage:
    python main.py
"""

import logging
import os
import sys
import threading
import time

# ── Logging setup (before any other import) ───────────────────────────────────
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join("logs", "session.log"), encoding="utf-8"),
    ],
)

# ── Ensure required directories exist ────────────────────────────────────────
for _d in ("data", "models", "dataset", "logs"):
    os.makedirs(_d, exist_ok=True)

# ── Imports ───────────────────────────────────────────────────────────────────
try:
    from colorama import init as _cinit, Fore, Style
    _cinit(autoreset=True)
except ImportError:
    class _Fake:
        def __getattr__(self, _): return ""
    Fore = Style = _Fake()

from config.settings import QA_EN_PATH, QA_AR_PATH, TRAINER_PATH, LABELS_PATH, VOSK_MODEL_EN, VOSK_MODEL_AR
from core import state
from core.assistant  import assistant_loop
from core.face_engine import camera_loop
from core.speech      import speech_queue

# ── Banner ────────────────────────────────────────────────────────────────────
BANNER = f"""
{Fore.CYAN}╔══════════════════════════════════════════════╗
║   🤖  InMoov Smart Home Assistant            ║
║   Voice  •  Face Recognition  •  Bilingual   ║
╚══════════════════════════════════════════════╝{Style.RESET_ALL}
"""


def _check_files() -> bool:
    ok = True
    checks = [
        (QA_EN_PATH, "English dataset (data/home_assistant_dataset.json)"),
        (QA_AR_PATH, "Arabic  dataset (data/home_assistant_dataset_ar.json)"),
    ]
    optional = [
        (VOSK_MODEL_AR, f"Vosk Arabic model  ← recommended for Darija"),
        (VOSK_MODEL_EN, f"Vosk English model ← needed for English mode"),
        (TRAINER_PATH,  "Face model trainer.yml  (optional — enroll via N key)"),
        (LABELS_PATH,   "Face labels labels.pkl  (optional — enroll via N key)"),
    ]
    print()
    for path, desc in checks:
        if os.path.exists(path):
            print(f"  {Fore.GREEN}✓{Style.RESET_ALL}  {desc}")
        else:
            print(f"  {Fore.RED}✗  MISSING: {desc}{Style.RESET_ALL}")
            ok = False

    # At least one Vosk model must exist
    has_vosk = os.path.exists(VOSK_MODEL_AR) or os.path.exists(VOSK_MODEL_EN)
    if not has_vosk:
        print(f"  {Fore.RED}✗  MISSING: No Vosk model found in models/{Style.RESET_ALL}")
        print(f"  {Fore.RED}   Download from https://alphacephei.com/vosk/models{Style.RESET_ALL}")
        ok = False

    for path, desc in optional:
        symbol = f"{Fore.GREEN}✓" if os.path.exists(path) else f"{Fore.YELLOW}○"
        print(f"  {symbol}{Style.RESET_ALL}  {desc}")

    print()
    return ok


def main():
    print(BANNER)

    if not _check_files():
        print(f"{Fore.RED}Required files missing. See README.md.{Style.RESET_ALL}")
        sys.exit(1)

    print(f"{Fore.CYAN}Starting assistant thread…{Style.RESET_ALL}")
    t_assistant = threading.Thread(
        target=assistant_loop, daemon=True, name="AssistantThread"
    )
    t_assistant.start()

    # Small delay so Vosk model loads before the camera opens
    time.sleep(0.5)

    print(f"{Fore.CYAN}Starting camera…{Style.RESET_ALL}\n")
    try:
        camera_loop()          # blocks until Q or running[0] = False
    except RuntimeError as exc:
        print(f"{Fore.RED}Camera error: {exc}{Style.RESET_ALL}")
        state.running[0] = False

    # Graceful shutdown
    state.running[0] = False
    speech_queue.stop()
    # Close jaw and serial port cleanly
    try:
        from core.jaw import jaw
        jaw.close()
    except Exception:
        pass
    print(f"\n{Fore.CYAN}👋  InMoov stopped. Goodbye!{Style.RESET_ALL}")


if __name__ == "__main__":
    main()
