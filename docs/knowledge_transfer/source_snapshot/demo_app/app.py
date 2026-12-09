"""
app.py — Interactive Research & Clinical Verification Dashboard for ECI v2.
Built with Streamlit. Allows clinicians and researchers to inspect chest radiographs,
run inference with Baseline vs. Mitigated models, visualize 4-way multi-method XAI,
and examine Explanation Consensus Index (ECI v2) scores and triage status.
"""

import streamlit as st
import torch
import numpy as np
import cv2
from PIL import Image
from pathlib import Path
import os
import json
import matplotlib.pyplot as plt

# Page configuration
st.set_page_config(
    page_title="ECI v2 — Clinical Explainability Dashboard",
    page_icon="🫁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1E3A8A; margin-bottom: 0.2rem; }
    .sub-header { font-size: 1.1rem; color: #4B5563; margin-bottom: 1.5rem; }
    .status-verified { background-color: #D1FAE5; color: #065F46; padding: 0.6rem 1rem; border-radius: 8px; font-weight: 700; border: 1px solid #34D399; }
    .status-flagged { background-color: #FEE2E2; color: #991B1B; padding: 0.6rem 1rem; border-radius: 8px; font-weight: 700; border: 1px solid #F87171; }
    .metric-card { background-color: #F9FAFB; padding: 1rem; border-radius: 8px; border: 1px solid #E5E7EB; text-align: center; }
    .metric-val { font-size: 1.8rem; font-weight: bold; color: #1F2937; }
    .metric-lbl { font-size: 0.85rem; color: #6B7280; text-transform: uppercase; letter-spacing: 0.05em; }
    .disclaimer-box { background-color: #FFFBEB; border-left: 4px solid #F59E0B; padding: 0.8rem; border-radius: 4px; font-size: 0.85rem; color: #92400E; margin-top: 1rem; }
</style>
""", unsafe_allow_html=True)

# Imports from modular packages
from configs.base_config import DEVICE, IMG_SIZE
from data_pipeline.preprocessing import apply_clahe, get_lung_mask, get_val_transforms, denormalize
from models.backbones import build_model, get_target_layer, load_checkpoint
from xai_engine.explainer import GradCAM, compute_ig, compute_shap, compute_lime
from eci_metrics.calculator import compute_eci_v2, normalize_heatmap


@st.cache_resource
def load_research_model(checkpoint_path: str):
    """Caches model loading to ensure rapid inference."""
    if not os.path.exists(checkpoint_path):
        return None
    model = load_checkpoint(checkpoint_path)
    model.eval()
    return model


def apply_overlay(img_rgb: np.ndarray, hmap: np.ndarray, alpha: float = 0.45) -> np.ndarray:
    norm = (normalize_heatmap(hmap) * 255).astype(np.uint8)
    colored = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
    colored = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
    return (alpha * colored + (1.0 - alpha) * img_rgb).astype(np.uint8)


def main():
    st.markdown('<div class="main-header">🫁 ECI v2: Explainability Consensus Framework</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Trustworthy Pediatric Pneumonia Detection with Multi-Method XAI Consensus & Shortcut Mitigation</div>', unsafe_allow_html=True)

    # Sidebar: Controls & Model Selection
    st.sidebar.header("System Controls")
    
    ckpt_dir = Path("outputs/checkpoints")
    available_ckpts = list(ckpt_dir.glob("*.pt")) if ckpt_dir.exists() else []
    ckpt_names = [p.name for p in available_ckpts]
    
    default_idx = 0
    if "mitigated_efficientnet_b4.pt" in ckpt_names:
        default_idx = ckpt_names.index("mitigated_efficientnet_b4.pt")
    elif "baseline_efficientnet_b4.pt" in ckpt_names:
        default_idx = ckpt_names.index("baseline_efficientnet_b4.pt")

    if ckpt_names:
        selected_ckpt_name = st.sidebar.selectbox("Select Model Checkpoint", ckpt_names, index=default_idx)
        selected_ckpt_path = str(ckpt_dir / selected_ckpt_name)
    else:
        st.sidebar.warning("No .pt checkpoints found in outputs/checkpoints/. Using uninitialized baseline architecture.")
        selected_ckpt_path = None

    input_mode = st.sidebar.radio("Input Source", ["Upload Chest Radiograph", "Curated Test Cohort Samples"])
    
    fast_mode = st.sidebar.checkbox("Fast XAI Mode (Optimized LIME & IG)", value=True,
                                   help="Reduces attribution sample counts to deliver < 2.5s responses on Apple Silicon M2.")

    # Image Acquisition
    img_pil = None
    sample_name = "User Upload"
    
    if input_mode == "Upload Chest Radiograph":
        uploaded_file = st.sidebar.file_uploader("Upload X-Ray (JPEG/PNG)", type=["jpeg", "jpg", "png"])
        if uploaded_file is not None:
            img_pil = Image.open(uploaded_file).convert("RGB")
            sample_name = uploaded_file.name
    else:
        test_dir = Path("data/raw/chest_xray/test")
        sample_files = []
        if test_dir.exists():
            for c in ["PNEUMONIA", "NORMAL"]:
                sample_files.extend(list((test_dir / c).glob("*.jpeg"))[:5])
        if sample_files:
            file_map = {f"{f.parent.name}/{f.name}": f for f in sample_files}
            chosen = st.sidebar.selectbox("Select Sample Image", list(file_map.keys()))
            img_pil = Image.open(file_map[chosen]).convert("RGB")
            sample_name = chosen
        else:
            st.sidebar.info("Test folder not found yet. Please upload an image.")

    if img_pil is None:
        st.info("👈 Please upload a radiograph or select an example image from the sidebar to begin analysis.")
        st.markdown("""
        ### About ECI v2
        **Explanation Consensus Index (ECI v2)** addresses the acute clinical crisis of shortcut learning and conflicting AI explanations in medical imaging.
        
        Traditional diagnostic deep learning models achieve high AUROC by exploiting out-of-distribution shortcuts (e.g. hospital calibration tags, radiopaque 'L'/'R' markers, scanner borders).
        Furthermore, individual saliency methods often contradict one another, eroding clinical trust.
        
        **Our 3-Pillar Solution:**
        1. **Multi-Method Consensus:** Computes spatial Jaccard agreement across 4 mathematically distinct attribution paradigms (Grad-CAM, Integrated Gradients, GradientSHAP, and LIME).
        2. **Anatomical Grounding:** Verifies explanation concentration inside the pulmonary field using U-Net lung masks (Lung Overlap $\\text{LO}$).
        3. **Shortcut Mitigation:** Continuous attention-gated loss actively penalizes peripheral shortcut activations during training.
        """)
        return

    # Image Processing
    img_np = np.array(img_pil)
    img_clahe = apply_clahe(img_np)
    
    transform = get_val_transforms()
    img_tensor = transform(image=img_clahe)["image"]

    # Load model
    if selected_ckpt_path and os.path.exists(selected_ckpt_path):
        model = load_research_model(selected_ckpt_path)
    else:
        model = build_model(freeze_backbone=False).to(DEVICE)
        model.eval()

    # Inference Pass
    with st.spinner("Analyzing radiograph with EfficientNet-B4..."):
        with torch.no_grad():
            logit = model(img_tensor.unsqueeze(0).to(DEVICE))
            prob = float(torch.sigmoid(logit).item())
        
        pred_label = "PNEUMONIA" if prob >= 0.5 else "NORMAL"
        confidence = prob if prob >= 0.5 else (1.0 - prob)

    # Diagnostic Header Display
    col_pred, col_eci, col_triage = st.columns([1.2, 1.2, 1.6])
    
    with col_pred:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-lbl">Diagnostic Prediction</div>', unsafe_allow_html=True)
        color = "#DC2626" if pred_label == "PNEUMONIA" else "#059669"
        st.markdown(f'<div class="metric-val" style="color: {color};">{pred_label}</div>', unsafe_allow_html=True)
        st.caption(f"Posterior Probability: **{prob * 100:.1f}%** | Confidence: **{confidence * 100:.1f}%**")
        st.markdown('</div>', unsafe_allow_html=True)

    # Run Multi-Method XAI & ECI v2
    with st.spinner("Computing 4-method explainability consensus (Grad-CAM, IG, SHAP, LIME)..."):
        # Lung Mask
        lung_mask = get_lung_mask(img_clahe, output_size=(IMG_SIZE, IMG_SIZE))
        
        # 1. Grad-CAM
        target_layer = get_target_layer(model)
        gcam_engine = GradCAM(model, target_layer)
        hmap_gcam = gcam_engine.compute(img_tensor)
        gcam_engine.remove_hooks()

        # 2. Fast-IG
        ig_steps = 15 if fast_mode else 30
        hmap_ig = compute_ig(model, img_tensor, n_steps=ig_steps)

        # 3. GradientSHAP
        shap_bg = 4 if fast_mode else 8
        hmap_shap = compute_shap(model, img_tensor, n_bg=shap_bg)

        # 4. LIME
        lime_samples = 50 if fast_mode else 80
        hmap_lime = compute_lime(model, img_tensor, n_samples=lime_samples)

        heatmaps = {
            "gradcam": hmap_gcam,
            "ig": hmap_ig,
            "shap": hmap_shap,
            "lime": hmap_lime,
        }

        # Calculate ECI v2
        eci_res = compute_eci_v2(heatmaps, lung_mask)

    with col_eci:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="metric-lbl">ECI v2 Consensus Score</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-val">{eci_res["eci_score"]:.3f}</div>', unsafe_allow_html=True)
        st.caption(f"Consensus: {eci_res['mean_iou']:.3f} | Overlap: {eci_res['lung_overlap']:.3f}")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_triage:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<div class="metric-lbl">Clinical Governance Triage</div>', unsafe_allow_html=True)
        if eci_res["flagged"]:
            st.markdown('<div class="status-flagged">⚠️ FLAGGED FOR CLINICAL REVIEW</div>', unsafe_allow_html=True)
            st.caption(f"Reason: Low consensus or peripheral shortcut activation ({eci_res['flag_reason']})")
        else:
            st.markdown('<div class="status-verified">✅ AUTONOMOUS VERIFIED</div>', unsafe_allow_html=True)
            st.caption("High consensus across all attribution paradigms; focal lung alignment verified.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Visualizer Layout: Radiograph & Attributions
    st.subheader("Multi-Method Explainability Matrix")
    
    tab_overview, tab_overlays, tab_metrics = st.tabs(["Visual Explanations", "Attribution Breakdown", "Consensus Metrics & Audit"])

    img_display = denormalize(img_tensor)

    with tab_overview:
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.image(img_display, caption=f"Original Radiograph\n({sample_name})", use_container_width=True)
        with c2:
            st.image(apply_overlay(img_display, hmap_gcam), caption="Grad-CAM Overlay", use_container_width=True)
        with c3:
            st.image(apply_overlay(img_display, hmap_ig), caption="Integrated Gradients", use_container_width=True)
        with c4:
            st.image(apply_overlay(img_display, hmap_shap), caption="GradientSHAP Overlay", use_container_width=True)
        with c5:
            st.image(apply_overlay(img_display, hmap_lime), caption="LIME Perturbation", use_container_width=True)

    with tab_overlays:
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("#### Anatomical Grounding")
            st.image(lung_mask, caption="Segmented Pulmonary Mask (U-Net R231)", use_container_width=True)
        with col_m2:
            st.markdown("#### Pairwise Consensus Breakdown")
            pw = eci_res.get("pairwise_ious", {})
            st.table({
                "Method Pair": [k.replace("_", " vs. ").upper() for k in pw.keys()],
                "Spatial IoU": [f"{v:.4f}" for v in pw.values()]
            })

    with tab_metrics:
        st.markdown("#### Quantitative Metric Breakdown")
        mcol1, mcol2, mcol3, mcol4 = st.columns(4)
        mcol1.metric("Mean Pairwise IoU", f"{eci_res['mean_iou']:.4f}")
        mcol2.metric("Pulmonary Lung Overlap (LO)", f"{eci_res['lung_overlap']:.4f}")
        mcol3.metric("Corner Shortcut Penalty (CP)", f"{eci_res['corner_penalty']:.4f}")
        mcol4.metric("Attribution Status", eci_res.get("status", "VALID"))

        st.json(eci_res)

    # Mandatory Clinical Disclaimer
    st.markdown("""
    <div class="disclaimer-box">
        <b>CLINICAL RESEARCH DISCLAIMER:</b> This dashboard and the underlying ECI v2 framework are designed strictly for 
        academic research, verification, and methodology evaluation under Capstone Project CSET400C. This software has not been 
        cleared or approved as a medical device by the CDSCO, FDA, or CE-MDR. All diagnostic interpretations, predictions, and 
        saliency overlays must be independently assessed by a certified medical professional.
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
