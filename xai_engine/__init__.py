"""
xai_engine package initialization.
Exports attribution explainers (GradCAM, IG, SHAP, LIME, and unified runner).
"""
from xai_engine.explainer import (
    GradCAM, compute_ig, compute_shap, compute_lime, compute_all_xai
)
