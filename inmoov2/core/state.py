"""
core/state.py
─────────────
All global mutable state in one place.
Every module imports from here — no scattered globals.

Added:
  • per-person language preference  (auto-switch when face recognised)
  • active language override  (voice command "switch to english" etc.)
  • enrollment request flag  (camera → assistant communication)
"""

import threading

# ── Running flag ──────────────────────────────────────────────────────────────
running = [True]

# ── Face state ────────────────────────────────────────────────────────────────
_face_lock              = threading.Lock()
_current_person         = "Unknown"
_unknown_recently_seen  = False
_last_unknown_seen_time = 0.0


def set_current_person(name: str) -> None:
    global _current_person
    with _face_lock:
        _current_person = name


def get_current_person() -> str:
    with _face_lock:
        return _current_person


def set_unknown_seen(flag: bool, ts: float = 0.0) -> None:
    global _unknown_recently_seen, _last_unknown_seen_time
    with _face_lock:
        _unknown_recently_seen = flag
        if ts:
            _last_unknown_seen_time = ts


def get_unknown_state() -> tuple:
    """Returns (unknown_recently_seen, last_unknown_seen_time)."""
    with _face_lock:
        return _unknown_recently_seen, _last_unknown_seen_time


# ── Language state ────────────────────────────────────────────────────────────
# Per-person language memory: {"Mouad": "ar", "Alice": "en", ...}
# When a known face is detected the assistant switches to that person's language.
# "Unknown" defaults to auto-detection from speech content.

_lang_lock        = threading.Lock()
_person_lang: dict[str, str] = {}   # name → "en" | "ar"
_active_lang: str = "auto"          # "auto" | "en" | "ar"


def set_person_lang(name: str, lang: str) -> None:
    """Remember which language *name* prefers."""
    with _lang_lock:
        _person_lang[name] = lang


def get_person_lang(name: str) -> str | None:
    """Return stored language for *name*, or None if not set."""
    with _lang_lock:
        return _person_lang.get(name)


def set_active_lang(lang: str) -> None:
    """
    Override the active language.
    lang = "en" | "ar" | "auto"
    "auto" means detect from speech content each turn.
    """
    with _lang_lock:
        global _active_lang
        _active_lang = lang


def get_active_lang() -> str:
    with _lang_lock:
        return _active_lang


# ── Enrollment request ────────────────────────────────────────────────────────
# The assistant loop sets this when the user says "enroll" / "add this person"
# The camera loop reads it, collects images, then clears it.

_enroll_lock    = threading.Lock()
_enroll_request = [False]   # [requested]


def request_enroll() -> None:
    with _enroll_lock:
        _enroll_request[0] = True


def consume_enroll_request() -> bool:
    """Returns True once if enrollment was requested, then resets."""
    with _enroll_lock:
        if _enroll_request[0]:
            _enroll_request[0] = False
            return True
        return False


# ── HUD text ──────────────────────────────────────────────────────────────────
_hud_lock = threading.Lock()
_hud_text = "InMoov starting..."


def set_hud(text: str) -> None:
    global _hud_text
    with _hud_lock:
        _hud_text = str(text)


def get_hud() -> str:
    with _hud_lock:
        return _hud_text
