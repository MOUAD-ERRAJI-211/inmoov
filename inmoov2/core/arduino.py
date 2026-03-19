"""
core/arduino.py
───────────────
Minimal serial bridge to the Arduino.
Only the jaw talking feature is used — nothing else.

Protocol (from the Arduino sketch):
  Send "JT\n"  → Arduino enters jaw talking loop (opens/closes continuously)
  Send "S\n"   → Arduino stops the jaw loop and force-closes the jaw

The Arduino is connected via USB to the PC (or Pi).
Port is configured in config/settings.py as ARDUINO_PORT.

If the Arduino is not connected or the port is wrong, the system
logs a warning and continues normally — jaw movement is optional.
"""

import logging
import threading
import time

logger = logging.getLogger(__name__)

_serial_lock = threading.Lock()
_port        = None   # serial.Serial instance, or None if not connected


def connect(port: str, baud: int = 9600) -> bool:
    """
    Open the serial connection to the Arduino.
    Returns True on success, False if the port cannot be opened.
    Called once at startup from main.py.
    """
    global _port
    if not port:
        logger.info("ARDUINO_PORT not set — jaw movement disabled.")
        return False
    try:
        import serial
        with _serial_lock:
            _port = serial.Serial(port, baud, timeout=1)
            time.sleep(2)          # Arduino resets on serial connect, wait for it
            _port.reset_input_buffer()
        logger.info("Arduino connected on %s @ %d baud.", port, baud)
        return True
    except Exception as exc:
        logger.warning("Arduino not connected (%s) — jaw movement disabled.", exc)
        _port = None
        return False


def _send(cmd: str) -> None:
    """Send a newline-terminated command string. Thread-safe."""
    global _port
    if _port is None:
        return
    try:
        with _serial_lock:
            _port.write((cmd + "\n").encode())
            _port.flush()
        logger.debug("Arduino ← %s", cmd.strip())
    except Exception as exc:
        logger.warning("Arduino send error: %s", exc)
        _port = None    # mark as disconnected so we stop trying


def jaw_start() -> None:
    """Tell Arduino to start the jaw talking loop."""
    _send("JT")


def jaw_stop() -> None:
    """Tell Arduino to stop the jaw loop and close the jaw."""
    _send("S")


def is_connected() -> bool:
    return _port is not None
