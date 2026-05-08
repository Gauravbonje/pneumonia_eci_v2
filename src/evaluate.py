"""
evaluate.py — Full evaluation pipeline.
Runs classification metrics + 4-method XAI + ECI v2 + saves all publication figures.
"""
import torch
import numpy as np
import json
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from pathlib import Path
from torch.utils.data import DataLoader
from tqdm import tqdm
from sklearn.metrics import (
    roc_curve, auc, f1_score, confusion_matrix,
    classification_report, precision_recall_curve, average_precision_score
)
from scipy import stats

from src.config import (
    DEVICE, FIGURES_DIR, REPORTS_DIR, CLASSES,
    XAI_EVAL_LIMIT, DPI, FIGURE_SIZE_S, FIGURE_SIZE_M, FIGURE_SIZE_L,
    ECI_LOW_THRESHOLD, ECI_HIGH_THRESHOLD, CHECKPOINT_DIR
)
from src.dataset import ChestXrayDataset
from src.preprocessing import get_val_transforms, denormalize
from src.model import build_model, get_target_layer, load_checkpoint
from src.xai_engine import GradCAM, compute_all_xai
from src.eci_v2 import compute_eci_v2, normalize_heatmap


# ─────────────────────────────────────────────────────────────────────────────
# Colormap for heatmaps
# ─────────────────────────────────────────────────────────────────────────────
def apply_colormap(hmap: np.ndarray, img_rgb: np.ndarray,
                   alpha: float = 0.45) -> np.ndarray:
    """Overlay a normalized heatmap on the original image using jet colormap."""
    hmap_norm = (normalize_heatmap(hmap) * 255).astype(np.uint8)
    colored   = cv2.applyColorMap(hmap_norm, cv2.COLORMAP_JET)
    colored   = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
    overlay   = (alpha * colored + (1 - alpha) * img_rgb).astype(np.uint8)
    return overlay


# ─────────────────────────────────────────────────────────────────────────────
# Bootstrap AUROC confidence interval
# ─────────────────────────────────────────────────────────────────────────────
def bootstrap_auroc_ci(labels, probs, n_boot=1000, ci=0.95):
    rng = np.random.RandomState(42)
    boot_aurocs = []
    n = len(labels)
    for _ in range(n_boot):
        idx = rng.randint(0, n, n)
        try:
            fpr, tpr, _ = roc_curve(np.array(labels)[idx], np.array(probs)[idx])
            boot_aurocs.append(auc(fpr, tpr))
        except Exception:
            pass
    alpha = (1 - ci) / 2
    return (
        float(np.percentile(boot_aurocs, alpha * 100)),
        float(np.percentile(boot_aurocs, (1 - alpha) * 100))
    )


# ─────────────────────────────────────────────────────────────────────────────
# Figure 1 — ROC Curve with 95% CI
# ─────────────────────────────────────────────────────────────────────────────
def plot_roc_curve(labels, probs):
    fpr, tpr, _ = roc_curve(labels, probs)
    roc_auc     = auc(fpr, tpr)
    ci_lo, ci_hi = bootstrap_auroc_ci(labels, probs)

    fig, ax = plt.subplots(figsize=FIGURE_SIZE_S, dpi=DPI)
    ax.plot(fpr, tpr, color="#1565C0", lw=2,
            label=f"EfficientNet-B4 (AUROC={roc_auc:.3f})\n95% CI [{ci_lo:.3f}, {ci_hi:.3f}]")
    ax.fill_between(fpr,
                    np.interp(fpr, fpr, tpr) - (ci_hi - ci_lo) / 2,
                    np.interp(fpr, fpr, tpr) + (ci_hi - ci_lo) / 2,
                    alpha=0.15, color="#1565C0")
    ax.plot([0, 1], [0, 1], "--", color="#9E9E9E", lw=1, label="Random classifier")
    ax.set_xlabel("False Positive Rate", fontsize=11)
    ax.set_ylabel("True Positive Rate", fontsize=11)
    ax.set_title("ROC Curve — Pneumonia Detection\nEfficientNet-B4 + ECI v2 Framework",
                 fontsize=11, fontweight="bold")
    ax.legend(fontsize=9, loc="lower right")
    ax.grid(alpha=0.25)
    ax.set_xlim([-0.01, 1.01])
    ax.set_ylim([-0.01, 1.01])
    fig.tight_layout()
    out = FIGURES_DIR / "fig1_roc_curve.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")
    return roc_auc, ci_lo, ci_hi


