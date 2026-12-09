"""
evaluation package initialization.
Exports evaluation runner, metrics persistence, and visualization report generators.
"""
from evaluation.evaluator import (
    apply_colormap, bootstrap_auroc_ci, plot_roc_curve,
    plot_eci_distribution, plot_confidence_vs_eci, plot_corner_bias,
    plot_confusion_matrix, plot_xai_panel, plot_precision_recall,
    plot_training_history, save_metrics_json, run_evaluation
)
from evaluation.visualizer import infer_single, save_clinical_report, plot_eci_radar
