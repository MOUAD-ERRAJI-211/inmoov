"""
core/face_engine.py
────────────────────
LBPH face recognition with:
  • Auto-load existing model on startup
  • Live enrollment — press N OR say "enroll" / "add this person"
  • Enrollment also asks for preferred language (en / ar / auto)
  • When a known face appears → auto-switch assistant language
  • Incremental model update — no full retrain needed
  • Atomic file save to prevent corruption
  • HUD overlay showing current system status
"""

import logging
import os
import pickle
import time

import cv2
import numpy as np

from config.settings import (
    TRAINER_PATH, LABELS_PATH, DATASET_DIR,
    FACE_SIZE, UNKNOWN_THRESHOLD, COLLECT_SAMPLES,
    CASCADE_SCALE, CASCADE_NEIGHBORS, CASCADE_MIN_SIZE,
    FACE_COOLDOWN_SEC, FACE_ABSENT_SEC, CAMERA_INDEX,
)
from core import state
from core.speech import speech_queue

logger = logging.getLogger(__name__)


# ── Model I/O ─────────────────────────────────────────────────────────────────

def _save_model(recognizer, label_ids: dict) -> None:
    """Atomic save: write to .tmp then rename to avoid corruption."""
    os.makedirs(os.path.dirname(TRAINER_PATH), exist_ok=True)
    tmp_m = TRAINER_PATH + ".tmp"
    tmp_l = LABELS_PATH  + ".tmp"
    recognizer.save(tmp_m)
    with open(tmp_l, "wb") as f:
        pickle.dump(label_ids, f)
    os.replace(tmp_m, TRAINER_PATH)
    os.replace(tmp_l, LABELS_PATH)
    logger.info("Model saved. Known: %s", list(label_ids.keys()))


def _load_model():
    """Returns (recognizer, label_ids, id_to_name, model_ready)."""
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    label_ids  = {}
    id_to_name = {}
    ready      = False

    if os.path.exists(TRAINER_PATH) and os.path.exists(LABELS_PATH):
        try:
            recognizer.read(TRAINER_PATH)
            with open(LABELS_PATH, "rb") as f:
                label_ids = pickle.load(f)
            id_to_name = {v: k for k, v in label_ids.items()}
            ready      = len(label_ids) > 0
            logger.info("Face model loaded. Known: %s", list(label_ids.keys()))
        except Exception as exc:
            logger.error("Could not load face model: %s — starting fresh.", exc)
    else:
        logger.info("No face model found — first face needs enrollment.")

    return recognizer, label_ids, id_to_name, ready


# ── Camera ────────────────────────────────────────────────────────────────────

def _open_camera() -> cv2.VideoCapture:
    for idx in [CAMERA_INDEX, 0, 1]:
        cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
        if cap.isOpened():
            logger.info("Camera opened on index %d", idx)
            time.sleep(1.0)
            return cap
        cap.release()
    raise RuntimeError("Cannot open camera. Close any app that is using the webcam.")


# ── HUD ───────────────────────────────────────────────────────────────────────

def _draw_hud(frame: np.ndarray, lang_info: str = "") -> np.ndarray:
    h, w    = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 55), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    # Main status line
    cv2.putText(
        frame, state.get_hud()[:75],
        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA,
    )
    # Language indicator bottom-right
    if lang_info:
        cv2.putText(
            frame, lang_info,
            (w - 160, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 255, 180), 1, cv2.LINE_AA,
        )
    return frame


# ── Enrollment ────────────────────────────────────────────────────────────────

def _ask_language_preference(name: str) -> str:
    """
    Ask operator which language this person speaks.
    Returns "en", "ar", or "auto".
    """
    print(f"\n🌐  What language does {name} speak?")
    print("   1 → English")
    print("   2 → Arabic / Darija")
    print("   3 → Both / auto-detect (default)")
    choice = input("   Your choice (1/2/3): ").strip()
    mapping = {"1": "en", "2": "ar", "3": "auto", "": "auto"}
    lang = mapping.get(choice, "auto")
    print(f"   Language set to: {lang}")
    return lang


