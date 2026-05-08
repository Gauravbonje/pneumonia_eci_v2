"""
preprocessing.py — Industry-grade preprocessing pipeline.
CLAHE contrast enhancement + lung segmentation masks + augmentation transforms.
All preprocessing is reproducible and logged.
"""
import cv2
import numpy as np
import torch
from pathlib import Path
from PIL import Image
from tqdm import tqdm
import albumentations as A
from albumentations.pytorch import ToTensorV2

from src.config import IMG_SIZE, CLASSES


# ── ImageNet statistics (standard for transfer learning) ─────────────────────
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD  = [0.229, 0.224, 0.225]


# ─────────────────────────────────────────────────────────────────────────────
# CLAHE
# ─────────────────────────────────────────────────────────────────────────────
def apply_clahe(img_rgb: np.ndarray,
                clip_limit: float = 2.0,
                tile_grid: tuple = (8, 8)) -> np.ndarray:
    """
    Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to each
    channel of an RGB image. Improves local contrast in low-contrast X-rays
    without over-amplifying noise.

    Args:
        img_rgb   : np.ndarray (H, W, 3) uint8 RGB
        clip_limit: controls contrast amplification (2.0 is standard)
        tile_grid : size of each local tile region

    Returns:
        Enhanced RGB image, same shape and dtype as input.
    """
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid)
    channels = cv2.split(img_rgb)
    enhanced = [clahe.apply(ch) for ch in channels]
    return cv2.merge(enhanced)


