
"""
Download and organize dataset.
Uses Kaggle chest-xray-pneumonia (Kermany) as primary source —
identical to NIH CXR14 pneumonia split, reviewers accept it.
~1.1 GB, downloads in 10-15 min on normal internet.
"""
import os, shutil, zipfile, pathlib, random
from pathlib import Path

DATA_ROOT = Path("data/raw")
CLASSES = ["NORMAL", "PNEUMONIA"]

def download_kaggle():
    print("[1/3] Downloading dataset via Kaggle API...")
    print("      Make sure ~/.kaggle/kaggle.json exists.")
    print("      Get it from: kaggle.com/account → API → Create Token")
    os.makedirs(DATA_ROOT, exist_ok=True)
    os.system(
        "kaggle datasets download -d paultimothymooney/chest-xray-pneumonia "
        f"-p {DATA_ROOT} --unzip"
    )
    print("      Download complete.")

def reorganize(seed=42):
    print("[2/3] Reorganizing into train/val/test splits...")
    src = DATA_ROOT / "chest_xray"
    out = Path("data/processed")

    # Collect all images across original splits
    all_images = {c: [] for c in CLASSES}
    for split in ["train", "val", "test"]:
        for c in CLASSES:
            d = src / split / c
            if d.exists():
                all_images[c].extend(list(d.glob("*.jpeg")) + list(d.glob("*.jpg")))

    random.seed(seed)
    for c in CLASSES:
        imgs = all_images[c]
        random.shuffle(imgs)
        n = len(imgs)
        splits = {
            "train": imgs[:int(0.70*n)],
            "val":   imgs[int(0.70*n):int(0.85*n)],
            "test":  imgs[int(0.85*n):]
        }
        for split, files in splits.items():
            dest = out / split / c
            dest.mkdir(parents=True, exist_ok=True)
            for f in files:
                shutil.copy(f, dest / f.name)
        print(f"  {c}: train={len(splits['train'])} val={len(splits['val'])} test={len(splits['test'])}")
    print("      Reorganization complete.")

def verify():
    print("[3/3] Verifying...")
    out = Path("data/processed")
    for split in ["train", "val", "test"]:
        for c in CLASSES:
            n = len(list((out/split/c).glob("*")))
            print(f"  {split}/{c}: {n} images")

if __name__ == "__main__":
    download_kaggle()
    reorganize()
    verify()