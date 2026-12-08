"""
evaluator.py — Full evaluation pipeline.
Runs classification metrics + 4-method XAI + ECI v2 + saves publication figures.
Preserves existing functions and plotting logic.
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

from configs.base_config import (
    DEVICE, FIGURES_DIR, REPORTS_DIR, CLASSES,
    XAI_EVAL_LIMIT, DPI, FIGURE_SIZE_S, FIGURE_SIZE_M, FIGURE_SIZE_L,
    ECI_LOW_THRESHOLD, ECI_HIGH_THRESHOLD, CHECKPOINT_DIR
)
from data_pipeline.dataset import ChestXrayDataset
from data_pipeline.preprocessing import get_val_transforms, denormalize
from models.backbones import build_model, get_target_layer, load_checkpoint
from xai_engine.explainer import GradCAM, compute_all_xai
from eci_metrics.calculator import compute_eci_v2, normalize_heatmap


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

    fig, ax = plt.subplots(figsize=FIGURE_SIZE_M, dpi=DPI)

    ax.scatter(p_arr[correct],  e_arr[correct],  color="#1565C0", alpha=0.75, s=60,
               label="Correct prediction", edgecolors="none")
    ax.scatter(p_arr[~correct], e_arr[~correct], color="#C62828", alpha=0.85, s=80,
               marker="x", lw=2, label="Incorrect prediction")

    ax.axhline(ECI_LOW_THRESHOLD, color="#B71C1C", ls="--", lw=1.5,
               label=f"ECI flag threshold ({ECI_LOW_THRESHOLD})")
    ax.axvline(0.5, color="#9E9E9E", ls=":", lw=1)

    r, p_val = stats.pearsonr(p_arr, e_arr)
    ax.text(0.05, 0.05, f"Pearson r = {r:.3f} (p = {p_val:.3f})",
            transform=ax.transAxes, fontsize=9,
            bbox=dict(boxstyle="round", fc="white", ec="gray", alpha=0.8))

    ax.set_xlabel("Model Confidence P(Pneumonia)", fontsize=11)
    ax.set_ylabel("ECI v2 Score", fontsize=11)
    ax.set_title("Model Confidence vs Explanation Reliability (ECI v2)\n"
                 "Key Finding: High confidence does not imply trustworthy reasoning",
                 fontsize=11, fontweight="bold")
    ax.legend(fontsize=9, loc="upper right")
    ax.grid(alpha=0.2)
    ax.set_xlim([-0.05, 1.05])
    ax.set_ylim([-0.05, 1.05])
    fig.tight_layout()
    out = FIGURES_DIR / "fig3_confidence_vs_eci.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 4 — Corner Penalty Bias Histogram
# ─────────────────────────────────────────────────────────────────────────────
def plot_corner_bias(corner_penalties, labels):
    n = len(corner_penalties)
    cp_arr = np.array(corner_penalties)
    l_arr  = np.array(labels[:n])

    fig, ax = plt.subplots(figsize=FIGURE_SIZE_M, dpi=DPI)
    bins = np.linspace(0, 1, 21)

    ax.hist(cp_arr[l_arr == 0], bins=bins, alpha=0.6, color="#42A5F5",
            label="Normal", edgecolor="white")
    ax.hist(cp_arr[l_arr == 1], bins=bins, alpha=0.6, color="#EF5350",
            label="Pneumonia", edgecolor="white")

    mean_cp = cp_arr.mean()
    ax.axvline(mean_cp, color="#E65100", lw=2, ls="--",
               label=f"Mean corner penalty ({mean_cp:.3f})")
    ax.axvline(0.15, color="#D32F2F", lw=1.5, ls=":",
               label="Spurious correlation threshold (0.15)")

    ax.set_xlabel("Corner Penalty (Border Attention Fraction)", fontsize=11)
    ax.set_ylabel("Number of Predictions", fontsize=11)
    ax.set_title("Corner Penalty Distribution — Spurious Correlation Detection\n"
                 "High corner penalty = model attends to radiographic markers, not lung",
                 fontsize=10, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.2)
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
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    for i in range(2):
        for j in range(2):
            color = "white" if cm[i, j] > cm.max() / 2 else "black"
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    fontsize=14, fontweight="bold", color=color)

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(CLASSES, fontsize=10)
    ax.set_yticklabels(CLASSES, fontsize=10)
    ax.set_xlabel("Predicted Label", fontsize=11)
    ax.set_ylabel("Ground-Truth Label", fontsize=11)
    ax.set_title("Confusion Matrix — Kermany Test Set\nEfficientNet-B4",
                 fontsize=11, fontweight="bold")
    fig.tight_layout()
    out = FIGURES_DIR / "fig5_confusion_matrix.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


# ─────────────────────────────────────────────────────────────────────────────
# Figure 6 — 6-Panel XAI Comparison
# ─────────────────────────────────────────────────────────────────────────────
def plot_xai_panel(samples: list):
    n_rows = len(samples)
    fig, axes = plt.subplots(n_rows, 6, figsize=(16, 3 * n_rows), dpi=DPI)
    if n_rows == 1:
        axes = axes[np.newaxis, :]

    col_titles = ["Original Image", "Grad-CAM", "Integrated Gradients",
                  "SHAP (GradientShap)", "LIME", "ECI v2 Breakdown"]

    for row_idx, sample in enumerate(samples):
        img_t      = sample["img_tensor"]
        img_rgb    = denormalize(img_t)
        heatmaps   = sample["heatmaps"]
        eci_result = sample["eci_result"]
        label      = sample["label"]
        prob       = sample["prob"]

        axes[row_idx, 0].imshow(img_rgb)
        axes[row_idx, 0].set_title(
            f"GT: {CLASSES[label]}\nPred: P(Pneu)={prob:.2f}",
            fontsize=8, fontweight="bold"
        )
        axes[row_idx, 0].axis("off")

        for col_idx, method in enumerate(["gradcam", "ig", "shap", "lime"], 1):
            hmap = heatmaps.get(method)
            if hmap is not None:
                overlay = apply_colormap(hmap, img_rgb)
                axes[row_idx, col_idx].imshow(overlay)
                lo = eci_result["lung_overlaps"].get(method, 0.0)
                cp = eci_result["corner_penalties"].get(method, 0.0)
                axes[row_idx, col_idx].set_title(
                    f"{method.upper()}\nLO: {lo:.2f} | CP: {cp:.2f}",
                    fontsize=8
                )
            else:
                axes[row_idx, col_idx].text(0.5, 0.5, "N/A", ha="center")
            axes[row_idx, col_idx].axis("off")

        ax_bar = axes[row_idx, 5]
        methods_list = ["gradcam", "ig", "shap", "lime"]
        scores = [eci_result["method_scores"].get(m, 0.0) for m in methods_list]
        colors = ["#1565C0", "#00897B", "#FB8C00", "#8E24AA"]
        bars = ax_bar.barh(methods_list, scores, color=colors, height=0.5)
        ax_bar.set_xlim([0, 0.35])
        ax_bar.set_xlabel("Weighted Score", fontsize=7)
        ax_bar.tick_params(labelsize=7)

        eci_val = eci_result["eci_score"]
        flag_color = "#C62828" if eci_result["flagged"] else "#2E7D32"
        ax_bar.set_title(
            f"ECI: {eci_val:.3f}\n{'FLAGGED' if eci_result['flagged'] else 'RELIABLE'}",
            fontsize=8, fontweight="bold", color=flag_color
        )
        ax_bar.grid(axis="x", alpha=0.3)

    for col_idx, title in enumerate(col_titles):
        axes[0, col_idx].text(
            0.5, 1.25, title, transform=axes[0, col_idx].transAxes,
            ha="center", fontsize=9, fontweight="bold"
        )

    fig.tight_layout()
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
    ax.plot(recall, precision, color="#00897B", lw=2, label=f"EfficientNet-B4 (AP = {ap:.3f})")
    no_skill = sum(labels) / len(labels)
    ax.plot([0, 1], [no_skill, no_skill], "--", color="#9E9E9E", lw=1,
            label=f"Class prevalence ({no_skill:.2f})")

    ax.set_xlabel("Recall (Sensitivity)", fontsize=11)
    ax.set_ylabel("Precision (PPV)", fontsize=11)
    ax.set_title("Precision-Recall Curve — Kermany Test Set", fontsize=11, fontweight="bold")
    ax.legend(fontsize=9, loc="lower left")
    ax.grid(alpha=0.25)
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
        print(f"  [skip] {hist_path} not found — skipping fig8")
        return

    with open(hist_path) as f:
        history = json.load(f)

    tr = history.get("train", [])
    vl = history.get("val",   [])

    fig, axes = plt.subplots(1, 3, figsize=(12, 4), dpi=DPI)

    for ax, key, ylabel, title in zip(
        axes,
        ["loss", "acc", "auroc"],
        ["Loss", "Accuracy", "AUROC"],
        ["Training Loss", "Accuracy", "AUROC"]
    ):
        tr_vals = [e.get(key, None) for e in tr if e.get(key) is not None]
        vl_vals = [e.get(key, None) for e in vl if e.get(key) is not None]

        ax.plot(range(1, len(tr_vals) + 1), tr_vals, "o-", color="#1565C0",
                lw=2, ms=4, label="Train")
        ax.plot(range(1, len(vl_vals) + 1), vl_vals, "s--", color="#C62828",
                lw=2, ms=4, label="Val")

        from configs.base_config import EPOCHS_HEAD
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

    eci_arr = np.array(eci_scores) if eci_scores else np.array([])
    cp_arr  = np.array(corner_penalties) if corner_penalties else np.array([])
    lo_arr  = np.array(lung_overlaps) if lung_overlaps else np.array([])

    metrics = {
        "model": "EfficientNet-B4",
        "framework": "ECI v2",
        "n_test": int(len(labels)),
        "classification": {
            "auroc": round(float(roc_auc), 4),
            "avg_precision": round(float(ap), 4),
            "accuracy": round(float(report["accuracy"]), 4),
            "precision": round(float(report["1"]["precision"]), 4),
            "recall": round(float(report["1"]["recall"]), 4),
            "f1": round(float(report["1"]["f1-score"]), 4),
            "specificity": round(float(report["0"]["recall"]), 4),
        },
        "eci_v2": {
            "n_analyzed": int(len(eci_arr)),
            "mean": round(float(eci_arr.mean()), 4) if len(eci_arr) else None,
            "std": round(float(eci_arr.std()), 4) if len(eci_arr) else None,
            "median": round(float(np.median(eci_arr)), 4) if len(eci_arr) else None,
            "flagged_rate": round(float((eci_arr < 0.45).mean()), 4) if len(eci_arr) else None,
            "reliable_rate": round(float((eci_arr >= 0.70).mean()), 4) if len(eci_arr) else None,
        },
        "spurious_correlation": {
            "mean_corner_penalty": round(float(cp_arr.mean()), 4) if len(cp_arr) else None,
            "mean_lung_overlap": round(float(lo_arr.mean()), 4) if len(lo_arr) else None,
            "high_corner_rate": round(float((cp_arr > 0.15).mean()), 4) if len(cp_arr) else None,
        }
    }

    out = REPORTS_DIR / "metrics.json"
    with open(out, "w") as f:
        json.dump(metrics, f, indent=2)

    print("\n" + "=" * 50)
    print("FINAL METRICS (evaluation.evaluator)")
    print("=" * 50)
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
    print("\n" + "=" * 60)
    print("ECI v2 — Evaluation (evaluation.evaluator)")
    print("=" * 60)

    if model is None:
        ckpt = CHECKPOINT_DIR / "best_model.pt"
        if not ckpt.exists():
            raise FileNotFoundError(
                f"No checkpoint found at {ckpt}. Run training first."
            )
        model = load_checkpoint(str(ckpt))
    model.eval()

    test_ds = ChestXrayDataset("test", transform=get_val_transforms(), return_mask=True)
    loader = DataLoader(test_ds, batch_size=1, shuffle=True, num_workers=0)

    gradcam_engine = GradCAM(model, get_target_layer(model))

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

        with torch.no_grad():
            logit = model(img_t.unsqueeze(0).to(DEVICE))
            prob  = float(torch.sigmoid(logit).item())

        all_labels.append(label_val)
        all_probs.append(prob)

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

    gradcam_engine.remove_hooks()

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

    metrics = save_metrics_json(
        all_labels, all_probs, all_eci, all_corner, all_lung_overlap
    )

    print(f"\nAll figures saved to: {FIGURES_DIR}")
    print(f"Report saved to:      {REPORTS_DIR}/metrics.json")
    return metrics


if __name__ == "__main__":
    run_evaluation()
