"""
core/jaw.py
───────────
Controls the InMoov jaw servo via Arduino serial commands.

The Arduino sketch already has a talk loop built in:
  JT   → starts continuous open/close loop (jaw talks)
  S    → stops the loop and force-closes jaw

This module:
  1. Opens COM6 at 9600 baud (matching Arduino Serial.begin(9600))
  2. When the robot is about to speak:
       - waits JAW_DELAY_EN or JAW_DELAY_AR seconds (TTS startup latency)
       - sends "JT" → Arduino jaw starts moving
  3. When audio finishes:
       - sends "S"  → Arduino jaw stops and closes

Two calibration variables at the top — adjust them if jaw
is out of sync with the voice:

  JAW_DELAY_EN = 2.0   ← English TTS takes ~2 s to start after synthesis
  JAW_DELAY_AR = 4.0   ← Arabic  TTS takes ~4 s to start after synthesis

How to calibrate:
  Set the delay to 0.0, listen to the robot speak.
  If the jaw moves 2 seconds BEFORE the voice  → increase by 2.0
  If the jaw moves 2 seconds AFTER  the voice  → decrease by 2.0
"""

import logging
import threading
import time

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════
#  CALIBRATION — adjust these two values to sync jaw with voice
# ═══════════════════════════════════════════════════════════════════
JAW_DELAY_EN: float = 2.0   # seconds between synthesis done → English voice starts
JAW_DELAY_AR: float = 4.0   # seconds between synthesis done → Arabic  voice starts
# ═══════════════════════════════════════════════════════════════════

ARDUINO_PORT: str = "COM6"
ARDUINO_BAUD: int = 9600


class JawController:
    """
    Non-blocking jaw controller over Arduino serial.
    start(lang) fires JT after the correct delay in a daemon thread.
    stop()      fires S immediately.
    """

    def __init__(self):
        self._serial    = None
        self._lock      = threading.Lock()
        self._connected = False
        self._connect()

    def _connect(self) -> None:
        try:
            import serial as pyserial
            self._serial    = pyserial.Serial(ARDUINO_PORT, ARDUINO_BAUD, timeout=1)
            time.sleep(2)       # wait for Arduino reset after serial open
            self._connected = True
            logger.info("Jaw: Arduino connected on %s @ %d baud.", ARDUINO_PORT, ARDUINO_BAUD)
            print(f"🦷  Jaw controller connected on {ARDUINO_PORT}")
        except ImportError:
            logger.warning("Jaw: pyserial not installed. Run: pip install pyserial")
            print("⚠️   Jaw disabled — run: pip install pyserial")
        except Exception as exc:
            logger.warning("Jaw: Arduino not found on %s (%s) — jaw disabled.", ARDUINO_PORT, exc)
            print(f"⚠️   Jaw disabled — Arduino not found on {ARDUINO_PORT}")

    def is_connected(self) -> bool:
        return self._connected

    def _send(self, cmd: str) -> None:
        if not self._connected or self._serial is None:
            return
        try:
            with self._lock:
                self._serial.write((cmd.strip() + "\n").encode())
                self._serial.flush()
            logger.debug("Arduino ← '%s'", cmd.strip())
        except Exception as exc:
            logger.error("Jaw send error: %s", exc)
            self._connected = False

    def start(self, lang: str = "en") -> None:
        """
        Start jaw talk loop after language-specific delay.
        Returns immediately — runs in background thread.
        """
        delay = JAW_DELAY_AR if lang == "ar" else JAW_DELAY_EN

        def _run():
            if delay > 0:
                time.sleep(delay)
            self._send("JT")

        threading.Thread(target=_run, daemon=True, name="JawStart").start()

    def stop(self) -> None:
        """Stop jaw immediately and close it."""
        self._send("S")

    def close(self) -> None:
        """Graceful shutdown — close jaw then close serial port."""
        if self._connected:
            self._send("S")
            time.sleep(0.3)
            try:
                self._serial.close()
            except Exception:
                pass
            logger.info("Jaw: serial closed.")


# ── Singleton — imported by speech.py ────────────────────────────────────────
jaw = JawController()
