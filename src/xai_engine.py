"""
xai_engine.py — 4-method XAI engine.
Grad-CAM | Integrated Gradients | SHAP (GradientShap) | LIME

All methods return (H, W) float32 numpy heatmaps (unnormalized, non-negative).
Caller is responsible for normalization (done in eci_v2.py).
"""
import torch
import numpy as np
import cv2
from torch import nn

from src.config import DEVICE, IMG_SIZE, IG_STEPS, SHAP_N_BG, LIME_N_SAMPLES, LIME_N_FEATURES
from src.preprocessing import get_val_transforms, denormalize


# ═════════════════════════════════════════════════════════════════════════════
# Grad-CAM
# ═════════════════════════════════════════════════════════════════════════════
class GradCAM:
    """
    Gradient-weighted Class Activation Mapping.
    Hooks into the target conv layer to capture activations and gradients.

    Usage:
        cam = GradCAM(model, target_layer)
        heatmap = cam.compute(img_tensor)  # (H, W) float32
    """

    def __init__(self, model: nn.Module, target_layer: nn.Module):
        self.model        = model
        self.activations  = None
        self.gradients    = None
        self._hooks       = []

        # Register forward hook (saves feature maps)
        self._hooks.append(
            target_layer.register_forward_hook(self._save_activation)
        )
        # Register backward hook (saves gradients)
        self._hooks.append(
            target_layer.register_full_backward_hook(self._save_gradient)
        )

    def _save_activation(self, module, input, output):
        self.activations = output.detach()

    def _save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()

    def compute(self, img_tensor: torch.Tensor) -> np.ndarray:
        """
        Args:
            img_tensor: (C, H, W) normalized tensor
        Returns:
            cam: (H, W) float32 heatmap (ReLU applied, upsampled to IMG_SIZE)
        """
        self.model.eval()
        inp = img_tensor.unsqueeze(0).to(DEVICE)
        inp.requires_grad_(True)

        output = self.model(inp)
        score  = torch.sigmoid(output).squeeze()

        self.model.zero_grad()
        score.backward()

        # Global average pool gradients over spatial dims → channel weights
        weights = self.gradients.mean(dim=[2, 3], keepdim=True)

        # Weighted combination of forward activations
        cam = (weights * self.activations).sum(dim=1).squeeze()
        cam = torch.clamp(cam, min=0).cpu().numpy()

        # Upsample to input image size
        cam = cv2.resize(cam, (IMG_SIZE, IMG_SIZE),
                         interpolation=cv2.INTER_LINEAR)
        return cam.astype(np.float32)

    def remove_hooks(self):
        for h in self._hooks:
            h.remove()


# ═════════════════════════════════════════════════════════════════════════════
# Integrated Gradients
# ═════════════════════════════════════════════════════════════════════════════
def compute_ig(model: nn.Module,
               img_tensor: torch.Tensor,
               n_steps: int = IG_STEPS) -> np.ndarray:
    """
    Integrated Gradients (Sundararajan et al., 2017).
    Axiomatically grounded: satisfies completeness and sensitivity.
    Baseline: black image (all zeros after normalization).

    Args:
        model     : trained model
        img_tensor: (C, H, W) normalized input tensor
        n_steps   : number of interpolation steps (50 is standard)

    Returns:
        heatmap: (H, W) float32 — absolute channel-mean attributions
    """
    model.eval()
    try:
        from captum.attr import IntegratedGradients
        ig      = IntegratedGradients(model)
        inp     = img_tensor.unsqueeze(0).to(DEVICE)
        baseline = torch.zeros_like(inp)

        attrs, _ = ig.attribute(
            inp,
            baselines=baseline,
            target=None,
            n_steps=n_steps,
            return_convergence_delta=True,
            internal_batch_size=4   # keeps M2 memory stable
        )
        hmap = attrs.squeeze().detach().cpu().numpy()  # (C, H, W)
        hmap = np.abs(hmap).mean(axis=0)               # (H, W)
        return hmap.astype(np.float32)

    except Exception as e:
        print(f"  [IG] Failed: {e} — returning zero heatmap")
        return np.zeros((IMG_SIZE, IMG_SIZE), dtype=np.float32)


