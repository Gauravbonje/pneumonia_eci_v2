"""
test_pipeline_integration.py — Comprehensive end-to-end integration and regression tests
for the ECI v2 capstone framework.
"""

import unittest
import torch
import numpy as np
from pathlib import Path

from configs.base_config import DEVICE, IMG_SIZE
from models.backbones import build_model, get_target_layer
from models.regularized_loss import AttentionGatedShortcutLoss
from eci_metrics.calculator import (
    compute_eci_v2,
    top_k_binary_mask,
    pairwise_iou,
    compute_lung_overlap,
    compute_corner_penalty,
    normalize_heatmap,
    check_heatmap_status,
    STATUS_VALID,
    STATUS_INVALID_NON_FINITE,
    STATUS_UNINFORMATIVE_ZERO,
    STATUS_UNINFORMATIVE_CONSTANT
)
from data_pipeline.splitter import extract_patient_info


class TestECIv2Integration(unittest.TestCase):

    def setUp(self):
        self.h = IMG_SIZE
        self.w = IMG_SIZE

    def test_01_model_and_hooks(self):
        """Verify EfficientNet-B4 construction and target layer hooking."""
        model = build_model(freeze_backbone=True)
        self.assertIsNotNone(model)
        target = get_target_layer(model)
        self.assertIsNotNone(target)
        
        # Test forward pass with dummy tensor
        dummy = torch.randn(1, 3, self.h, self.w).to(DEVICE)
        out = model(dummy)
        self.assertEqual(out.shape, (1, 1))

    def test_02_attention_gated_loss_backward(self):
        """Verify differentiability and non-zero gradient flow in AttentionGatedShortcutLoss."""
        loss_fn = AttentionGatedShortcutLoss(lambda_corner=0.5, lambda_lung=0.25)
        logits = torch.randn(2, 1, requires_grad=True)
        targets = torch.tensor([[1.0], [0.0]])
        features = torch.randn(2, 64, 12, 12, requires_grad=True)
        
        corners = torch.zeros(2, self.h, self.w)
        corners[:, :30, :30] = 1.0
        lungs = torch.ones(2, self.h, self.w)

        loss, details = loss_fn(logits, targets, features, corners, lungs)
        self.assertTrue(torch.isfinite(loss))
        self.assertIn("bce_loss", details)
        self.assertIn("corner_loss", details)

        loss.backward()
        self.assertIsNotNone(features.grad)
        self.assertGreater(features.grad.norm().item(), 0.0)

    def test_03_top_k_positive_support_semantics(self):
        """Verify top_k_binary_mask avoids percentile collapse on sparse heatmaps."""
        # 1. Sparse heatmap (5% positive pixels)
        sparse = np.zeros((100, 100), dtype=np.float32)
        sparse[:5, :10] = 1.0  # 50 pixels = 0.5% of total
        status = check_heatmap_status(sparse)
        self.assertEqual(status, STATUS_VALID)
        mask = top_k_binary_mask(sparse, k=0.20)
        self.assertEqual(mask.sum(), 50)  # Exactly positive support selected, no background zeros

        # 2. Dense continuous heatmap
        np.random.seed(42)
        dense = np.random.uniform(0.1, 1.0, (100, 100)).astype(np.float32)
        status_dense = check_heatmap_status(dense)
        self.assertEqual(status_dense, STATUS_VALID)
        mask_dense = top_k_binary_mask(dense, k=0.20)
        ratio = mask_dense.sum() / mask_dense.size
        self.assertAlmostEqual(ratio, 0.20, delta=0.03)

    def test_04_sentinels_and_safety_flags(self):
        """Verify all-zero, constant, and non-finite heatmaps trigger appropriate status sentinels."""
        # All zeros
        zeros = np.zeros((100, 100), dtype=np.float32)
        s_zero = check_heatmap_status(zeros)
        self.assertEqual(s_zero, STATUS_UNINFORMATIVE_ZERO)
        m_zero = top_k_binary_mask(zeros)
        self.assertEqual(m_zero.sum(), 0)

        # Constant
        const = np.ones((100, 100), dtype=np.float32) * 0.75
        s_const = check_heatmap_status(const)
        self.assertEqual(s_const, STATUS_UNINFORMATIVE_CONSTANT)

        # Non-finite (NaN / Inf)
        bad = np.zeros((100, 100), dtype=np.float32)
        bad[10, 10] = np.nan
        s_bad = check_heatmap_status(bad)
        self.assertEqual(s_bad, STATUS_INVALID_NON_FINITE)

    def test_05_eci_v2_composite_bounds(self):
        """Verify that ECI v2 is strictly bounded in [0.0, 1.0] and triggers clinical flags."""
        dummy_lung = np.zeros((self.h, self.w), dtype=np.uint8)
        dummy_lung[50:300, 50:300] = 255

        # Identical valid heatmaps (perfect consensus, inside lung)
        good_hmap = np.zeros((self.h, self.w), dtype=np.float32)
        good_hmap[100:200, 100:200] = 1.0
        heatmaps_good = {
            "gradcam": good_hmap,
            "ig": good_hmap,
            "shap": good_hmap,
            "lime": good_hmap,
        }
        res_good = compute_eci_v2(heatmaps_good, dummy_lung)
        self.assertGreaterEqual(res_good["eci_score"], 0.0)
        self.assertLessEqual(res_good["eci_score"], 1.0)
        self.assertFalse(res_good["flagged"])
        self.assertEqual(res_good["method_status"]["gradcam"], STATUS_VALID)

        # Corrupted heatmaps with NaN -> Must be FLAGGED
        heatmaps_corrupt = dict(heatmaps_good)
        bad_hmap = good_hmap.copy()
        bad_hmap[0, 0] = np.nan
        heatmaps_corrupt["shap"] = bad_hmap
        res_corrupt = compute_eci_v2(heatmaps_corrupt, dummy_lung)
        self.assertTrue(res_corrupt["flagged"])
        self.assertEqual(res_corrupt["method_status"]["shap"], STATUS_INVALID_NON_FINITE)

    def test_06_patient_id_parsing(self):
        """Verify patient ID regex parser extracts cohort IDs correctly."""
        p1, sub1 = extract_patient_info(Path("person123_bacteria_456.jpeg"), "PNEUMONIA")
        self.assertEqual(p1, "pneu_123")
        self.assertEqual(sub1, "bacteria")

        p2, sub2 = extract_patient_info(Path("person789_virus_12.jpeg"), "PNEUMONIA")
        self.assertEqual(p2, "pneu_789")
        self.assertEqual(sub2, "virus")

        p3, sub3 = extract_patient_info(Path("NORMAL2-IM-0345-0001.jpeg"), "NORMAL")
        self.assertEqual(p3, "norm_0345")
        self.assertEqual(sub3, "normal")


if __name__ == "__main__":
    unittest.main()