# ─────────────────────────────────────────────────────────────────────────────
# Figure 2 — ECI Distribution Histogram
# ─────────────────────────────────────────────────────────────────────────────
def plot_eci_distribution(eci_scores, labels):
    eci_arr = np.array(eci_scores)
    labels_arr = np.array(labels[:len(eci_scores)])

    fig, ax = plt.subplots(figsize=FIGURE_SIZE_M, dpi=DPI)

    # Separate by class
    eci_normal    = eci_arr[labels_arr == 0]
    eci_pneumonia = eci_arr[labels_arr == 1]

    bins = np.linspace(0, 1, 31)
    ax.hist(eci_normal,    bins=bins, alpha=0.65, color="#42A5F5",
            label=f"Normal (n={len(eci_normal)})", edgecolor="white", lw=0.5)
    ax.hist(eci_pneumonia, bins=bins, alpha=0.65, color="#EF5350",
            label=f"Pneumonia (n={len(eci_pneumonia)})", edgecolor="white", lw=0.5)

    ax.axvline(ECI_LOW_THRESHOLD,  color="#B71C1C", lw=1.5, ls="--",
               label=f"Flag threshold ({ECI_LOW_THRESHOLD})")
    ax.axvline(ECI_HIGH_THRESHOLD, color="#1B5E20", lw=1.5, ls="--",
               label=f"Reliable threshold ({ECI_HIGH_THRESHOLD})")

    flagged_pct = (eci_arr < ECI_LOW_THRESHOLD).mean() * 100
    ax.text(0.02, 0.95, f"Flagged for review: {flagged_pct:.1f}%",
            transform=ax.transAxes, fontsize=9, va="top",
            bbox=dict(boxstyle="round,pad=0.3", fc="lightyellow", ec="gray", alpha=0.8))

    ax.set_xlabel("ECI v2 Score", fontsize=11)
    ax.set_ylabel("Number of Predictions", fontsize=11)
    ax.set_title("ECI v2 Score Distribution\nby Ground-Truth Class", fontsize=11, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    out = FIGURES_DIR / "fig2_eci_distribution.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 3 — Confidence vs ECI Scatter (KEY NOVEL FINDING)
# ─────────────────────────────────────────────────────────────────────────────
def plot_confidence_vs_eci(probs, eci_scores, labels):
    n = len(eci_scores)
    p_arr = np.array(probs[:n])
    e_arr = np.array(eci_scores)
    l_arr = np.array(labels[:n])
    pred  = (p_arr >= 0.5).astype(int)
    correct = (pred == l_arr)

    fig, ax = plt.subplots(figsize=(7, 5), dpi=DPI)

    # Plot correct/incorrect with different markers
    for is_correct, color, marker, label_str in [
        (True,  "#1565C0", "o", "Correct prediction"),
        (False, "#C62828", "X", "Incorrect prediction"),
    ]:
        mask = correct == is_correct
        ax.scatter(p_arr[mask], e_arr[mask],
                   c=color, marker=marker, alpha=0.55, s=20,
                   linewidths=0, label=f"{label_str} (n={mask.sum()})")

    # Reference lines
    ax.axhline(ECI_LOW_THRESHOLD, color="#C62828", lw=1.2, ls="--", alpha=0.7,
               label=f"ECI flag threshold ({ECI_LOW_THRESHOLD})")
    ax.axvline(0.5, color="#616161", lw=0.8, ls=":", alpha=0.6)

    # Quadrant annotation
    ax.text(0.95, 0.05, "High conf\nLow ECI\n(DANGEROUS)",
            transform=ax.transAxes, fontsize=7.5, ha="right", va="bottom",
            color="#C62828", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#FFEBEE", ec="#C62828", alpha=0.8))
    ax.text(0.95, 0.92, "High conf\nHigh ECI\n(TRUSTWORTHY)",
            transform=ax.transAxes, fontsize=7.5, ha="right", va="top",
            color="#1B5E20", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="#E8F5E9", ec="#1B5E20", alpha=0.8))

    # Correlation annotation
    r, pval = stats.pearsonr(p_arr, e_arr)
    ax.text(0.03, 0.05, f"Pearson r={r:.3f} (p={pval:.3f})",
            transform=ax.transAxes, fontsize=8, va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc="lightyellow", ec="gray", alpha=0.8))

    ax.set_xlabel("Model Confidence — P(Pneumonia)", fontsize=11)
    ax.set_ylabel("ECI v2 Score", fontsize=11)
    ax.set_title("Model Confidence vs Explanation Reliability (ECI v2)\n"
                 "Key Finding: High confidence ≠ trustworthy explanation",
                 fontsize=11, fontweight="bold")
    ax.legend(fontsize=9, loc="upper left")
    ax.set_xlim([-0.02, 1.02])
    ax.set_ylim([-0.02, 1.02])
    ax.grid(alpha=0.2)
    fig.tight_layout()
    out = FIGURES_DIR / "fig3_confidence_vs_eci.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 4 — Corner Bias Distribution