# ═════════════════════════════════════════════════════════════════════════════
# SHAP (GradientShap via Captum)
# ═════════════════════════════════════════════════════════════════════════════
def compute_shap(model: nn.Module,
                 img_tensor: torch.Tensor,
                 n_bg: int = SHAP_N_BG) -> np.ndarray:
    """
    SHAP via GradientShap (Captum).
    Uses Gaussian noise baselines for stable attribution.

    GradientShap = expected IG over distribution of baselines,
    which reduces baseline sensitivity compared to single-baseline IG.

    Args:
        model     : trained model
        img_tensor: (C, H, W) normalized tensor
        n_bg      : number of noise baselines to average over

    Returns:
        heatmap: (H, W) float32
    """
    model.eval()
    try:
        from captum.attr import GradientShap
        gs  = GradientShap(model)
        inp = img_tensor.unsqueeze(0).to(DEVICE)

        # Gaussian noise baselines (standard for SHAP with images)
        baselines = torch.randn(n_bg, *img_tensor.shape).to(DEVICE) * 0.1

        attrs = gs.attribute(inp, baselines=baselines, target=None)
        hmap  = attrs.squeeze().detach().cpu().numpy()
        hmap  = np.abs(hmap).mean(axis=0)
        return hmap.astype(np.float32)

    except Exception as e:
        print(f"  [SHAP] Failed: {e} — returning zero heatmap")
        return np.zeros((IMG_SIZE, IMG_SIZE), dtype=np.float32)


# ═════════════════════════════════════════════════════════════════════════════
# LIME
# ═════════════════════════════════════════════════════════════════════════════
def compute_lime(model: nn.Module,
                 img_tensor: torch.Tensor,
                 n_samples: int = LIME_N_SAMPLES,
                 n_features: int = LIME_N_FEATURES) -> np.ndarray:
    """
    LIME (Local Interpretable Model-agnostic Explanations).
    Perturbs superpixel segments and fits a local linear model.

    Note: LIME is the slowest method (~5-10s per image).
    Uses SLIC superpixel segmentation for medically meaningful regions.

    Args:
        model     : trained model
        img_tensor: (C, H, W) normalized tensor
        n_samples : perturbation samples (80 is a speed/accuracy tradeoff)
        n_features: top features to highlight

    Returns:
        heatmap: (H, W) float32 binary mask of top features
    """
    model.eval()
    try:
        from lime import lime_image
        from skimage.segmentation import slic

        # Denormalize for LIME (needs uint8 RGB)
        img_uint8 = denormalize(img_tensor)

        def predict_fn(images: np.ndarray) -> np.ndarray:
            """
            Batch prediction function for LIME.
            Takes (N, H, W, 3) uint8 images, returns (N, 2) probability array.
            """
            transform = get_val_transforms()
            batch = []
            for img in images:
                t = transform(image=img)["image"].float()
                batch.append(t)
            batch_t = torch.stack(batch).to(DEVICE)
            with torch.no_grad():
                logits = model(batch_t)
                probs  = torch.sigmoid(logits).cpu().numpy()
            # LIME expects 2-column: [P(class0), P(class1)]
            return np.concatenate([1 - probs, probs], axis=1)

        def seg_fn(img):
            return slic(img, n_segments=80, compactness=30, sigma=1,
                        start_label=0)

        explainer   = lime_image.LimeImageExplainer()
        explanation = explainer.explain_instance(
            img_uint8,
            predict_fn,
            top_labels=1,
            num_samples=n_samples,
            segmentation_fn=seg_fn
        )
        top_label = list(explanation.top_labels)[0]
        _, mask = explanation.get_image_and_mask(
            top_label,
            positive_only=True,
            num_features=n_features,
            hide_rest=False
        )
        hmap = cv2.resize(
            mask.astype(np.float32),
            (IMG_SIZE, IMG_SIZE),
            interpolation=cv2.INTER_NEAREST
        )
        return hmap.astype(np.float32)

    except Exception as e:
        print(f"  [LIME] Failed: {e} — returning zero heatmap")
        return np.zeros((IMG_SIZE, IMG_SIZE), dtype=np.float32)


# ═════════════════════════════════════════════════════════════════════════════
# Unified XAI Runner
# ═════════════════════════════════════════════════════════════════════════════
def compute_all_xai(model: nn.Module,
                    img_tensor: torch.Tensor,
                    gradcam_engine: GradCAM) -> dict:
    """
    Run all 4 XAI methods on a single image.

    Args:
        model         : trained EfficientNet-B4
        img_tensor    : (C, H, W) normalized tensor (single image, no batch dim)
        gradcam_engine: pre-initialized GradCAM instance

    Returns:
        dict: {"gradcam": hmap, "ig": hmap, "shap": hmap, "lime": hmap}
              all values are (H, W) float32 numpy arrays
    """
    return {
        "gradcam": gradcam_engine.compute(img_tensor),
        "ig":      compute_ig(model, img_tensor),
        "shap":    compute_shap(model, img_tensor),
        "lime":    compute_lime(model, img_tensor),
    }
