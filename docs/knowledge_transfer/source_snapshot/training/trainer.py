"""
trainer.py — 2-phase training pipeline.
Phase 1: Train classifier head only (backbone frozen).
Phase 2: Fine-tune top convolutional blocks with lower LR.
Includes: WeightedRandomSampler, label smoothing, cosine LR schedule,
          early stopping, best-model checkpointing.
Preserves all original signatures and training logic.
"""
import torch
import torch.nn as nn
import numpy as np
import json
from pathlib import Path
from torch.utils.data import DataLoader, WeightedRandomSampler
from tqdm import tqdm
from sklearn.metrics import f1_score, roc_auc_score

from configs.base_config import (
    DEVICE, BATCH_SIZE, EPOCHS_HEAD, EPOCHS_FINETUNE,
    LR_HEAD, LR_FINETUNE, WEIGHT_DECAY, LABEL_SMOOTH,
    NUM_WORKERS, CHECKPOINT_DIR, REPORTS_DIR
)
from models.backbones import build_model, unfreeze_top_blocks
from data_pipeline.dataset import ChestXrayDataset
from data_pipeline.preprocessing import get_train_transforms, get_val_transforms


# ─────────────────────────────────────────────────────────────────────────────
# Label-Smoothed Binary Cross-Entropy
# ─────────────────────────────────────────────────────────────────────────────
class SmoothBCELoss(nn.Module):
    """
    BCEWithLogitsLoss with label smoothing.
    Smoothing = 0.1 → positive labels become 0.9, negatives become 0.1.
    Critical for noisy radiology annotations.
    """
    def __init__(self, smoothing: float = LABEL_SMOOTH):
        super().__init__()
        self.smoothing = smoothing

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        targets_smooth = targets.float() * (1 - self.smoothing) + 0.5 * self.smoothing
        return nn.functional.binary_cross_entropy_with_logits(logits, targets_smooth)


# ─────────────────────────────────────────────────────────────────────────────
# Weighted Sampler (handles class imbalance)
# ─────────────────────────────────────────────────────────────────────────────
def make_weighted_sampler(dataset: ChestXrayDataset) -> WeightedRandomSampler:
    """
    Create a WeightedRandomSampler so each batch has balanced class distribution.
    More effective than class weights for severe imbalance (pneumonia ~3x normal).
    """
    labels        = dataset.labels
    class_counts  = np.bincount(labels)
    class_weights = 1.0 / class_counts.astype(np.float32)
    sample_weights = [class_weights[l] for l in labels]
    return WeightedRandomSampler(
        weights=torch.FloatTensor(sample_weights),
        num_samples=len(sample_weights),
        replacement=True
    )


# ─────────────────────────────────────────────────────────────────────────────
# Training / Validation Loops
# ─────────────────────────────────────────────────────────────────────────────
def train_one_epoch(model, loader, optimizer, criterion, epoch: int) -> dict:
    model.train()
    total_loss = 0.0
    all_probs, all_labels = [], []

    bar = tqdm(loader, desc=f"  Train ep{epoch}", leave=False, ncols=90)
    for imgs, labels in bar:
        imgs   = imgs.to(DEVICE)
        labels = labels.to(DEVICE).float().unsqueeze(1)

        optimizer.zero_grad()
        logits = model(imgs)
        loss   = criterion(logits, labels)
        loss.backward()

        # Gradient clipping — prevents exploding gradients on M2
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        probs = torch.sigmoid(logits).detach().cpu().numpy()
        all_probs.extend(probs.flatten().tolist())
        all_labels.extend(labels.detach().cpu().numpy().flatten().tolist())
        total_loss += loss.item() * imgs.size(0)
        bar.set_postfix(loss=f"{loss.item():.4f}")

    n        = len(loader.dataset)
    avg_loss = total_loss / n
    preds    = [1 if p >= 0.5 else 0 for p in all_probs]
    acc      = sum(p == l for p, l in zip(preds, all_labels)) / n
    f1       = f1_score(all_labels, preds, zero_division=0)

    return {"loss": avg_loss, "acc": acc, "f1": f1}


