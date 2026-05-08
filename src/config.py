"""
config.py — Central configuration for ECI v2 framework.
All hyperparameters, paths, and device settings in one place.
"""
import torch
from pathlib import Path

# ── Device (auto-detect: MPS > CUDA > CPU) ───────────────────────────────────
DEVICE = (
    torch.device("mps")
    if torch.backends.mps.is_available()
    else torch.device("cuda")
    if torch.cuda.is_available()
    else torch.device("cpu")
)
print(f"[config] Using device: {DEVICE}")

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT_DIR       = Path(__file__).parent.parent
DATA_DIR       = ROOT_DIR / "data" / "clahe"       # CLAHE-processed images
RAW_DIR        = ROOT_DIR / "data" / "processed"   # raw reorganized images
MASK_DIR       = ROOT_DIR / "data" / "lung_masks"  # lung segmentation masks
CHECKPOINT_DIR = ROOT_DIR / "outputs" / "checkpoints"
FIGURES_DIR    = ROOT_DIR / "outputs" / "figures"
REPORTS_DIR    = ROOT_DIR / "outputs" / "reports"

for d in [CHECKPOINT_DIR, FIGURES_DIR, REPORTS_DIR, DATA_DIR, MASK_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Dataset ───────────────────────────────────────────────────────────────────
CLASSES        = ["NORMAL", "PNEUMONIA"]
CLASS_TO_IDX   = {c: i for i, c in enumerate(CLASSES)}
NUM_CLASSES    = 1        # binary sigmoid output

# ── Model ─────────────────────────────────────────────────────────────────────
MODEL_NAME     = "efficientnet-b4"
IMG_SIZE       = 380      # EfficientNet-B4 native input size
DROPOUT        = 0.4

# ── Training ─────────────────────────────────────────────────────────────────
BATCH_SIZE      = 16      # safe for M2 16GB; reduce to 8 for 8GB
EPOCHS_HEAD     = 5       # phase 1: frozen backbone, train head only
EPOCHS_FINETUNE = 10      # phase 2: unfreeze top blocks + fine-tune
LR_HEAD         = 1e-4
LR_FINETUNE     = 1e-5
WEIGHT_DECAY    = 1e-4
LABEL_SMOOTH    = 0.1     # critical for noisy radiology labels
NUM_WORKERS     = 2       # safe for M2; set 0 if DataLoader hangs

# ── ECI v2 thresholds ─────────────────────────────────────────────────────────
ECI_LOW_THRESHOLD  = 0.45  # below this → flagged for radiologist review
ECI_HIGH_THRESHOLD = 0.70  # above this → reliable prediction
CORNER_FRACTION    = 0.10  # border fraction considered as "corner region"

# ── XAI ───────────────────────────────────────────────────────────────────────
IG_STEPS       = 50       # Integrated Gradients steps (accuracy vs speed)
SHAP_N_BG      = 8        # SHAP background samples
LIME_N_SAMPLES = 80       # LIME perturbation samples (reduce if slow)
LIME_N_FEATURES= 10       # LIME top features to highlight
XAI_EVAL_LIMIT = 10      # number of test samples to run full XAI on

# ── ECI method weights (must sum to 1.0) ─────────────────────────────────────
# Weights justified by theoretical reliability in literature:
# Grad-CAM + IG are axiomatically grounded → higher weight
# SHAP + LIME are approximation-based → lower weight
METHOD_WEIGHTS = {
    "gradcam": 0.30,
    "ig":      0.30,
    "shap":    0.25,
    "lime":    0.15,
}
assert abs(sum(METHOD_WEIGHTS.values()) - 1.0) < 1e-6, "Weights must sum to 1"

# ── Figure settings ──────────────────────────────────────────────────────────
DPI            = 300      # publication-grade
FIGURE_SIZE_S  = (5, 5)   # small square (ROC, confusion matrix)
FIGURE_SIZE_M  = (6, 4)   # medium (histograms, distributions)
FIGURE_SIZE_L  = (12, 8)  # large (XAI panel)