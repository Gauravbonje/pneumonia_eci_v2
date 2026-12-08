"""
mitigated_trainer.py — Regularized training pipeline with AttentionGatedShortcutLoss.
Incorporates continuous spatial-softmax attention regularization to penalize
peripheral corner tags and out-of-lung attributions during fine-tuning.
"""

import torch
import torch.nn as nn
import numpy as np
import json
import shutil
from pathlib import Path
from torch.utils.data import DataLoader
from tqdm import tqdm
from sklearn.metrics import f1_score, roc_auc_score

from configs.base_config import (
    DEVICE, BATCH_SIZE, EPOCHS_HEAD, EPOCHS_FINETUNE,
    LR_HEAD, LR_FINETUNE, WEIGHT_DECAY, LABEL_SMOOTH,
    NUM_WORKERS, CHECKPOINT_DIR, REPORTS_DIR, FIGURES_DIR, IMG_SIZE
)
from models.backbones import build_model, unfreeze_top_blocks, get_target_layer
from models.regularized_loss import AttentionGatedShortcutLoss
from data_pipeline.dataset import ChestXrayDataset
from data_pipeline.preprocessing import get_train_transforms, get_val_transforms
from training.trainer import make_weighted_sampler, validate


def make_corner_mask(h: int, w: int, corner_ratio: float = 0.10) -> torch.Tensor:
    """Creates a peripheral corner mask covering the outer corner_ratio of image edges."""
    mask = torch.zeros(h, w, dtype=torch.float32)
    ch = int(round(h * corner_ratio))
    cw = int(round(w * corner_ratio))
    # 4 corners
    mask[:ch, :cw] = 1.0
    mask[:ch, -cw:] = 1.0
    mask[-ch:, :cw] = 1.0
    mask[-ch:, -cw:] = 1.0
    return mask


def train_one_epoch_mitigated(
    model: nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: AttentionGatedShortcutLoss,
    target_layer: nn.Module,
    epoch: int,
) -> dict:
    model.train()
    total_loss = 0.0
    total_corner_loss = 0.0
    total_lung_loss = 0.0
    all_probs, all_labels = [], []

    # Activation hook to capture feature maps
    feature_maps_holder = []

    def hook_fn(module, inp, out):
        feature_maps_holder.clear()
        feature_maps_holder.append(out)

    hook_handle = target_layer.register_forward_hook(hook_fn)

    corner_template = make_corner_mask(IMG_SIZE, IMG_SIZE).to(DEVICE)

    bar = tqdm(loader, desc=f"  Mitigated ep{epoch}", leave=False, ncols=90)
    for batch in bar:
        if len(batch) == 4:
            imgs, labels, masks, _ = batch
            lung_masks = masks.to(DEVICE).float() / 255.0
        else:
            imgs, labels = batch
            lung_masks = torch.ones(imgs.shape[0], IMG_SIZE, IMG_SIZE, device=DEVICE)

        imgs = imgs.to(DEVICE)
        labels = labels.to(DEVICE).float().unsqueeze(1)
        b_size = imgs.size(0)
        corner_masks = corner_template.unsqueeze(0).repeat(b_size, 1, 1)

        optimizer.zero_grad()
        logits = model(imgs)

        features = feature_maps_holder[0] if feature_maps_holder else None
        loss, details = criterion(logits, labels, features, corner_masks, lung_masks)
        loss.backward()

        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        probs = torch.sigmoid(logits).detach().cpu().numpy()
        all_probs.extend(probs.flatten().tolist())
        all_labels.extend(labels.detach().cpu().numpy().flatten().tolist())

        total_loss += loss.item() * b_size
        total_corner_loss += details.get("corner_loss", 0.0) * b_size
        total_lung_loss += details.get("out_of_lung_loss", 0.0) * b_size
        bar.set_postfix(loss=f"{loss.item():.4f}")

    hook_handle.remove()

    n = len(loader.dataset)
    avg_loss = total_loss / n
    avg_corner = total_corner_loss / n
    avg_lung = total_lung_loss / n
    preds = [1 if p >= 0.5 else 0 for p in all_probs]
    acc = sum(p == l for p, l in zip(preds, all_labels)) / n
    f1 = f1_score(all_labels, preds, zero_division=0)

    return {
        "loss": avg_loss,
        "corner_loss": avg_corner,
        "out_of_lung_loss": avg_lung,
        "acc": acc,
        "f1": f1
    }


