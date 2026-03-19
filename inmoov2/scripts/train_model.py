"""
scripts/train_model.py
───────────────────────
(Re)train the LBPH face recognizer from all images in dataset/.
Run this after collecting new face images.

Usage:
    python scripts/train_model.py
"""

import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np
from config.settings import DATASET_DIR, TRAINER_PATH, LABELS_PATH, FACE_SIZE


def train():
    os.makedirs(os.path.dirname(TRAINER_PATH), exist_ok=True)

    if not os.path.isdir(DATASET_DIR):
        sys.exit(f"ERROR: dataset/ not found at {DATASET_DIR}\nRun collect_faces.py first.")

    persons = [p for p in os.listdir(DATASET_DIR)
               if os.path.isdir(os.path.join(DATASET_DIR, p))]
    if not persons:
        sys.exit("ERROR: No person folders in dataset/. Run collect_faces.py first.")

    print(f"Found {len(persons)} person(s): {', '.join(persons)}")

    faces      = []
    labels     = []
    label_ids  = {}
    current_id = 0

    for person in persons:
        label_ids[person] = current_id
        pid = current_id
        current_id += 1

        imgs = [f for f in os.listdir(os.path.join(DATASET_DIR, person))
                if f.endswith((".jpg", ".png"))]

        loaded = 0
        for img_name in imgs:
            img = cv2.imread(os.path.join(DATASET_DIR, person, img_name), cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            faces.append(cv2.resize(img, FACE_SIZE))
            labels.append(pid)
            loaded += 1

        print(f"  {person}: {loaded} image(s)")

    if not faces:
        sys.exit("ERROR: No valid images found in dataset/.")

    print(f"\nTraining LBPH on {len(faces)} images…")
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(labels))
    recognizer.save(TRAINER_PATH)

    with open(LABELS_PATH, "wb") as f:
        pickle.dump(label_ids, f)

    print(f"✓ Model  → {TRAINER_PATH}")
    print(f"✓ Labels → {LABELS_PATH}")
    print("You can now run  python main.py")


if __name__ == "__main__":
    train()
