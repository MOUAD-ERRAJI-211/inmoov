"""
core/assistant.py
─────────────────
Voice assistant loop.

Language logic (fixed):
  • The active language set by voice command or face detection STICKS
    until explicitly changed — it never auto-resets mid-conversation.
  • Language switch commands are checked on BOTH models (EN + AR)
    so "switch to english" works even when the AR model is active
    and "تكلم عربي" works when the EN model is active.
  • The greeting in face_engine uses the active language, not the
    enrolled person language, so it stays consistent.

Switch command fix:
  • Every turn we transcribe with the active model (AR or EN).
  • We ALSO run a quick second transcription on the other model
    specifically to catch switch commands that the active model
    cannot recognize (e.g. AR model cannot transcribe "switch to english").
  • This is done only when the active model returns nothing useful.
"""

import logging
import time

from core import state
from core.nlp    import ResponseEngine, detect_lang
from core.speech import listen_and_transcribe, speech_queue, preload_vosk_models

logger = logging.getLogger(__name__)


# ── Exit triggers ─────────────────────────────────────────────────────────────
_EXIT_EN = {"bye", "goodbye", "exit", "quit", "stop"}
_EXIT_AR = {"مع السلامة", "بسلامة", "وداعاً", "نشوفك"}


def _is_exit(text: str) -> bool:
    low = text.lower()
    return any(w in low for w in _EXIT_EN) or any(w in text for w in _EXIT_AR)


# ── Language switch triggers ──────────────────────────────────────────────────
# English triggers — caught by EN model
_SWITCH_TO_EN_EN = [
    "switch to english", "speak english", "english please",
    "english mode", "talk english", "change to english",
]
# Arabic triggers — caught by AR model
_SWITCH_TO_EN_AR = [
    "تحدث انجليزي", "انجليزي", "انجليزية",
]
# Arabic triggers — caught by AR model
_SWITCH_TO_AR_AR = [
    "تكلم عربي", "بالعربي", "عربي", "عربية",
    "انتقل للعربية", "تحدث بالعربية",
]
# English triggers — caught by EN model
_SWITCH_TO_AR_EN = [
    "switch to arabic", "speak arabic", "arabic please",
    "arabic mode", "switch to darija", "speak darija",
    "darija mode", "change to arabic", "talk arabic",
]


def _check_lang_switch(text: str) -> str | None:
    """
    Returns "en", "ar", or None.
    Checks both EN and AR trigger lists so one function handles all cases.
    """
    low = text.lower().strip()

    if any(t in low for t in _SWITCH_TO_EN_EN) or \
       any(t in text for t in _SWITCH_TO_EN_AR):
        return "en"

    if any(t in low for t in _SWITCH_TO_AR_EN) or \
       any(t in text for t in _SWITCH_TO_AR_AR):
        return "ar"

    return None


# ── Enrollment triggers ───────────────────────────────────────────────────────
_ENROLL_EN = ["enroll", "add this person", "add new person",
              "register this face", "learn this face"]
_ENROLL_AR = ["سجل هذا الشخص", "أضف شخصاً جديداً", "سجل وجهه"]


def _is_enroll_request(text: str) -> bool:
    low = text.lower()
    return any(t in low for t in _ENROLL_EN) or \
           any(t in text for t in _ENROLL_AR)


# ── Listen with switch-command fallback ───────────────────────────────────────

def _listen(active_lang: str) -> tuple[str, str]:
    """
    Transcribe audio using the active model.
    If the result contains no useful content AND a switch command
    might have been spoken (detected by trying the other model briefly),
    return the other-model transcription instead.

    Returns (transcribed_text, model_lang_used).
    """
    stt_lang = "en" if active_lang == "en" else "ar"
    text = listen_and_transcribe(lang=stt_lang)

    # If we got something, use it
    if text.strip():
        return text, stt_lang

    # Got nothing — try the other model in case it was a switch command
    other_lang = "en" if stt_lang == "ar" else "ar"
    text2 = listen_and_transcribe(lang=other_lang)
    if text2.strip():
        return text2, other_lang

    return "", stt_lang