def _enroll(
    cap,
    name: str,
    recognizer,
    label_ids: dict,
    id_to_name: dict,
    model_ready_flag: list,
) -> None:
    """
    Collect COLLECT_SAMPLES face images for *name*, update the LBPH model,
    and store the person's language preference.
    """
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    person_dir = os.path.join(DATASET_DIR, name)
    os.makedirs(person_dir, exist_ok=True)
    existing = len([f for f in os.listdir(person_dir) if f.lower().endswith(".jpg")])
    samples  = []

    logger.info("Enrolling '%s' — collecting %d samples…", name, COLLECT_SAMPLES)
    state.set_hud(f"Enrolling {name}… look at the camera")

    while len(samples) < COLLECT_SAMPLES:
        ret, frame = cap.read()
        if not ret:
            continue

        gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(
            gray, CASCADE_SCALE, CASCADE_NEIGHBORS, minSize=CASCADE_MIN_SIZE
        )
        display = frame.copy()

        for (x, y, w, h) in faces:
            crop = gray[y:y+h, x:x+w]
            if crop.size == 0:
                continue
            resized = cv2.resize(crop, FACE_SIZE)
            samples.append(resized)
            cv2.imwrite(
                os.path.join(person_dir, f"{existing + len(samples)}.jpg"), resized
            )
            cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 0), 2)
            if len(samples) >= COLLECT_SAMPLES:
                break

        # Progress bar on HUD
        pct    = int(len(samples) / COLLECT_SAMPLES * 100)
        filled = int(pct / 5)
        bar    = "█" * filled + "░" * (20 - filled)
        cv2.rectangle(display, (0, 0), (display.shape[1], 55), (0, 0, 0), -1)
        cv2.putText(
            display,
            f"Enrolling '{name}': {len(samples)}/{COLLECT_SAMPLES}  [{bar}]",
            (10, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2,
        )
        cv2.imshow("InMoov — Face + Voice Assistant", display)
        if cv2.waitKey(30) & 0xFF == ord("q"):
            logger.info("Enrollment cancelled.")
            return

    # ── Assign label ─────────────────────────────────────────────────────────
    if name not in label_ids:
        new_id             = max(label_ids.values(), default=-1) + 1
        label_ids[name]    = new_id
        id_to_name[new_id] = name

    label      = label_ids[name]
    labels_arr = np.array([label] * len(samples), dtype=np.int32)

    if not model_ready_flag[0]:
        recognizer.train(samples, labels_arr)
        model_ready_flag[0] = True
    else:
        recognizer.update(samples, labels_arr)

    _save_model(recognizer, label_ids)

    # ── Ask language preference ───────────────────────────────────────────────
    lang = _ask_language_preference(name)
    state.set_person_lang(name, lang)

    logger.info("'%s' enrolled (lang=%s). Known: %s", name, lang, list(label_ids.keys()))

    msg_en = f"{name} enrolled successfully."
    msg_ar = f"تم تسجيل {name} بنجاح."
    speech_queue.enqueue(msg_ar if lang == "ar" else msg_en)
    state.set_hud(f"✓ {name} enrolled  [{lang}]")


# ── Main camera loop ──────────────────────────────────────────────────────────

def camera_loop() -> None:
    """
    Runs on the MAIN thread (OpenCV windows must live on main thread).

    Features:
      N key      → enroll current unknown face (type name + choose language)
      Q key      → quit
      Auto-switch → when known face appears, assistant language switches
      Voice enroll → assistant loop sets state.request_enroll(); camera picks it up
    """
    if not hasattr(cv2, "face"):
        raise ImportError("cv2.face not found. Run: pip install opencv-contrib-python")

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    if face_cascade.empty():
        raise RuntimeError("Haar cascade XML failed to load.")

    recognizer, label_ids, id_to_name, model_ready = _load_model()
    model_ready_flag = [model_ready]

    cap = _open_camera()

    print("\n🎥  Camera running.")
    print("   N → enroll an unknown face")
    print("   Q → quit\n")
    state.set_hud("🎙 Listening…")

    # ── Presence tracker ─────────────────────────────────────────────────────
    # Greet only when a person RETURNS after being absent >= FACE_ABSENT_SEC.
    # Brief look-aways (< FACE_ABSENT_SEC) do NOT trigger a new greeting.
    # Dict: name → {"last_seen": float, "greeted": bool}
    presence: dict = {}

    last_unknown_prompt = 0.0
    last_face_name      = ""    # track person changes for language switching

    try:
        while state.running[0]:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.05)
                continue

            gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(
                gray, CASCADE_SCALE, CASCADE_NEIGHBORS, minSize=CASCADE_MIN_SIZE
            )

            display           = frame.copy()
            now               = time.time()
            person_this_frame = "Unknown"
            unknown_seen      = False

            for (x, y, w, h) in faces:
                crop = gray[y:y+h, x:x+w]
                if crop.size == 0:
                    continue
                face_img = cv2.resize(crop, FACE_SIZE)

                # ── No model yet ──────────────────────────────────────────────
                if not model_ready_flag[0] or not label_ids:
                    color        = (0, 165, 255)
                    label_text   = "Unknown — press N to enroll"
                    unknown_seen = True
                    state.set_unknown_seen(True, now)
                    state.set_hud("No model — press N to enroll first face")

                # ── Predict ───────────────────────────────────────────────────
                else:
                    try:
                        lbl, conf = recognizer.predict(face_img)

                        if conf < UNKNOWN_THRESHOLD:
                            name              = id_to_name.get(lbl, "?")
                            color             = (0, 220, 0)
                            label_text        = f"{name}  {conf:.0f}"
                            person_this_frame = name
                            state.set_hud(f"👤 {name}  |  lang: {state.get_active_lang()}")

                            # ── Auto language switch when person changes ───────
                            if name != last_face_name:
                                person_lang = state.get_person_lang(name)
                                if person_lang:
                                    # Only switch if user hasn't manually overridden
                                    # (manual override is stored on the person too,
                                    #  so this is safe)
                                    state.set_active_lang(person_lang)
                                    logger.info(
                                        "Person changed to %s → language → %s",
                                        name, person_lang,
                                    )
                                last_face_name = name

                            # ── Presence-based greeting ───────────────────────
                            # Use the CURRENT active language for greeting,
                            # not the enrolled language — the user may have
                            # switched manually since enrollment.
                            p = presence.get(name, {"last_seen": 0.0, "greeted": False})
                            absent_for = now - p["last_seen"]
                            is_returning = (
                                not p["greeted"] or absent_for >= FACE_ABSENT_SEC
                            )

                            if is_returning:
                                active_lang = state.get_active_lang()
                                greeting_lang = active_lang if active_lang in ("en", "ar") else "en"
                                greeting = (
                                    f"أهلاً {name}" if greeting_lang == "ar"
                                    else f"Hello {name}"
                                )
                                speech_queue.enqueue_no_overlap(greeting, greeting_lang)
                                logger.info(
                                    "Greeting %s in [%s] (absent %.0fs)",
                                    name, greeting_lang, absent_for,
                                )
                                presence[name] = {"last_seen": now, "greeted": True}
                            else:
                                presence[name]["last_seen"] = now

                        else:
                            color        = (0, 60, 220)
                            label_text   = f"Unknown  {conf:.0f}"
                            unknown_seen = True
                            last_face_name = ""
                            state.set_unknown_seen(True, now)
                            state.set_hud("Unknown face — press N to enroll")

                            if now - last_unknown_prompt > FACE_COOLDOWN_SEC:
                                logger.info("Unknown face — press N to enroll.")
                                last_unknown_prompt = now

                    except Exception as exc:
                        color      = (0, 60, 220)
                        label_text = "Error"
                        logger.error("Predict: %s", exc)

                cv2.rectangle(display, (x, y), (x+w, y+h), color, 2)
                cv2.putText(
                    display, label_text,
                    (x, max(30, y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2, cv2.LINE_AA,
                )

            state.set_current_person(person_this_frame)
            if not unknown_seen:
                state.set_unknown_seen(False)

            # ── Language indicator ────────────────────────────────────────────
            lang_badge = f"lang: {state.get_active_lang().upper()}"
            display = _draw_hud(display, lang_badge)
            cv2.imshow("InMoov — Face + Voice Assistant", display)

            key = cv2.waitKey(30) & 0xFF

            # ── N key OR voice enroll request ─────────────────────────────────
            do_enroll = (key == ord("n")) or state.consume_enroll_request()

            if do_enroll:
                _, last_unk_t = state.get_unknown_state()
                if unknown_seen or (time.time() - last_unk_t) < 10:
                    cv2.waitKey(1)
                    name_in = input(
                        "\n► Enter name to enroll (Enter to skip): "
                    ).strip()
                    if name_in:
                        _enroll(
                            cap, name_in,
                            recognizer, label_ids, id_to_name, model_ready_flag,
                        )
                    else:
                        print("Skipped.")
                else:
                    print("No recent unknown face. Show your face then press N.")

            elif key == ord("q"):
                state.running[0] = False
                break

    except KeyboardInterrupt:
        state.running[0] = False

    finally:
        cap.release()
        cv2.destroyAllWindows()
        cv2.waitKey(1)
        logger.info("Camera released.")
