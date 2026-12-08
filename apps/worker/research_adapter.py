"""Adapter wrapping existing ECI v2 research engine modules without modifying research mathematics."""

from __future__ import annotations

import hashlib
import io
import threading
import time
import warnings
from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image

from configs.base_config import DEVICE, DEVICE_TYPE, IMG_SIZE
from data_pipeline.preprocessing import apply_clahe, denormalize, get_lung_mask, get_val_transforms
from eci_metrics.calculator import compute_eci_v2, normalize_heatmap
from models.backbones import build_model, get_target_layer
from platform_shared.config import ROOT_DIR
from xai_engine.explainer import GradCAM, compute_ig, compute_lime, compute_shap


@dataclass
class MethodExplanationResult:
    method_name: str
    status: str  # SUCCEEDED | FAILED
    runtime_ms: int
    heatmap: np.ndarray | None
    overlay_png_bytes: bytes | None
    error: str | None = None


class ResearchEngineAdapter:
    """Thread-safe, memory-bounded adapter around verified PyTorch + XAI + ECI v2 modules."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._loaded_key: tuple[str, str] | None = None
        self._loaded_model: torch.nn.Module | None = None
        self._val_transform = get_val_transforms()

    def load_model(self, checkpoint_relpath: str, expected_sha256: str) -> torch.nn.Module:
        ckpt_root = (ROOT_DIR / "outputs" / "checkpoints").resolve()
        ckpt_path = (ROOT_DIR / checkpoint_relpath).resolve()
        if not ckpt_path.is_relative_to(ckpt_root) or not ckpt_path.exists():
            raise FileNotFoundError(f"Trusted checkpoint missing: {checkpoint_relpath}")

        actual_sha = hashlib.sha256(ckpt_path.read_bytes()).hexdigest()
        if actual_sha != expected_sha256:
            raise ValueError(f"Checkpoint checksum mismatch for {checkpoint_relpath}")

        cache_id = (str(ckpt_path), actual_sha)
        with self._lock:
            if self._loaded_key == cache_id and self._loaded_model is not None:
                return self._loaded_model

            # Keep at most one active model in unified memory on M2
            if self._loaded_model is not None:
                del self._loaded_model
                self._loaded_model = None
                if DEVICE_TYPE == "mps":
                    torch.mps.empty_cache()

            model = build_model(freeze_backbone=False)
            state = torch.load(ckpt_path, map_location=DEVICE, weights_only=True)
            model.load_state_dict(state)
            model.eval()
            self._loaded_model = model
            self._loaded_key = cache_id
            return model

    def preprocess(self, image_bytes: bytes) -> tuple[np.ndarray, torch.Tensor, np.ndarray]:
        img_rgb = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
        img_clahe = apply_clahe(img_rgb)
        tensor = self._val_transform(image=img_clahe)["image"]
        display_rgb = denormalize(tensor)
        return img_clahe, tensor, display_rgb

    def predict(self, model: torch.nn.Module, img_tensor: torch.Tensor) -> tuple[str, float]:
        model.eval()
        with torch.no_grad():
            logit = model(img_tensor.unsqueeze(0).to(DEVICE))
            prob = float(torch.sigmoid(logit).item())
        label = "PNEUMONIA" if prob >= 0.5 else "NORMAL"
        return label, prob

    def generate_lung_mask(self, img_clahe: np.ndarray) -> tuple[np.ndarray, str, bytes]:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            mask = get_lung_mask(img_clahe, output_size=(IMG_SIZE, IMG_SIZE))

        used_fallback = any("LMInferer fallback engaged" in str(w.message) for w in caught)
        source = "ellipse_fallback" if used_fallback else "r231"

        mask_rgb = np.stack([mask, mask, mask], axis=-1).astype(np.uint8)
        ok, buf = cv2.imencode(".png", mask_rgb)
        if not ok:
            raise RuntimeError("Failed to encode lung mask PNG.")
        return mask, source, buf.tobytes()

    @staticmethod
    def _render_overlay_png(display_rgb: np.ndarray, hmap: np.ndarray, alpha: float = 0.45) -> bytes:
        norm = (normalize_heatmap(hmap) * 255.0).astype(np.uint8)
        colored = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
        colored_rgb = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
        blended = (alpha * colored_rgb + (1.0 - alpha) * display_rgb).astype(np.uint8)
        ok, buf = cv2.imencode(".png", cv2.cvtColor(blended, cv2.COLOR_RGB2BGR))
        if not ok:
            raise RuntimeError("Failed to encode XAI overlay PNG.")
        return buf.tobytes()

    def explain(
        self,
        model: torch.nn.Module,
        img_tensor: torch.Tensor,
        display_rgb: np.ndarray,
        *,
        fast_mode: bool = True,
    ) -> dict[str, MethodExplanationResult]:
        results: dict[str, MethodExplanationResult] = {}

        # 1. Grad-CAM
        t0 = time.perf_counter()
        try:
            target_layer = get_target_layer(model)
            gcam = GradCAM(model, target_layer)
            try:
                h_gcam = gcam.compute(img_tensor)
            finally:
                gcam.remove_hooks()
            png = self._render_overlay_png(display_rgb, h_gcam)
            results["gradcam"] = MethodExplanationResult(
                method_name="gradcam",
                status="SUCCEEDED",
                runtime_ms=int((time.perf_counter() - t0) * 1000),
                heatmap=h_gcam,
                overlay_png_bytes=png,
            )
        except Exception as exc:
            results["gradcam"] = MethodExplanationResult(
                method_name="gradcam",
                status="FAILED",
                runtime_ms=int((time.perf_counter() - t0) * 1000),
                heatmap=None,
                overlay_png_bytes=None,
                error=str(exc)[:300],
            )

        # 2. Integrated Gradients
        t1 = time.perf_counter()
        try:
            n_steps = 15 if fast_mode else 30
            h_ig = compute_ig(model, img_tensor, n_steps=n_steps)
            png = self._render_overlay_png(display_rgb, h_ig)
            results["ig"] = MethodExplanationResult(
                method_name="ig",
                status="SUCCEEDED",
                runtime_ms=int((time.perf_counter() - t1) * 1000),
                heatmap=h_ig,
                overlay_png_bytes=png,
            )
        except Exception as exc:
            results["ig"] = MethodExplanationResult(
                method_name="ig",
                status="FAILED",
                runtime_ms=int((time.perf_counter() - t1) * 1000),
                heatmap=None,
                overlay_png_bytes=None,
                error=str(exc)[:300],
            )

        # 3. GradientSHAP
        t2 = time.perf_counter()
        try:
            n_bg = 4 if fast_mode else 8
            h_shap = compute_shap(model, img_tensor, n_bg=n_bg)
            png = self._render_overlay_png(display_rgb, h_shap)
            results["shap"] = MethodExplanationResult(
                method_name="shap",
                status="SUCCEEDED",
                runtime_ms=int((time.perf_counter() - t2) * 1000),
                heatmap=h_shap,
                overlay_png_bytes=png,
            )
        except Exception as exc:
            results["shap"] = MethodExplanationResult(
                method_name="shap",
                status="FAILED",
                runtime_ms=int((time.perf_counter() - t2) * 1000),
                heatmap=None,
                overlay_png_bytes=None,
                error=str(exc)[:300],
            )

        # 4. LIME
        t3 = time.perf_counter()
        try:
            n_samples = 50 if fast_mode else 80
            h_lime = compute_lime(model, img_tensor, n_samples=n_samples)
            png = self._render_overlay_png(display_rgb, h_lime)
            results["lime"] = MethodExplanationResult(
                method_name="lime",
                status="SUCCEEDED",
                runtime_ms=int((time.perf_counter() - t3) * 1000),
                heatmap=h_lime,
                overlay_png_bytes=png,
            )
        except Exception as exc:
            results["lime"] = MethodExplanationResult(
                method_name="lime",
                status="FAILED",
                runtime_ms=int((time.perf_counter() - t3) * 1000),
                heatmap=None,
                overlay_png_bytes=None,
                error=str(exc)[:300],
            )

        return results

    def calculate_eci(
        self,
        explanations: dict[str, MethodExplanationResult],
        lung_mask: np.ndarray,
    ) -> dict[str, Any]:
        heatmaps = {
            name: res.heatmap
            for name, res in explanations.items()
            if res.status == "SUCCEEDED" and res.heatmap is not None
        }
        return compute_eci_v2(heatmaps, lung_mask)

    @property
    def active_device(self) -> str:
        return DEVICE_TYPE


_ENGINE_SINGLETON: ResearchEngineAdapter | None = None


def get_research_engine() -> ResearchEngineAdapter:
    global _ENGINE_SINGLETON
    if _ENGINE_SINGLETON is None:
        _ENGINE_SINGLETON = ResearchEngineAdapter()
    return _ENGINE_SINGLETON
