"""
model.py — EfficientNet-B4 model definition with custom classifier head.
Supports phase-wise unfreezing for 2-phase training strategy.
"""
import torch
import torch.nn as nn
from efficientnet_pytorch import EfficientNet
from src.config import DEVICE, DROPOUT, NUM_CLASSES


def build_model(freeze_backbone: bool = True) -> nn.Module:
    """
    Build EfficientNet-B4 with custom binary classification head.

    Architecture:
        EfficientNet-B4 backbone (pretrained ImageNet)
            └── Adaptive AvgPool (auto)
            └── Dropout(0.4)
            └── Linear(1792 → 1)   [sigmoid in inference]

    Args:
        freeze_backbone: if True, freeze all backbone weights (phase 1 training)

    Returns:
        model on DEVICE
    """
    model = EfficientNet.from_pretrained("efficientnet-b4")

    if freeze_backbone:
        for param in model.parameters():
            param.requires_grad = False

    # Replace final classifier
    in_features = model._fc.in_features   # 1792 for B4
    model._fc = nn.Sequential(
        nn.Dropout(p=DROPOUT),
        nn.Linear(in_features, 1)
    )

    # Always keep head trainable
    for param in model._fc.parameters():
        param.requires_grad = True

    model = model.to(DEVICE)
    total  = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[model] EfficientNet-B4 | Total: {total/1e6:.1f}M | "
          f"Trainable: {trainable/1e6:.2f}M")
    return model


def unfreeze_top_blocks(model: nn.Module, n_blocks: int = 5) -> None:
    """
    Unfreeze the last n convolutional blocks for phase 2 fine-tuning.
    Also unfreezes the final batch norm layer (_bn1).

    EfficientNet-B4 has 32 blocks total.
    Unfreezing last 5 gives a good performance/compute tradeoff on M2.

    Args:
        model   : EfficientNet model
        n_blocks: number of blocks to unfreeze from the end
    """
    blocks = list(model._blocks)
    for block in blocks[-n_blocks:]:
        for param in block.parameters():
            param.requires_grad = True

    # Unfreeze final batch norm
    for param in model._bn1.parameters():
        param.requires_grad = True

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[model] Unfroze last {n_blocks} blocks | "
          f"Trainable now: {trainable/1e6:.2f}M")


def load_checkpoint(checkpoint_path: str,
                    freeze_backbone: bool = False) -> nn.Module:
    """
    Load a saved model from checkpoint.

    Args:
        checkpoint_path: path to .pt file
        freeze_backbone: whether to freeze backbone after loading

    Returns:
        loaded model in eval mode on DEVICE
    """
    model = build_model(freeze_backbone=freeze_backbone)
    state = torch.load(checkpoint_path, map_location=DEVICE)
    model.load_state_dict(state)
    model.eval()
    print(f"[model] Loaded checkpoint: {checkpoint_path}")
    return model


def get_target_layer(model: nn.Module):
    """
    Return the target convolutional layer for Grad-CAM.
    Uses the projection conv of the last MBConv block in EfficientNet-B4.
    This layer has the best spatial resolution / semantic content balance.
    """
    return model._blocks[-1]._project_conv