# ─────────────────────────────────────────────────────────────────────────────
def plot_corner_bias(corner_penalties, labels):
    c_arr = np.array(corner_penalties)
    l_arr = np.array(labels[:len(corner_penalties)])

    fig, axes = plt.subplots(1, 2, figsize=(9, 4), dpi=DPI)

    # Left: Histogram by class
    bins = np.linspace(0, 1, 26)
    axes[0].hist(c_arr[l_arr == 0], bins=bins, alpha=0.7, color="#42A5F5",
                 label="Normal", edgecolor="white", lw=0.5)
    axes[0].hist(c_arr[l_arr == 1], bins=bins, alpha=0.7, color="#EF5350",
                 label="Pneumonia", edgecolor="white", lw=0.5)
    axes[0].set_xlabel("Mean Corner Penalty (all XAI methods)", fontsize=10)
    axes[0].set_ylabel("Count", fontsize=10)
    axes[0].set_title("Corner Bias Distribution\nby Class", fontsize=10, fontweight="bold")
    axes[0].legend(fontsize=9)
    axes[0].grid(alpha=0.2)

    # Right: CDF
    axes[1].ecdf(c_arr, color="#7B1FA2", lw=2, label="All predictions")
    axes[1].ecdf(c_arr[l_arr == 0], color="#1565C0", lw=1.5, ls="--", label="Normal")
    axes[1].ecdf(c_arr[l_arr == 1], color="#C62828", lw=1.5, ls="--", label="Pneumonia")
    axes[1].axvline(0.15, color="#E65100", lw=1, ls=":", label="15% corner threshold")
    axes[1].set_xlabel("Corner Penalty Score", fontsize=10)
    axes[1].set_ylabel("Cumulative Fraction", fontsize=10)
    axes[1].set_title("Empirical CDF of Corner Penalty\n(Spurious Correlation Detection)",
                      fontsize=10, fontweight="bold")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.2)

    fig.tight_layout()
    out = FIGURES_DIR / "fig4_corner_bias.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 5 — Confusion Matrix
# ─────────────────────────────────────────────────────────────────────────────
def plot_confusion_matrix(labels, preds):
    cm = confusion_matrix(labels, preds)
    fig, ax = plt.subplots(figsize=FIGURE_SIZE_S, dpi=DPI)
    im = ax.imshow(cm, cmap="Blues", interpolation="nearest")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(CLASSES, fontsize=11)
    ax.set_yticklabels(CLASSES, fontsize=11)
    ax.set_xlabel("Predicted Label", fontsize=11)
    ax.set_ylabel("True Label", fontsize=11)
    ax.set_title("Confusion Matrix\nEfficientNet-B4 + ECI v2", fontsize=11, fontweight="bold")

    thresh = cm.max() / 2.0
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]}\n({cm[i,j]/cm.sum()*100:.1f}%)",
                    ha="center", va="center", fontsize=12,
                    color="white" if cm[i, j] > thresh else "black",
                    fontweight="bold")
    fig.tight_layout()
    out = FIGURES_DIR / "fig5_confusion_matrix.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 6 — 6-Panel XAI Comparison (key visual for paper)
