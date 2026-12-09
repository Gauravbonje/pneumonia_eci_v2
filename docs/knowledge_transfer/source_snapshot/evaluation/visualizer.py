"""
visualizer.py — Standalone visualization utilities.
Single-image inference + clinical flag report + ECI radar chart.
Preserves existing functions and plotting logic.
"""
import torch
import numpy as np
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from PIL import Image

from configs.base_config import (
    DEVICE, FIGURES_DIR, CLASSES,
    ECI_LOW_THRESHOLD, ECI_HIGH_THRESHOLD, DPI, METHOD_WEIGHTS,
    IMG_SIZE, CHECKPOINT_DIR
)
from data_pipeline.preprocessing import get_val_transforms, denormalize, apply_clahe, get_lung_mask
from models.backbones import load_checkpoint, get_target_layer
from xai_engine.explainer import GradCAM, compute_all_xai
from eci_metrics.calculator import compute_eci_v2, normalize_heatmap


def apply_colormap(hmap: np.ndarray, img_rgb: np.ndarray, alpha=0.5) -> np.ndarray:
    hmap_u8 = (normalize_heatmap(hmap) * 255).astype(np.uint8)
    colored = cv2.applyColorMap(hmap_u8, cv2.COLORMAP_JET)
    colored = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
    return (alpha * colored + (1 - alpha) * img_rgb).astype(np.uint8)


def infer_single(image_path: str, checkpoint_path: str = None) -> dict:
    """
    Run full inference pipeline on a single image.

    Args:
        image_path     : path to chest X-ray image
        checkpoint_path: path to model .pt file (uses default if None)

    Returns:
        dict with prediction, ECI score, flag status, and heatmaps
    """
    ckpt = checkpoint_path or str(CHECKPOINT_DIR / "best_model.pt")
    model = load_checkpoint(ckpt)
    model.eval()

    # Load and preprocess
    img_bgr = cv2.imread(str(image_path))
    if img_bgr is None:
        raise FileNotFoundError(f"Could not load image at path: {image_path}")
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    img_clahe = apply_clahe(img_rgb)

    transform  = get_val_transforms()
    img_tensor = transform(image=img_clahe)["image"]

    # Inference
    with torch.no_grad():
        logit = model(img_tensor.unsqueeze(0).to(DEVICE))
        prob  = float(torch.sigmoid(logit).item())

    prediction = "PNEUMONIA" if prob >= 0.5 else "NORMAL"
    confidence = prob if prob >= 0.5 else 1 - prob

    # XAI
    gradcam_engine = GradCAM(model, get_target_layer(model))
    heatmaps = compute_all_xai(model, img_tensor, gradcam_engine)
    gradcam_engine.remove_hooks()

    # Lung mask
    lung_mask = get_lung_mask(img_clahe, output_size=(IMG_SIZE, IMG_SIZE))

    # ECI
    eci_result = compute_eci_v2(heatmaps, lung_mask)

    return {
        "image_path":  str(image_path),
        "prediction":  prediction,
        "probability": prob,
        "confidence":  confidence,
        "img_tensor":  img_tensor,
        "img_rgb":     denormalize(img_tensor),
        "lung_mask":   lung_mask,
        "heatmaps":    heatmaps,
        "eci_result":  eci_result,
    }


