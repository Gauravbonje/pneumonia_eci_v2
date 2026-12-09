"""
regularized_loss.py — Differentiable attention-gated loss for shortcut mitigation.
Enforces that model focus stays inside the pulmonary parenchyma and penalizes
radiopaque corner tags via smooth spatial-softmax temperature regularization.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Tuple, Optional


class AttentionGatedShortcutLoss(nn.Module):
    """
    Continuous, differentiable spatial-attention regularization loss.
    
    L_total = L_BCE(y, y_hat) + lambda_corner * L_corner + lambda_lung * L_out_of_lung
    
    Where:
        A_spatial = spatial_softmax(mean_c(F_c,x,y) / tau)
        L_corner = sum(A_spatial * M_corner)
        L_out_of_lung = sum(A_spatial * (1 - M_lung))
    """

    def __init__(
        self,
        lambda_corner: float = 0.50,
        lambda_lung: float = 0.25,
        temperature: float = 1.0,
        smoothing: float = 0.10,
    ):
        super().__init__()
        self.lambda_corner = lambda_corner
        self.lambda_lung   = lambda_lung
        self.temperature   = temperature
        self.smoothing     = smoothing

    def compute_spatial_attention(self, feature_maps: torch.Tensor) -> torch.Tensor:
        """
        Computes normalized spatial attention map across feature channels.
        Args:
            feature_maps: Tensor of shape (B, C, H, W)
        Returns:
            Tensor of shape (B, 1, H, W) where sum over (H, W) is 1.0 for each batch item.
        """
        # Channel-wise mean activation
        z = torch.mean(feature_maps, dim=1, keepdim=True)  # (B, 1, H, W)
        b, c, h, w = z.shape
        # Spatial softmax
        z_flat = z.view(b, -1) / self.temperature
        a_flat = F.softmax(z_flat, dim=-1)
        a_spatial = a_flat.view(b, 1, h, w)
        return a_spatial

    def forward(
        self,
        logits: torch.Tensor,
        targets: torch.Tensor,
        feature_maps: Optional[torch.Tensor] = None,
        corner_masks: Optional[torch.Tensor] = None,
        lung_masks: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, Dict[str, float]]:
        """
        Forward pass computing classification BCE and optional attention penalties.
        """
        # Label smoothing on BCE
        targets_smooth = targets.float() * (1.0 - self.smoothing) + 0.5 * self.smoothing
        bce_loss = F.binary_cross_entropy_with_logits(logits, targets_smooth)

        loss_dict = {"bce_loss": bce_loss.item()}

        if feature_maps is None or (corner_masks is None and lung_masks is None):
            return bce_loss, loss_dict

        b, c, h, w = feature_maps.shape
        a_spatial = self.compute_spatial_attention(feature_maps)  # (B, 1, H, W)

        total_loss = bce_loss

        # 1. Corner Penalty
        if corner_masks is not None and self.lambda_corner > 0:
            if corner_masks.dim() == 3:
                corner_masks = corner_masks.unsqueeze(1)
            corner_down = F.interpolate(corner_masks.float(), size=(h, w), mode="bilinear", align_corners=False)
            # Clip between 0 and 1
            corner_down = torch.clamp(corner_down, 0.0, 1.0)
            corner_penalty = torch.mean(torch.sum(a_spatial * corner_down, dim=[1, 2, 3]))
            total_loss = total_loss + self.lambda_corner * corner_penalty
            loss_dict["corner_loss"] = corner_penalty.item()
            loss_dict["weighted_corner_loss"] = (self.lambda_corner * corner_penalty).item()

        # 2. Out-of-Lung Penalty
        if lung_masks is not None and self.lambda_lung > 0:
            if lung_masks.dim() == 3:
                lung_masks = lung_masks.unsqueeze(1)
            lung_down = F.interpolate(lung_masks.float(), size=(h, w), mode="bilinear", align_corners=False)
            lung_down = torch.clamp(lung_down, 0.0, 1.0)
            out_of_lung_mask = 1.0 - lung_down
            lung_penalty = torch.mean(torch.sum(a_spatial * out_of_lung_mask, dim=[1, 2, 3]))
            total_loss = total_loss + self.lambda_lung * lung_penalty
            loss_dict["out_of_lung_loss"] = lung_penalty.item()
            loss_dict["weighted_lung_loss"] = (self.lambda_lung * lung_penalty).item()

        loss_dict["total_loss"] = total_loss.item()
        return total_loss, loss_dict