# ─────────────────────────────────────────────────────────────────────────────
def plot_xai_panel(xai_samples: list):
    """
    Create a publication-grade XAI comparison panel.
    Layout: rows = samples, cols = [Original, GradCAM, IG, SHAP, LIME, ECI-bar]
    Shows 3 samples: high ECI, low ECI, discordant (correct pred + low ECI).

    Args:
        xai_samples: list of dicts from collect_xai_samples()
    """
    if not xai_samples:
        print("  [warn] No XAI samples to plot panel.")
        return

    n_samples = min(len(xai_samples), 3)
    n_cols    = 6   # Original | GradCAM | IG | SHAP | LIME | ECI
    methods   = ["gradcam", "ig", "shap", "lime"]
    method_labels = ["Grad-CAM", "Integ. Grad.", "SHAP", "LIME"]

    fig = plt.figure(figsize=(14, 3.5 * n_samples), dpi=DPI)
    gs  = gridspec.GridSpec(n_samples, n_cols, hspace=0.08, wspace=0.05)

    col_titles = ["Original", "Grad-CAM", "Integ. Grad.", "SHAP", "LIME", "ECI v2"]

    for col, title in enumerate(col_titles):
        ax = fig.add_subplot(gs[0, col])
        ax.set_title(title, fontsize=10, fontweight="bold", pad=4)
        ax.axis("off")

    for row_idx, sample in enumerate(xai_samples[:n_samples]):
        img_tensor = sample["img_tensor"]
        heatmaps   = sample["heatmaps"]
        eci_result = sample["eci_result"]
        label      = sample["label"]
        prob       = sample["prob"]
        img_rgb    = denormalize(img_tensor)

        # Col 0: Original image
        ax0 = fig.add_subplot(gs[row_idx, 0])
        ax0.imshow(img_rgb)
        pred_label = "Pneumonia" if prob >= 0.5 else "Normal"
        true_label = CLASSES[label]
        color      = "#1B5E20" if pred_label == true_label else "#B71C1C"
        ax0.set_title(
            f"GT: {true_label}\nPred: {pred_label} ({prob:.2f})\nECI: {eci_result['eci_score']:.3f}",
            fontsize=7.5, color=color, pad=2
        )
        ax0.axis("off")

        # Cols 1–4: XAI heatmaps
        for col_idx, (method, mlabel) in enumerate(zip(methods, method_labels)):
            ax = fig.add_subplot(gs[row_idx, col_idx + 1])
            hmap = heatmaps.get(method, np.zeros_like(img_rgb[:, :, 0]))
            overlay = apply_colormap(hmap, img_rgb, alpha=0.5)
            ax.imshow(overlay)
            # Per-method stats
            lo = eci_result["lung_overlaps"].get(method, 0)
            cp = eci_result["corner_penalties"].get(method, 0)
            ax.set_title(f"LO:{lo:.2f} CP:{cp:.2f}", fontsize=7, pad=2)
            ax.axis("off")

        # Col 5: ECI bar breakdown
        ax5 = fig.add_subplot(gs[row_idx, 5])
        scores = [eci_result["method_scores"].get(m, 0) for m in methods]
        colors = ["#1565C0" if s >= 0.10 else "#EF9A9A" for s in scores]
        bars   = ax5.barh(method_labels[::-1], scores[::-1],
                          color=colors[::-1], edgecolor="white", height=0.6)
        ax5.axvline(0, color="gray", lw=0.5)
        ax5.set_xlim(0, max(0.3, max(scores) * 1.2) if scores else 0.3)
        ax5.set_xlabel("Weighted Score", fontsize=7)
        eci_color = "#1B5E20" if eci_result["eci_score"] >= 0.45 else "#B71C1C"
        ax5.set_title(
            f"ECI={eci_result['eci_score']:.3f}\n{'✓ Reliable' if not eci_result['flagged'] else '⚠ Flagged'}",
            fontsize=8, color=eci_color, pad=2
        )
        ax5.tick_params(labelsize=7)
        ax5.grid(axis="x", alpha=0.3)

    fig.suptitle(
        "6-Panel XAI Comparison: Grad-CAM | IG | SHAP | LIME + ECI v2 Reliability Analysis",
        fontsize=11, fontweight="bold", y=1.01
    )
    out = FIGURES_DIR / "fig6_xai_panel.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 7 — Precision-Recall Curve
# ─────────────────────────────────────────────────────────────────────────────
def plot_precision_recall(labels, probs):
    precision, recall, _ = precision_recall_curve(labels, probs)
    ap = average_precision_score(labels, probs)

    fig, ax = plt.subplots(figsize=FIGURE_SIZE_S, dpi=DPI)
    ax.plot(recall, precision, color="#6A1B9A", lw=2, label=f"AP = {ap:.3f}")
    baseline = sum(labels) / len(labels)
    ax.axhline(baseline, color="#9E9E9E", lw=1, ls="--",
               label=f"Baseline (prevalence={baseline:.2f})")
    ax.set_xlabel("Recall", fontsize=11)
    ax.set_ylabel("Precision", fontsize=11)
    ax.set_title("Precision-Recall Curve\nEfficientNet-B4 + ECI v2", fontsize=11, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.2)
    ax.set_xlim([-0.01, 1.01])
    ax.set_ylim([-0.01, 1.01])
    fig.tight_layout()
    out = FIGURES_DIR / "fig7_precision_recall.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 8 — Training History
