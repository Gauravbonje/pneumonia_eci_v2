"""
base_config.py — Central configuration for ECI v2 framework.
Preserves all original constants, thresholds, paths, and hyperparameters from src/config.py.
Adds explicit device auto-detection documentation with safe fallback logging.
"""
import torch
import warnings
from pathlib import Path

# ── Device (explicit auto-detect with transparent fallback) ───────────────────
# Priority: Apple Silicon MPS -> NVIDIA CUDA -> CPU fallback
if torch.backends.mps.is_available():
    DEVICE = torch.device("mps")
    DEVICE_TYPE = "mps"
elif torch.cuda.is_available():
    DEVICE = torch.device("cuda")
    DEVICE_TYPE = "cuda"
else:
    DEVICE = torch.device("cpu")
    DEVICE_TYPE = "cpu"
    warnings.warn(
        "[configs.base_config] Neither MPS nor CUDA is available. "
        "Falling back to CPU. Execution will be significantly slower.",
        RuntimeWarning
    )

print(f"[configs.base_config] Active computational device: {DEVICE} ({DEVICE_TYPE})")

# ── Paths ─────────────────────────────────────────────────────────────────────
# Root directory is two levels up from this file: <PROJECT_ROOT>/configs/base_config.py
ROOT_DIR       = Path(__file__).resolve().parent.parent
DATA_DIR       = ROOT_DIR / "data" / "clahe"       # CLAHE-processed images
RAW_DIR        = ROOT_DIR / "data" / "processed"   # raw reorganized images
MASK_DIR       = ROOT_DIR / "data" / "lung_masks"  # lung segmentation masks
CHECKPOINT_DIR = ROOT_DIR / "outputs" / "checkpoints"
FIGURES_DIR    = ROOT_DIR / "outputs" / "figures"
REPORTS_DIR    = ROOT_DIR / "outputs" / "reports"

# Ensure output directories exist without error
for d in [CHECKPOINT_DIR, FIGURES_DIR, REPORTS_DIR, DATA_DIR, MASK_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Dataset Constants ─────────────────────────────────────────────────────────
CLASSES        = ["NORMAL", "PNEUMONIA"]
CLASS_TO_IDX   = {c: i for i, c in enumerate(CLASSES)}
NUM_CLASSES    = 1        # binary sigmoid output

# ── Model Architecture ────────────────────────────────────────────────────────
MODEL_NAME     = "efficientnet-b4"
IMG_SIZE       = 380      # EfficientNet-B4 native input size (spatial dimension: 380x380)
DROPOUT        = 0.4

# ── Training Hyperparameters ──────────────────────────────────────────────────
BATCH_SIZE      = 16      # safe for M2 16GB; reduce to 8 if encountering memory pressure
EPOCHS_HEAD     = 5       # phase 1: frozen backbone, train head only
EPOCHS_FINETUNE = 10      # phase 2: unfreeze top blocks + fine-tune
LR_HEAD         = 1e-4
LR_FINETUNE     = 1e-5
WEIGHT_DECAY    = 1e-4
LABEL_SMOOTH    = 0.1     # critical for noisy radiology labels
NUM_WORKERS     = 0       # 0 is fastest and prevents multiprocessing fork overhead on macOS MPS

# ── ECI v2 Decision Thresholds ────────────────────────────────────────────────
ECI_LOW_THRESHOLD  = 0.45  # below this -> flagged for mandatory radiologist review
ECI_HIGH_THRESHOLD = 0.70  # above this -> reliable prediction
CORNER_FRACTION    = 0.10  # border fraction considered as "corner region" (outer 10%)

# ── Explainable AI (XAI) Parameters ───────────────────────────────────────────
IG_STEPS       = 50       # Integrated Gradients steps (accuracy vs speed)
SHAP_N_BG      = 8        # SHAP background Gaussian noise samples
LIME_N_SAMPLES = 80       # LIME perturbation samples
LIME_N_FEATURES= 10       # LIME top features to highlight
XAI_EVAL_LIMIT = 10       # number of test samples to run full XAI on (baseline constraint)

# ── ECI Method Weights (Must sum to 1.0) ──────────────────────────────────────
# Weights justified by theoretical reliability in literature:
# Grad-CAM + IG are axiomatically grounded -> higher weight
# SHAP + LIME are approximation-based -> lower weight
METHOD_WEIGHTS = {
    "gradcam": 0.30,
    "ig":      0.30,
    "shap":    0.25,
    "lime":    0.15,
}
assert abs(sum(METHOD_WEIGHTS.values()) - 1.0) < 1e-6, "METHOD_WEIGHTS must sum to 1.0"

# ── Figure & Plotting Settings ────────────────────────────────────────────────
DPI            = 300      # publication-grade resolution
FIGURE_SIZE_S  = (5, 5)   # small square (ROC, confusion matrix)
FIGURE_SIZE_M  = (6, 4)   # medium (histograms, distributions)
FIGURE_SIZE_L  = (12, 8)  # large (XAI multi-panel)
