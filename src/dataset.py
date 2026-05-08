"""
dataset.py — PyTorch Dataset for chest X-ray images.
Supports returning lung masks alongside images for ECI v2 computation.
"""
import torch
import numpy as np
import cv2
from torch.utils.data import Dataset
from pathlib import Path
from PIL import Image

from src.config import DATA_DIR, MASK_DIR, CLASSES, CLASS_TO_IDX


class ChestXrayDataset(Dataset):
    """
    Loads CLAHE-processed chest X-ray images with optional lung masks.

    Args:
        split       : "train" | "val" | "test"
        transform   : albumentations transform pipeline
        return_mask : if True, also returns lung mask and image path
        data_dir    : override default DATA_DIR (useful for testing on raw data)
    """

    def __init__(self, split: str, transform=None,
                 return_mask: bool = False, data_dir: Path = None):
        self.split       = split
        self.transform   = transform
        self.return_mask = return_mask
        self.data_dir    = data_dir or DATA_DIR

        self.samples    = []
        self.labels     = []
        self.mask_paths = []

        # Collect all image paths and labels
        for cls in CLASSES:
            cls_dir  = self.data_dir / split / cls
            mask_dir = MASK_DIR / split / cls
            if not cls_dir.exists():
                continue

            exts = ["*.png", "*.jpg", "*.jpeg"]
            files = []
            for ext in exts:
                files.extend(sorted(cls_dir.glob(ext)))

            for f in files:
                self.samples.append(f)
                self.labels.append(CLASS_TO_IDX[cls])
                # Try to find corresponding lung mask
                mask_path = mask_dir / (f.stem + "_mask.png")
                self.mask_paths.append(mask_path if mask_path.exists() else None)

        if len(self.samples) == 0:
            raise RuntimeError(
                f"No images found in {self.data_dir / split}. "
                f"Run preprocessing first: python -c \"from src.preprocessing import "
                f"preprocess_dataset; preprocess_dataset()\""
            )

        # Class distribution info (useful for debugging imbalance)
        from collections import Counter
        dist = Counter(self.labels)
        print(f"[Dataset] {split}: "
              + " | ".join(f"{CLASSES[k]}={v}" for k, v in sorted(dist.items())))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img_path = self.samples[idx]
        label    = self.labels[idx]

        # Load as RGB numpy array
        img = np.array(Image.open(img_path).convert("RGB"))

        # Apply albumentations transform
        if self.transform:
            augmented  = self.transform(image=img)
            img_tensor = augmented["image"]  # already ToTensorV2'd
        else:
            # Fallback: basic tensor conversion
            img_tensor = torch.from_numpy(
                img.transpose(2, 0, 1)
            ).float() / 255.0

        if self.return_mask:
            mp = self.mask_paths[idx]
            if mp is not None and mp.exists():
                mask = cv2.imread(str(mp), cv2.IMREAD_GRAYSCALE)
            else:
                # Fallback mask: assume center 70% is lung
                h = img_tensor.shape[-2]
                w = img_tensor.shape[-1]
                mask = np.zeros((h, w), dtype=np.uint8)
                y0, y1 = int(0.15 * h), int(0.85 * h)
                x0, x1 = int(0.10 * w), int(0.90 * w)
                mask[y0:y1, x0:x1] = 255

            return img_tensor, label, mask, str(img_path)

        return img_tensor, label


class InferenceDataset(Dataset):
    """
    Minimal dataset for single-image inference (clinical deployment mode).
    Accepts a list of image paths, applies val transform.
    """

    def __init__(self, image_paths: list, transform=None):
        self.paths     = [Path(p) for p in image_paths]
        self.transform = transform

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, idx):
        img = np.array(Image.open(self.paths[idx]).convert("RGB"))
        if self.transform:
            img = self.transform(image=img)["image"]
        else:
            img = torch.from_numpy(img.transpose(2, 0, 1)).float() / 255.0
        return img, str(self.paths[idx])