@torch.no_grad()
def validate(model, loader) -> dict:
    model.eval()
    total_loss = 0.0
    all_probs, all_labels = [], []
    criterion = nn.BCEWithLogitsLoss()

    for batch in tqdm(loader, desc="  Val  ", leave=False, ncols=90):
        if len(batch) >= 2:
            imgs, labels = batch[0], batch[1]
        else:
            imgs, labels = batch
        imgs   = imgs.to(DEVICE)
        labels = labels.to(DEVICE).float().unsqueeze(1)
        logits = model(imgs)
        loss   = criterion(logits, labels)
        total_loss += loss.item() * imgs.size(0)
        all_probs.extend(torch.sigmoid(logits).cpu().numpy().flatten().tolist())
        all_labels.extend(labels.cpu().numpy().flatten().tolist())

    n        = len(loader.dataset)
    avg_loss = total_loss / n
    preds    = [1 if p >= 0.5 else 0 for p in all_probs]
    acc      = sum(p == l for p, l in zip(preds, all_labels)) / n
    f1       = f1_score(all_labels, preds, zero_division=0)
    try:
        auroc = roc_auc_score(all_labels, all_probs)
    except Exception:
        auroc = 0.0

    return {"loss": avg_loss, "acc": acc, "f1": f1, "auroc": auroc}