def run_mitigated_training(
    baseline_head_ckpt: Path = CHECKPOINT_DIR / "best_head.pt",
    output_ckpt: Path = CHECKPOINT_DIR / "mitigated_efficientnet_b4.pt",
    epochs: int = 3
) -> nn.Module:
    """
    Executes regularized training starting from the trained classifier head.
    """
    print("\n" + "=" * 60)
    print("ECI v2 — Mitigated Model Training (Shortcut Suppression)")
    print("=" * 60)

    train_ds = ChestXrayDataset("train", transform=get_train_transforms(), return_mask=True)
    val_ds = ChestXrayDataset("val", transform=get_val_transforms(), return_mask=False)

    sampler = make_weighted_sampler(train_ds)
    train_loader = DataLoader(
        train_ds, batch_size=BATCH_SIZE, sampler=sampler,
        num_workers=NUM_WORKERS, pin_memory=False, drop_last=True
    )
    val_loader = DataLoader(
        val_ds, batch_size=BATCH_SIZE, shuffle=False,
        num_workers=NUM_WORKERS, pin_memory=False
    )

    criterion = AttentionGatedShortcutLoss(
        lambda_corner=0.50,
        lambda_lung=0.25,
        temperature=1.0,
        smoothing=LABEL_SMOOTH
    )

    model = build_model(freeze_backbone=True)
    if baseline_head_ckpt.exists():
        print(f"Initializing from trained head: {baseline_head_ckpt}")
        model.load_state_dict(torch.load(baseline_head_ckpt, map_location=DEVICE))

    # Phase 2: Unfreeze top blocks with regularized loss
    print(f"\n[Phase 2] Regularized Fine-tuning ({epochs} epochs)")
    print(f"          Unfreezing last 5 blocks | LR={LR_FINETUNE} | Lambda Corner=0.5 | Lambda Lung=0.25")

    unfreeze_top_blocks(model, n_blocks=5)
    target_layer = get_target_layer(model)

    optimizer = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=LR_FINETUNE, weight_decay=WEIGHT_DECAY
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=epochs, eta_min=LR_FINETUNE * 0.1
    )

    best_auroc = 0.0
    history = {"train": [], "val": []}
    patience = 4
    no_improve = 0

    for epoch in range(1, epochs + 1):
        tr = train_one_epoch_mitigated(model, train_loader, optimizer, criterion, target_layer, epoch)
        vl = validate(model, val_loader)
        scheduler.step()

        history["train"].append(tr)
        history["val"].append(vl)

        print(f"  Ep {epoch:2d}/{epochs} | "
              f"loss={tr['loss']:.4f} corner_l={tr['corner_loss']:.4f} | "
              f"val_auroc={vl['auroc']:.3f} val_f1={vl['f1']:.3f}")

        if vl["auroc"] > best_auroc:
            best_auroc = vl["auroc"]
            no_improve = 0
            torch.save(model.state_dict(), output_ckpt)
            print(f"           ✓ New best AUROC: {best_auroc:.4f} — saved {output_ckpt.name}")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"  Early stopping at epoch {epoch} (no improvement for {patience} epochs)")
                break

    # Save history
    hist_path = REPORTS_DIR / "mitigated_training_history.json"
    with open(hist_path, "w") as f:
        json.dump(history, f, indent=2)
    print(f"\nMitigated training history saved: {hist_path}")

    model.load_state_dict(torch.load(output_ckpt, map_location=DEVICE))
    model.eval()
    print(f"\nMitigated training complete. Best Val AUROC: {best_auroc:.4f}")
    return model


if __name__ == "__main__":
    run_mitigated_training()