def save_clinical_report(result: dict, out_path: str = None):
    """
    Generate a single-page clinical report figure for one image.
    Layout: image | 4 XAI overlays | ECI breakdown
    """
    img_rgb    = result["img_rgb"]
    heatmaps   = result["heatmaps"]
    eci_result = result["eci_result"]
    prob       = result["probability"]
    pred       = result["prediction"]

    methods       = ["gradcam", "ig", "shap", "lime"]
    method_labels = ["Grad-CAM", "Integ. Grad.", "SHAP", "LIME"]

    fig = plt.figure(figsize=(14, 4), dpi=DPI)
    gs  = plt.GridSpec(1, 7, figure=fig, wspace=0.08)

    # Original
    ax0 = fig.add_subplot(gs[0, 0])
    ax0.imshow(img_rgb)
    pred_color = "#B71C1C" if pred == "PNEUMONIA" else "#1B5E20"
    ax0.set_title(f"Input X-Ray\n{pred} ({prob:.3f})", fontsize=9,
                  color=pred_color, fontweight="bold")
    ax0.axis("off")

    # 4 XAI overlays
    for i, (method, mlabel) in enumerate(zip(methods, method_labels)):
        ax = fig.add_subplot(gs[0, i + 1])
        hmap = heatmaps.get(method, np.zeros_like(img_rgb[:, :, 0], dtype=np.float32))
        overlay = apply_colormap(hmap, img_rgb, alpha=0.5)
        ax.imshow(overlay)
        lo = eci_result["lung_overlaps"].get(method, 0)
        cp = eci_result["corner_penalties"].get(method, 0)
        ms = eci_result["method_scores"].get(method, 0)
        ax.set_title(f"{mlabel}\nLO:{lo:.2f} CP:{cp:.2f}\nScore:{ms:.3f}", fontsize=7.5)
        ax.axis("off")

    # ECI summary panel
    ax6 = fig.add_subplot(gs[0, 5])
    eci_score = eci_result["eci_score"]
    eci_color = "#1B5E20" if eci_score >= ECI_HIGH_THRESHOLD else (
        "#E65100" if eci_score >= ECI_LOW_THRESHOLD else "#B71C1C"
    )
    scores = [eci_result["method_scores"].get(m, 0) for m in methods]
    bars = ax6.barh(method_labels[::-1], scores[::-1],
                    color=["#42A5F5", "#66BB6A", "#FFA726", "#EF5350"][::-1],
                    edgecolor="white", height=0.6)
    ax6.set_xlim(0, max(0.3, max(scores) * 1.3) if any(scores) else 0.3)
    ax6.set_title(f"ECI v2: {eci_score:.3f}\n{eci_result['flag_reason'][:30]}",
                  fontsize=8, color=eci_color, fontweight="bold")
    ax6.tick_params(labelsize=7)
    ax6.grid(axis="x", alpha=0.3)

    # Agreement text
    ax7 = fig.add_subplot(gs[0, 6])
    ax7.axis("off")
    lines = [
        f"Agreement: {eci_result['agreement']:.3f}",
        "",
        "Lung Overlaps:",
    ] + [f"  {m}: {eci_result['lung_overlaps'].get(m,0):.3f}" for m in methods] + [
        "",
        "Corner Penalties:",
    ] + [f"  {m}: {eci_result['corner_penalties'].get(m,0):.3f}" for m in methods]
    ax7.text(0.05, 0.95, "\n".join(lines), transform=ax7.transAxes,
             fontsize=7, va="top", family="monospace",
             bbox=dict(boxstyle="round,pad=0.4", fc="#F5F5F5", ec="gray", alpha=0.9))
    ax7.set_title("Details", fontsize=9, fontweight="bold")

    flag_str = "⚠ FLAGGED FOR REVIEW" if eci_result["flagged"] else "✓ RELIABLE"
    fig.suptitle(
        f"Clinical XAI Report | {Path(result['image_path']).name} | {flag_str}",
        fontsize=11, fontweight="bold",
        color="#B71C1C" if eci_result["flagged"] else "#1B5E20"
    )

    out_path = out_path or str(FIGURES_DIR / f"clinical_report_{Path(result['image_path']).stem}.png")
    fig.savefig(out_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"Clinical report saved: {out_path}")


def plot_eci_radar(eci_results: list):
    """
    Radar/spider chart comparing per-method ECI contributions across predictions.
    """
    methods = ["gradcam", "ig", "shap", "lime"]
    labels  = ["Grad-CAM", "IG", "SHAP", "LIME"]
    N       = len(methods)
    angles  = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]

    fig, ax = plt.subplots(1, 1, figsize=(5, 5), dpi=DPI,
                           subplot_kw=dict(polar=True))

    avg_lo = [np.mean([r["lung_overlaps"].get(m, 0) for r in eci_results]) for m in methods]
    avg_cp = [np.mean([r["corner_penalties"].get(m, 0) for r in eci_results]) for m in methods]

    avg_lo += avg_lo[:1]
    avg_cp += avg_cp[:1]

    ax.plot(angles, avg_lo, "o-", color="#1565C0", lw=2, label="Lung Overlap (↑ good)")
    ax.fill(angles, avg_lo, alpha=0.15, color="#1565C0")
    ax.plot(angles, avg_cp, "s--", color="#C62828", lw=2, label="Corner Penalty (↓ good)")
    ax.fill(angles, avg_cp, alpha=0.10, color="#C62828")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylim(0, 1)
    ax.set_title("ECI v2 Radar — Per-Method Analysis\nLung Overlap vs Corner Penalty",
                 fontsize=10, fontweight="bold", pad=15)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=9)
    ax.grid(True, alpha=0.3)

    out = FIGURES_DIR / "fig9_eci_radar.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {out}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        result = infer_single(sys.argv[1])
        save_clinical_report(result)
        print(f"Prediction: {result['prediction']} ({result['probability']:.3f})")
        print(f"ECI score : {result['eci_result']['eci_score']:.3f}")
        print(f"Flag      : {result['eci_result']['flag_reason']}")
    else:
        print("Usage: python -m evaluation.visualizer <path_to_xray.jpg>")
