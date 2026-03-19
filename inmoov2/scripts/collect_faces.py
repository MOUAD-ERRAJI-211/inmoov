"""
scripts/collect_faces.py
─────────────────────────
Standalone script to collect face images for a new person.
Run this BEFORE train_model.py when adding someone for the first time.

Usage:
    python scripts/collect_faces.py
    python scripts/collect_faces.py --name Alice --count 40
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
from config.settings import (
    DATASET_DIR, COLLECT_SAMPLES, CAMERA_INDEX,
    FACE_SIZE, CASCADE_SCALE, CASCADE_NEIGHBORS, CASCADE_MIN_SIZE,
)


def collect(name: str, n: int) -> None:
    save_dir = os.path.join(DATASET_DIR, name)
    os.makedirs(save_dir, exist_ok=True)
    existing = len([f for f in os.listdir(save_dir) if f.endswith(".jpg")])

    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    cap = cv2.VideoCapture(
        CAMERA_INDEX,
        cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY
    )
    if not cap.isOpened():
        print("ERROR: Could not open camera.")
        return

    count  = 0
    target = existing + n
    print(f"Collecting {n} images for '{name}'. Look at the camera. Press Q to stop.")

    while count < n:
        ret, frame = cap.read()
        if not ret:
            continue

        gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(
            gray, CASCADE_SCALE, CASCADE_NEIGHBORS, minSize=CASCADE_MIN_SIZE
        )

        for (x, y, w, h) in faces:
            crop    = gray[y:y+h, x:x+w]
            resized = cv2.resize(crop, FACE_SIZE)
            if (existing + count) < target:
                cv2.imwrite(os.path.join(save_dir, f"{existing + count}.jpg"), resized)
                count += 1
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 220, 0), 2)

        cv2.rectangle(frame, (0, 0), (frame.shape[1], 50), (0, 0, 0), -1)
        cv2.putText(
            frame, f"'{name}': {count}/{n}",
            (10, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2
        )
        cv2.imshow(f"Collecting — {name}", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"✓ Collected {count} images for '{name}'.")
    print("Next: run  python scripts/train_model.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name",  default=None)
    ap.add_argument("--count", type=int, default=COLLECT_SAMPLES)
    args = ap.parse_args()
    name = args.name or input("Person's name: ").strip()
    if not name:
        sys.exit("Name cannot be empty.")
    collect(name, args.count)


if __name__ == "__main__":
    main()