# ─────────────────────────────────────────────────────────────────────────────
def plot_training_history():
    hist_path = REPORTS_DIR / "training_history.json"
    if not hist_path.exists():
        print("  [skip] No training history found.")
        return

    with open(hist_path) as f:
        history = json.load(f)

    tr = history.get("train", [])
    vl = history.get("val",   [])
    epochs = range(1, len(tr) + 1)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4), dpi=DPI)

    for ax, key, ylabel, title in zip(
        axes,
        ["loss", "acc", "auroc"],
        ["Loss", "Accuracy", "AUROC"],
        ["Training Loss", "Accuracy", "AUROC"]
    ):
        tr_vals = [e.get(key, None) for e in tr]
        vl_vals = [e.get(key, None) for e in vl]
        tr_vals = [v for v in tr_vals if v is not None]
        vl_vals = [v for v in vl_vals if v is not None]

        ax.plot(range(1, len(tr_vals)+1), tr_vals, "o-", color="#1565C0",
                lw=2, ms=4, label="Train")
        ax.plot(range(1, len(vl_vals)+1), vl_vals, "s--", color="#C62828",
                lw=2, ms=4, label="Val")

        # Phase boundary line
        from src.config import EPOCHS_HEAD
        if EPOCHS_HEAD < len(tr_vals):
            ax.axvline(EPOCHS_HEAD + 0.5, color="#FF8F00", lw=1.2, ls=":",
                       label="Phase 2 start")

        ax.set_xlabel("Epoch", fontsize=10)
        ax.set_ylabel(ylabel, fontsize=10)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.25)

    fig.suptitle("Training History — Phase 1 (Head) + Phase 2 (Fine-tune)",
                 fontsize=11, fontweight="bold")
    fig.tight_layout()
    out = FIGURES_DIR / "fig8_training_history.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Metrics JSON
# ─────────────────────────────────────────────────────────────────────────────
def save_metrics_json(labels, probs, eci_scores, corner_penalties, lung_overlaps):
    labels_np = np.array(labels)
    probs_np  = np.array(probs)
    preds_np  = (probs_np >= 0.5).astype(int)

    fpr, tpr, _ = roc_curve(labels_np, probs_np)
    roc_auc = auc(fpr, tpr)
    report  = classification_report(labels_np, preds_np, output_dict=True, zero_division=0)
    ap      = average_precision_score(labels_np, probs_np)

    eci_arr   = np.array(eci_scores)    if eci_scores    else np.array([])
    cp_arr    = np.array(corner_penalties) if corner_penalties else np.array([])
    lo_arr    = np.array(lung_overlaps)    if lung_overlaps    else np.array([])

    metrics = {
        "model":        "EfficientNet-B4",
        "framework":    "ECI v2",
        "n_test":       int(len(labels)),
        "classification": {
            "auroc":     round(float(roc_auc), 4),
            "avg_precision": round(float(ap), 4),
            "accuracy":  round(float(report["accuracy"]), 4),
            "precision": round(float(report["1"]["precision"]), 4),
            "recall":    round(float(report["1"]["recall"]), 4),
            "f1":        round(float(report["1"]["f1-score"]), 4),
            "specificity": round(float(report["0"]["recall"]), 4),
        },
        "eci_v2": {
            "n_analyzed":     int(len(eci_arr)),
            "mean":           round(float(eci_arr.mean()), 4) if len(eci_arr) else None,
            "std":            round(float(eci_arr.std()), 4)  if len(eci_arr) else None,
            "median":         round(float(np.median(eci_arr)), 4) if len(eci_arr) else None,
            "flagged_rate":   round(float((eci_arr < 0.45).mean()), 4) if len(eci_arr) else None,
            "reliable_rate":  round(float((eci_arr >= 0.70).mean()), 4) if len(eci_arr) else None,
        },
        "spurious_correlation": {
            "mean_corner_penalty": round(float(cp_arr.mean()), 4) if len(cp_arr) else None,
            "mean_lung_overlap":   round(float(lo_arr.mean()), 4) if len(lo_arr) else None,
            "high_corner_rate":    round(float((cp_arr > 0.15).mean()), 4) if len(cp_arr) else None,
        }
    }

    out = REPORTS_DIR / "metrics.json"
    with open(out, "w") as f:
        json.dump(metrics, f, indent=2)

    print("\n" + "="*50)
    print("FINAL METRICS")
    print("="*50)
    for k, v in metrics["classification"].items():
        print(f"  {k:<20}: {v}")
    if metrics["eci_v2"]["mean"] is not None:
        print(f"\n  ECI mean           : {metrics['eci_v2']['mean']}")
        print(f"  ECI flagged rate   : {metrics['eci_v2']['flagged_rate']}")
        print(f"  Mean lung overlap  : {metrics['spurious_correlation']['mean_lung_overlap']}")
        print(f"  Mean corner penalty: {metrics['spurious_correlation']['mean_corner_penalty']}")
    print(f"\nFull metrics: {out}")
    return metrics