# ── Main loop ─────────────────────────────────────────────────────────────────

def assistant_loop() -> None:
    """Runs in a daemon thread. Exits when state.running[0] is False."""
    engine = ResponseEngine()
    preload_vosk_models()
    logger.info("Voice assistant ready.")
    print("\n🎙  Voice assistant started.")
    print("   Say 'switch to arabic' or 'switch to english' to change language.")
    print("   Say 'enroll' to add an unknown face.")
    print("   Say 'bye' to stop.\n")

    while state.running[0]:
        try:
            active = state.get_active_lang()
            state.set_hud(f"🎙 Listening… [{active.upper()}]")

            # ── 1. Listen ─────────────────────────────────────────────────────
            user_text, used_model = _listen(active)

            if not user_text.strip():
                state.set_hud("(nothing detected)")
                time.sleep(0.3)
                continue

            logger.info("You said [%s]: %s", used_model, user_text)
            print(f"\n👤 You:   {user_text}")
            state.set_hud(f"You: {user_text[:60]}")

            # ── 2. Language switch command ─────────────────────────────────────
            # Check BEFORE enrollment so "switch" is never misrouted
            new_lang = _check_lang_switch(user_text)
            if new_lang is not None and new_lang != active:
                state.set_active_lang(new_lang)

                # Save preference for current person so face auto-switch
                # respects the user's explicit choice going forward
                person = state.get_current_person()
                if person != "Unknown":
                    state.set_person_lang(person, new_lang)

                confirmations = {
                    "en": ("Switched to English. I will speak English from now on.", "en"),
                    "ar": ("تم التبديل إلى العربية. سأتحدث بالعربية من الآن.", "ar"),
                }
                msg, lang = confirmations[new_lang]
                print(f"🤖 Robot [{lang.upper()}]: {msg}")
                state.set_hud(f"✓ Language → {new_lang.upper()}")
                speech_queue.enqueue(msg, lang)
                logger.info("Language switched to: %s", new_lang)
                continue

            # ── 3. Enrollment request ──────────────────────────────────────────
            if _is_enroll_request(user_text):
                state.request_enroll()
                msg, lang = (
                    ("حسناً، سأسجل هذا الشخص. انظر إلى الكاميرا.", "ar")
                    if active == "ar"
                    else ("Sure, I will enroll this person. Look at the camera.", "en")
                )
                print(f"🤖 Robot: {msg}")
                state.set_hud("📸 Enrollment requested")
                speech_queue.enqueue(msg, lang)
                continue

            # ── 4. Generate response ───────────────────────────────────────────
            # Active language is ALWAYS respected — it never changes mid-turn
            # unless the user explicitly said a switch command above.
            person   = state.get_current_person()
            response, _detected_lang = engine.respond(user_text, detected_person=person)

            # Force response language to match active — ignore detected lang
            resp_lang = active if active in ("en", "ar") else _detected_lang

            logger.info("Response [%s]: %s", resp_lang, response)
            print(f"🤖 Robot [{resp_lang.upper()}]: {response}\n")
            state.set_hud(f"Robot: {response[:55]}")

            speech_queue.enqueue(response, resp_lang)

            # ── 5. Exit check ──────────────────────────────────────────────────
            if _is_exit(user_text):
                farewell = (
                    "مع السلامة! نادني متى احتجت مساعدة."
                    if resp_lang == "ar"
                    else "Goodbye! Call me whenever you need help."
                )
                speech_queue.enqueue(farewell, resp_lang)
                time.sleep(0.5)
                state.running[0] = False
                break

            time.sleep(0.2)

        except KeyboardInterrupt:
            state.running[0] = False
            break
        except Exception as exc:
            logger.error("Assistant loop error: %s", exc)
            state.set_hud(f"Error: {exc}")
            time.sleep(1)

    logger.info("Voice assistant stopped.")