# ─────────────────────────────────────────────────────────────────────────────
# Main Training Function
# ─────────────────────────────────────────────────────────────────────────────
def run_training() -> nn.Module:
    """
    Full 2-phase training pipeline.
    Returns the best model loaded from checkpoint.
    """
    print("\n" + "=" * 60)
    print("ECI v2 — Model Training (training.trainer)")
    print("=" * 60)

    train_ds = ChestXrayDataset("train", transform=get_train_transforms())
    val_ds   = ChestXrayDataset("val",   transform=get_val_transforms())

    sampler      = make_weighted_sampler(train_ds)
    train_loader = DataLoader(
        train_ds, batch_size=BATCH_SIZE, sampler=sampler,
        num_workers=NUM_WORKERS, pin_memory=False, drop_last=True
    )
    val_loader = DataLoader(
        val_ds, batch_size=BATCH_SIZE, shuffle=False,
        num_workers=NUM_WORKERS, pin_memory=False
    )

    criterion  = SmoothBCELoss(LABEL_SMOOTH)
    history    = {"train": [], "val": []}
    best_auroc = 0.0

    # Phase 1: Head Training
    print(f"\n[Phase 1] Training classifier head ({EPOCHS_HEAD} epochs)")
    print(f"          Backbone frozen | LR={LR_HEAD} | BS={BATCH_SIZE}")

    model     = build_model(freeze_backbone=True)
    optimizer = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=LR_HEAD, weight_decay=WEIGHT_DECAY
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=EPOCHS_HEAD, eta_min=LR_HEAD * 0.1
    )

    for epoch in range(1, EPOCHS_HEAD + 1):
        tr = train_one_epoch(model, train_loader, optimizer, criterion, epoch)
        vl = validate(model, val_loader)
        scheduler.step()

        history["train"].append(tr)
        history["val"].append(vl)

        print(f"  Ep {epoch:2d}/{EPOCHS_HEAD} | "
              f"tr_loss={tr['loss']:.4f} tr_acc={tr['acc']:.3f} | "
              f"val_auroc={vl['auroc']:.3f} val_f1={vl['f1']:.3f}")

        if vl["auroc"] > best_auroc:
            best_auroc = vl["auroc"]
            torch.save(model.state_dict(), CHECKPOINT_DIR / "best_head.pt")
            print(f"           ✓ New best AUROC: {best_auroc:.4f}")

    # Load best head checkpoint before fine-tuning
    model.load_state_dict(
        torch.load(CHECKPOINT_DIR / "best_head.pt", map_location=DEVICE)
    )

    # Phase 2: Fine-Tuning
    print(f"\n[Phase 2] Fine-tuning ({EPOCHS_FINETUNE} epochs)")
    print(f"          Unfreezing last 5 blocks | LR={LR_FINETUNE}")

    unfreeze_top_blocks(model, n_blocks=5)
    optimizer = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=LR_FINETUNE, weight_decay=WEIGHT_DECAY
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=EPOCHS_FINETUNE, eta_min=LR_FINETUNE * 0.1
    )

    patience   = 4
    no_improve = 0

    for epoch in range(1, EPOCHS_FINETUNE + 1):
        tr = train_one_epoch(model, train_loader, optimizer, criterion, epoch)
        vl = validate(model, val_loader)
        scheduler.step()

        history["train"].append(tr)
        history["val"].append(vl)

        print(f"  Ep {epoch:2d}/{EPOCHS_FINETUNE} | "
              f"tr_loss={tr['loss']:.4f} tr_acc={tr['acc']:.3f} | "
              f"val_auroc={vl['auroc']:.3f} val_f1={vl['f1']:.3f}")

        if vl["auroc"] > best_auroc:
            best_auroc = vl["auroc"]
            no_improve = 0
            torch.save(model.state_dict(), CHECKPOINT_DIR / "best_model.pt")
            print(f"           ✓ New best AUROC: {best_auroc:.4f} — checkpoint saved")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"  Early stopping at epoch {epoch} (no improvement for {patience} epochs)")
                break

    hist_path = REPORTS_DIR / "baseline_training_history.json"
    with open(hist_path, "w") as f:
        json.dump(history, f, indent=2)
    print(f"\nTraining history saved: {hist_path}")

    # Also save to baseline_efficientnet_b4.pt
    baseline_ckpt = CHECKPOINT_DIR / "baseline_efficientnet_b4.pt"
    import shutil
    shutil.copy(CHECKPOINT_DIR / "best_model.pt", baseline_ckpt)
    print(f"Baseline checkpoint saved: {baseline_ckpt}")

    # Plot and save learning curves
    try:
        import matplotlib.pyplot as plt
        epochs_arr = range(1, len(history["train"]) + 1)
        tr_losses = [x["loss"] for x in history["train"]]
        vl_losses = [x["loss"] for x in history["val"]]
        vl_aurocs = [x["auroc"] for x in history["val"]]
        vl_f1s = [x["f1"] for x in history["val"]]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), dpi=150)
        ax1.plot(epochs_arr, tr_losses, label="Train Loss", color="#1E3A8A", lw=2)
        ax1.plot(epochs_arr, vl_losses, label="Val Loss", color="#DC2626", lw=2, linestyle="--")
        ax1.set_xlabel("Epoch")
        ax1.set_ylabel("Loss")
        ax1.set_title("Training & Validation Loss")
        ax1.legend()
        ax1.grid(alpha=0.3)

        ax2.plot(epochs_arr, vl_aurocs, label="Val AUROC", color="#059669", lw=2)
        ax2.plot(epochs_arr, vl_f1s, label="Val F1", color="#D97706", lw=2, linestyle="--")
        ax2.set_xlabel("Epoch")
        ax2.set_ylabel("Metric Value")
        ax2.set_title("Validation AUROC & F1-Score")
        ax2.legend()
        ax2.grid(alpha=0.3)

        fig.tight_layout()
        fig_path = Path("outputs/figures/fig_baseline_training_curves.png")
        fig.savefig(fig_path)
        plt.close(fig)
        print(f"Training curves saved: {fig_path}")
    except Exception as e:
        print(f"Could not generate training curves plot: {e}")

    model.load_state_dict(
        torch.load(baseline_ckpt, map_location=DEVICE)
    )
    model.eval()
    print(f"\nTraining complete. Best Val AUROC: {best_auroc:.4f}")
    print(f"Checkpoint: {baseline_ckpt}")
    return model


if __name__ == "__main__":
    run_training()