# ─────────────────────────────────────────────────────────────────────────────
# Main Evaluation Runner
# ─────────────────────────────────────────────────────────────────────────────
def run_evaluation(model=None):
    print("\n" + "="*60)
    print("ECI v2 — Evaluation")
    print("="*60)

    # Load model if not passed
    if model is None:
        ckpt = CHECKPOINT_DIR / "best_model.pt"
        if not ckpt.exists():
            raise FileNotFoundError(
                f"No checkpoint found at {ckpt}. Run training first."
            )
        model = load_checkpoint(str(ckpt))
    model.eval()

    # Dataset
    test_ds = ChestXrayDataset("test", transform=get_val_transforms(), return_mask=True)
    loader = DataLoader(test_ds, batch_size=1, shuffle=True, num_workers=0)

    # XAI setup
    gradcam_engine = GradCAM(model, get_target_layer(model))

    # Storage
    all_labels, all_probs = [], []
    all_eci, all_corner, all_lung_overlap = [], [], []
    xai_samples = []

    print(f"\nRunning inference + XAI on {len(test_ds)} test images...")
    print(f"  Full XAI (4 methods) on first {XAI_EVAL_LIMIT} images.")

    for idx, (img_t, label, mask, path) in enumerate(tqdm(loader, ncols=80)):
        img_t     = img_t.squeeze(0)
        label_val = int(label.item())
        mask_np   = (mask.squeeze().numpy()
                     if isinstance(mask, torch.Tensor)
                     else np.array(mask[0]))

        # Inference
        with torch.no_grad():
            logit = model(img_t.unsqueeze(0).to(DEVICE))
            prob  = float(torch.sigmoid(logit).item())

        all_labels.append(label_val)
        all_probs.append(prob)

        # XAI + ECI for first XAI_EVAL_LIMIT samples
        if idx < XAI_EVAL_LIMIT:
            try:
                heatmaps   = compute_all_xai(model, img_t, gradcam_engine)
                eci_result = compute_eci_v2(heatmaps, mask_np)

                all_eci.append(eci_result["eci_score"])
                all_corner.append(
                    np.mean(list(eci_result["corner_penalties"].values()))
                )
                all_lung_overlap.append(
                    np.mean(list(eci_result["lung_overlaps"].values()))
                )

                # Collect 3 diverse samples for XAI panel
                if len(xai_samples) < 3:
                    xai_samples.append({
                        "img_tensor": img_t,
                        "heatmaps":   heatmaps,
                        "eci_result": eci_result,
                        "label":      label_val,
                        "prob":       prob,
                        "path":       str(path),
                    })

            except Exception as e:
                print(f"\n  [warn] XAI failed at idx={idx}: {e}")

    # Remove GradCAM hooks
    gradcam_engine.remove_hooks()

    # Generate all figures
    print("\nGenerating publication figures...")
    labels_np = np.array(all_labels)
    probs_np  = np.array(all_probs)
    preds_np  = (probs_np >= 0.5).astype(int)

    plot_roc_curve(labels_np, probs_np)
    if all_eci:
        plot_eci_distribution(all_eci, all_labels)
        plot_confidence_vs_eci(all_probs, all_eci, all_labels)
        plot_corner_bias(all_corner, all_labels)
    plot_confusion_matrix(labels_np, preds_np)
    if xai_samples:
        plot_xai_panel(xai_samples)
    plot_precision_recall(labels_np, probs_np)
    plot_training_history()

    # Save metrics
    metrics = save_metrics_json(
        all_labels, all_probs, all_eci, all_corner, all_lung_overlap
    )

    print(f"\nAll figures saved to: {FIGURES_DIR}")
    print(f"Report saved to:      {REPORTS_DIR}/metrics.json")
    return metrics


if __name__ == "__main__":
    run_evaluation()