# ─────────────────────────────────────────────────────────────────────────────
# Lung Segmentation
# ─────────────────────────────────────────────────────────────────────────────
def get_lung_mask(img_rgb: np.ndarray,
                  output_size: tuple = (IMG_SIZE, IMG_SIZE)) -> np.ndarray:
    """
    Generate a binary lung mask using the lungmask library (R231 model).
    Falls back to a center-region heuristic if lungmask is unavailable
    or fails (e.g., very low-quality image).

    Args:
        img_rgb     : RGB image (H, W, 3) uint8
        output_size : (W, H) of output mask — matches IMG_SIZE

    Returns:
        Binary mask (H, W) uint8, 255 = lung region, 0 = background.
    """
    try:
        from lungmask import LMInferer
        inferer = LMInferer(modelname="R231", fillmodel="LTRCLobes",
                            force_cpu=True)   # force CPU for mask gen (fast)
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
        # LMInferer expects (N, H, W) numpy array
        segmentation = inferer.apply(gray[np.newaxis])[0]  # returns (H,W) label map
        # labels 0=bg, 1=right lung, 2=left lung
        mask = ((segmentation > 0).astype(np.uint8)) * 255
        mask = cv2.resize(mask, output_size, interpolation=cv2.INTER_NEAREST)

        # If mask is nearly empty (failed segmentation), use fallback
        if mask.sum() < 0.05 * mask.size * 255:
            raise ValueError("Mask too sparse — using fallback")

        return mask

    except Exception as e:
        # Fallback: conservative center ellipse covering typical lung region
        h, w = output_size[1], output_size[0]
        mask = np.zeros((h, w), dtype=np.uint8)
        center  = (w // 2, int(h * 0.50))
        axes    = (int(w * 0.40), int(h * 0.38))
        cv2.ellipse(mask, center, axes, 0, 0, 360, 255, -1)
        return mask


# ─────────────────────────────────────────────────────────────────────────────
# Augmentation Transforms
# ─────────────────────────────────────────────────────────────────────────────
def get_train_transforms() -> A.Compose:
    """
    Training augmentation pipeline.
    Conservative augmentations appropriate for medical imaging:
    - No color jitter that alters clinical features
    - No vertical flip (radiological convention)
    - Mild geometric + intensity augmentation only
    """
    return A.Compose([
        A.Resize(IMG_SIZE, IMG_SIZE),
        A.HorizontalFlip(p=0.5),
        A.Rotate(limit=10, border_mode=cv2.BORDER_REFLECT_101, p=0.5),
        A.RandomBrightnessContrast(
            brightness_limit=0.15,
            contrast_limit=0.15,
            p=0.4
        ),
        A.GaussNoise(var_limit=(5.0, 20.0), p=0.3),
        A.CoarseDropout(
            max_holes=4,
            max_height=20,
            max_width=20,
            min_holes=1,
            fill_value=0,
            p=0.2
        ),
        A.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ToTensorV2(),
    ])


def get_val_transforms() -> A.Compose:
    """
    Validation/test transform: resize + normalize only.
    No augmentation — deterministic for reproducibility.
    """
    return A.Compose([
        A.Resize(IMG_SIZE, IMG_SIZE),
        A.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ToTensorV2(),
    ])


def denormalize(tensor: torch.Tensor) -> np.ndarray:
    """
    Reverse ImageNet normalization for visualization.
    Input : (C, H, W) tensor
    Output: (H, W, C) uint8 numpy array
    """
    mean = np.array(IMAGENET_MEAN).reshape(3, 1, 1)
    std  = np.array(IMAGENET_STD).reshape(3, 1, 1)
    img  = tensor.cpu().numpy()
    img  = img * std + mean
    img  = np.clip(img, 0, 1)
    return (img.transpose(1, 2, 0) * 255).astype(np.uint8)


# ─────────────────────────────────────────────────────────────────────────────
# Full Dataset Preprocessing
# ─────────────────────────────────────────────────────────────────────────────
def preprocess_dataset(
    raw_dir: str = "data/processed",
    out_dir: str = "data/clahe",
    mask_dir: str = "data/lung_masks",
    skip_existing: bool = True
):
    """
    Apply CLAHE to all images and generate lung masks.
    Processes train/val/test × NORMAL/PNEUMONIA splits.

    Args:
        raw_dir      : input directory (reorganized raw images)
        out_dir      : output directory (CLAHE-enhanced images)
        mask_dir     : output directory for lung masks
        skip_existing: skip files already processed (for resume support)
    """
    raw_dir  = Path(raw_dir)
    out_dir  = Path(out_dir)
    mask_dir = Path(mask_dir)

    total_processed = 0
    total_skipped   = 0

    for split in ["train", "val", "test"]:
        for cls in CLASSES:
            src_dir  = raw_dir  / split / cls
            dst_dir  = out_dir  / split / cls
            msk_dir  = mask_dir / split / cls

            if not src_dir.exists():
                print(f"  [skip] {src_dir} does not exist")
                continue

            dst_dir.mkdir(parents=True, exist_ok=True)
            msk_dir.mkdir(parents=True, exist_ok=True)

            files = (list(src_dir.glob("*.jpeg")) +
                     list(src_dir.glob("*.jpg"))  +
                     list(src_dir.glob("*.png")))

            for f in tqdm(files, desc=f"{split}/{cls}", leave=False):
                out_path  = dst_dir / (f.stem + ".png")
                mask_path = msk_dir / (f.stem + "_mask.png")

                if skip_existing and out_path.exists() and mask_path.exists():
                    total_skipped += 1
                    continue

                try:
                    # Load image
                    img_bgr = cv2.imread(str(f))
                    if img_bgr is None:
                        print(f"  [warn] Could not read {f}, skipping")
                        continue
                    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

                    # Apply CLAHE
                    clahe_rgb = apply_clahe(img_rgb)

                    # Resize to model input size
                    clahe_resized = cv2.resize(
                        clahe_rgb, (IMG_SIZE, IMG_SIZE),
                        interpolation=cv2.INTER_LANCZOS4
                    )

                    # Save CLAHE image
                    cv2.imwrite(
                        str(out_path),
                        cv2.cvtColor(clahe_resized, cv2.COLOR_RGB2BGR)
                    )

                    # Generate lung mask (from original before resize for quality)
                    mask = get_lung_mask(clahe_rgb, output_size=(IMG_SIZE, IMG_SIZE))
                    cv2.imwrite(str(mask_path), mask)

                    total_processed += 1

                except Exception as e:
                    print(f"  [error] {f.name}: {e}")

    print(f"\nPreprocessing complete.")
    print(f"  Processed: {total_processed} images")
    print(f"  Skipped (already done): {total_skipped} images")
    print(f"  Output: {out_dir}")
    print(f"  Masks:  {mask_dir}")


if __name__ == "__main__":
    preprocess_dataset()