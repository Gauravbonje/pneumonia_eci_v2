"""
run_pipeline.py — Master CLI entrypoint for the complete ECI v2 pipeline.
Preserves all original CLI arguments, banners, reporting, and execution flows.
Updated to import from clean modular packages with backward-compatible fallbacks.

Stages:
  1. Preprocess  — CLAHE + lung masks (data_pipeline.preprocessing)
  2. Train       — EfficientNet-B4, 2-phase (training.trainer)
  3. Evaluate    — 4-method XAI + ECI v2 + all figures (evaluation.evaluator)
  4. Report      — metrics.json + publication figures

Usage:
  python run_pipeline.py                 # full pipeline
  python run_pipeline.py --skip-train    # eval only (model already trained)
  python run_pipeline.py --skip-preproc  # skip CLAHE step
  python run_pipeline.py --infer path/to/image.jpg  # single image inference
"""
import argparse
import sys
import time
from pathlib import Path

# Add project root to sys.path explicitly for safe modular imports
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def elapsed(start: float) -> str:
    s = int(time.time() - start)
    return f"{s // 60}m {s % 60}s"


def banner(msg: str):
    print("\n" + "=" * 60)
    print(f"  {msg}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="ECI v2 — Pneumonia XAI Framework"
    )
    parser.add_argument("--skip-preproc", action="store_true",
                        help="Skip CLAHE preprocessing (already done)")
    parser.add_argument("--skip-train",   action="store_true",
                        help="Skip training, load existing checkpoint")
    parser.add_argument("--eval-only",    action="store_true",
                        help="Only run evaluation (alias for --skip-preproc --skip-train)")
    parser.add_argument("--infer",        type=str, default=None,
                        help="Run single-image inference on given path")
    parser.add_argument("--checkpoint",   type=str, default=None,
                        help="Override checkpoint path")
    args = parser.parse_args()

    total_start = time.time()

    # ── Single image inference mode ───────────────────────────────────────────
    if args.infer:
        banner("Single Image Inference")
        try:
            from evaluation.visualizer import infer_single, save_clinical_report
        except ImportError:
            from src.visualize import infer_single, save_clinical_report

        result = infer_single(args.infer, checkpoint_path=args.checkpoint)
        save_clinical_report(result)
        print(f"\nPrediction : {result['prediction']}")
        print(f"Probability: {result['probability']:.4f}")
        print(f"ECI score  : {result['eci_result']['eci_score']:.4f}")
        print(f"Flag       : {result['eci_result']['flag_reason']}")
        return

    banner("ECI v2 — Full Pipeline Start")

    # ── Stage 1: Preprocessing ────────────────────────────────────────────────
    skip_preproc = args.skip_preproc or args.eval_only
    if not skip_preproc:
        banner("Stage 1/3: Preprocessing (CLAHE + Lung Masks)")
        t = time.time()

        clahe_dir = Path("data/clahe")
        if clahe_dir.exists() and any(clahe_dir.rglob("*.png")):
            n_existing = len(list(clahe_dir.rglob("*.png")))
            print(f"  Found {n_existing} preprocessed images. Using --skip_existing=True.")
            print("  Delete data/clahe/ to force reprocessing.")

        try:
            from data_pipeline.preprocessing import preprocess_dataset
        except ImportError:
            from src.preprocessing import preprocess_dataset

        preprocess_dataset(
            raw_dir="data/processed",
            out_dir="data/clahe",
            mask_dir="data/lung_masks",
            skip_existing=True
        )
        print(f"\n  Preprocessing done in {elapsed(t)}")
    else:
        print("\n[Stage 1] Preprocessing skipped.")
        clahe_dir = Path("data/clahe")
        if not clahe_dir.exists() or not any(clahe_dir.rglob("*.png")):
            print("ERROR: data/clahe/ is empty. Run without --skip-preproc first.")
            sys.exit(1)

    # ── Stage 2: Training ─────────────────────────────────────────────────────
    skip_train = args.skip_train or args.eval_only
    model = None

    if not skip_train:
        banner("Stage 2/3: Model Training (EfficientNet-B4, 2-phase)")
        t = time.time()
        try:
            from training.trainer import run_training
        except ImportError:
            from src.train import run_training

        model = run_training()
        print(f"\n  Training done in {elapsed(t)}")
    else:
        print("\n[Stage 2] Training skipped.")
        ckpt = args.checkpoint or "outputs/checkpoints/best_model.pt"
        if not Path(ckpt).exists():
            print(f"ERROR: No checkpoint found at {ckpt}.")
            print("Run without --skip-train first, or provide --checkpoint path.")
            sys.exit(1)

        try:
            from models.backbones import load_checkpoint
        except ImportError:
            from src.model import load_checkpoint

        model = load_checkpoint(ckpt)
        print(f"  Loaded checkpoint: {ckpt}")

    # ── Stage 3: Evaluation ───────────────────────────────────────────────────
    banner("Stage 3/3: Evaluation + XAI + ECI v2 + Figures")
    t = time.time()
    try:
        from evaluation.evaluator import run_evaluation
    except ImportError:
        from src.evaluate import run_evaluation

    metrics = run_evaluation(model)
    print(f"\n  Evaluation done in {elapsed(t)}")

    # ── Final summary ─────────────────────────────────────────────────────────
    banner("Pipeline Complete")
    print(f"  Total time     : {elapsed(total_start)}")
    print(f"  AUROC          : {metrics['classification'].get('auroc', 'N/A')}")
    print(f"  Recall         : {metrics['classification'].get('recall', 'N/A')}")
    print(f"  F1-Score       : {metrics['classification'].get('f1', 'N/A')}")
    if metrics.get("eci_v2", {}).get("mean") is not None:
        print(f"  ECI v2 mean    : {metrics['eci_v2']['mean']}")
        print(f"  Flagged rate   : {metrics['eci_v2']['flagged_rate']}")
    print(f"\n  Figures → outputs/figures/")
    print(f"  Report  → outputs/reports/metrics.json")
    print()
    print("  Key figures for paper:")
    print("    fig1_roc_curve.png          → AUROC with 95% CI")
    print("    fig2_eci_distribution.png   → ECI score histogram by class")
    print("    fig3_confidence_vs_eci.png  → Novel finding: conf ≠ reliability")
    print("    fig4_corner_bias.png        → Spurious correlation detection")
    print("    fig5_confusion_matrix.png   → Classification breakdown")
    print("    fig6_xai_panel.png          → 6-panel XAI comparison")
    print("    fig7_precision_recall.png   → PR curve")
    print("    fig8_training_history.png   → Training curves (phases 1+2)")


if __name__ == "__main__":
    main()
