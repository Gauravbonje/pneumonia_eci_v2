"""
test_smoke.py — Automated test suite for ECI v2 modular architecture.
Verifies module imports, edge-case boundary conditions, percentile ties,
invalid heatmap sentinels, float32/float64 consistency, and model forward passes.
"""
import unittest
import numpy as np
import torch
import warnings


class TestConfigs(unittest.TestCase):
    def test_config_constants(self):
        from configs.base_config import (
            DEVICE, IMG_SIZE, BATCH_SIZE, ECI_LOW_THRESHOLD,
            ECI_HIGH_THRESHOLD, METHOD_WEIGHTS
        )
        self.assertIn(DEVICE.type, ["mps", "cuda", "cpu"])
        self.assertEqual(IMG_SIZE, 380)
        self.assertEqual(BATCH_SIZE, 16)
        self.assertAlmostEqual(sum(METHOD_WEIGHTS.values()), 1.0, places=5)
        self.assertLess(ECI_LOW_THRESHOLD, ECI_HIGH_THRESHOLD)


class TestECIMetricsNumericalAudits(unittest.TestCase):
    def setUp(self):
        self.h, self.w = 100, 100

    def test_percentile_ties_and_area_effects(self):
        """Audit: Ties at percentile threshold (e.g. discrete superpixel steps)."""
        from eci_metrics.calculator import top_k_binary_mask
        hmap = np.zeros((self.h, self.w), dtype=np.float32)
        # Block of 3,000 pixels (30%) tied at exact value 0.60
        hmap[:30, :] = 0.60
        hmap[30:, :] = 0.10

        # With k=0.20, the 80th percentile is 0.60.
        # Since 30% of pixels equal 0.60, all tied pixels are selected (area = 30% > 20%)
        mask = top_k_binary_mask(hmap, k=0.20)
        selected_ratio = float(mask.sum() / (self.h * self.w))
        self.assertAlmostEqual(selected_ratio, 0.30, places=4)
        self.assertEqual(mask.shape, (self.h, self.w))
        self.assertEqual(mask.dtype, np.float32)

    def test_negative_values_and_values_outside_unit_interval(self):
        """Audit: Signed and unscaled heatmaps (e.g. raw gradients in [-10, 50])."""
        from eci_metrics.calculator import normalize_heatmap, top_k_binary_mask
        raw_hmap = np.random.uniform(-10.0, 50.0, (self.h, self.w)).astype(np.float32)
        norm = normalize_heatmap(raw_hmap)

        self.assertAlmostEqual(float(norm.min()), 0.0, places=5)
        self.assertAlmostEqual(float(norm.max()), 1.0, places=5)
        self.assertEqual(norm.shape, (self.h, self.w))

        mask = top_k_binary_mask(norm, k=0.20)
        self.assertEqual(mask.dtype, np.float32)
        active_ratio = float(mask.sum() / (self.h * self.w))
        self.assertAlmostEqual(active_ratio, 0.20, delta=0.02)

    def test_empty_array_handling(self):
        """Audit: Empty arrays of shape (0, 0) or None."""
        from eci_metrics.calculator import (
            normalize_heatmap, top_k_binary_mask,
            compute_lung_overlap, compute_corner_penalty,
            check_heatmap_status, STATUS_EMPTY
        )
        empty = np.zeros((0, 0), dtype=np.float32)
        self.assertEqual(check_heatmap_status(empty), STATUS_EMPTY)
        self.assertEqual(check_heatmap_status(None), STATUS_EMPTY)

        norm_empty = normalize_heatmap(empty)
        self.assertEqual(norm_empty.size, 0)

        mask_empty = top_k_binary_mask(empty)
        self.assertEqual(mask_empty.size, 0)

        lo_empty = compute_lung_overlap(empty, np.zeros((10, 10), dtype=np.uint8))
        self.assertEqual(lo_empty, 0.0)

        cp_empty = compute_corner_penalty(empty)
        self.assertEqual(cp_empty, 0.0)

    def test_different_k_values(self):
        """Audit: Verify consistent behavior across various k thresholds (10%, 20%, 30%, 50%)."""
        from eci_metrics.calculator import top_k_binary_mask
        hmap = np.random.uniform(0.0, 1.0, (self.h, self.w)).astype(np.float32)

        for k_val in [0.10, 0.20, 0.30, 0.50]:
            mask = top_k_binary_mask(hmap, k=k_val)
            active_fraction = float(mask.sum() / (self.h * self.w))
            self.assertAlmostEqual(active_fraction, k_val, delta=0.015)

    def test_float32_vs_float64_consistency(self):
        """Audit: Numerical stability and identical behavior across float32 and float64."""
        from eci_metrics.calculator import (
            normalize_heatmap, top_k_binary_mask,
            compute_lung_overlap, compute_corner_penalty
        )
        np.random.seed(42)
        arr = np.random.uniform(0.0, 1.0, (self.h, self.w))
        lung_mask = np.zeros((self.h, self.w), dtype=np.uint8)
        lung_mask[20:80, 20:80] = 255

        arr_f32 = arr.astype(np.float32)
        arr_f64 = arr.astype(np.float64)

        norm_f32 = normalize_heatmap(arr_f32)
        norm_f64 = normalize_heatmap(arr_f64)
        np.testing.assert_allclose(norm_f32, norm_f64, rtol=1e-5, atol=1e-5)

        mask_f32 = top_k_binary_mask(norm_f32, k=0.20)
        mask_f64 = top_k_binary_mask(norm_f64, k=0.20)
        np.testing.assert_allclose(mask_f32, mask_f64)

        lo_f32 = compute_lung_overlap(norm_f32, lung_mask)
        lo_f64 = compute_lung_overlap(norm_f64, lung_mask)
        self.assertAlmostEqual(lo_f32, lo_f64, places=5)

        cp_f32 = compute_corner_penalty(norm_f32)
        cp_f64 = compute_corner_penalty(norm_f64)
        self.assertAlmostEqual(cp_f32, cp_f64, places=5)

    def test_invalid_nan_inf_with_status_warning(self):
        """Audit: Ensure NaN/Inf is NOT silently converted into a reliable explanation."""
        from eci_metrics.calculator import (
            check_heatmap_status, STATUS_INVALID_NON_FINITE,
            compute_eci_v2, normalize_heatmap
        )
        nan_map = np.random.uniform(0.1, 0.9, (self.h, self.w)).astype(np.float32)
        nan_map[10, 10] = np.nan

        # Status must explicitly recognize invalid non-finite input
        status = check_heatmap_status(nan_map)
        self.assertEqual(status, STATUS_INVALID_NON_FINITE)

        # Normalization emits warning
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            _ = normalize_heatmap(nan_map)
            self.assertTrue(any(issubclass(item.category, RuntimeWarning) for item in w))

        # Downstream ECI MUST flag the prediction as unreliable
        lung_mask = np.ones((self.h, self.w), dtype=np.uint8) * 255
        heatmaps = {
            "gradcam": np.random.uniform(0.1, 0.9, (self.h, self.w)).astype(np.float32),
            "ig":      np.random.uniform(0.1, 0.9, (self.h, self.w)).astype(np.float32),
            "shap":    np.random.uniform(0.1, 0.9, (self.h, self.w)).astype(np.float32),
            "lime":    nan_map,  # One corrupted method!
        }
        res = compute_eci_v2(heatmaps, lung_mask)
        self.assertTrue(res["flagged"])
        self.assertIn("CRITICAL", res["flag_reason"])
        self.assertIn("lime", res["flag_reason"])
        self.assertEqual(res["method_status"]["lime"], STATUS_INVALID_NON_FINITE)

    def test_distinguish_uninformative_vs_out_of_lung(self):
        """Audit: Distinguish uninformative maps from informative out-of-lung maps."""
        from eci_metrics.calculator import (
            compute_lung_overlap, compute_corner_penalty,
            check_heatmap_status, STATUS_UNINFORMATIVE_ZERO, STATUS_VALID
        )
        lung_mask = np.zeros((self.h, self.w), dtype=np.uint8)
        lung_mask[20:80, 20:80] = 255

        # Condition A: Uninformative all-zero heatmap
        zero_map = np.zeros((self.h, self.w), dtype=np.float32)
        self.assertEqual(check_heatmap_status(zero_map), STATUS_UNINFORMATIVE_ZERO)
        self.assertEqual(compute_lung_overlap(zero_map, lung_mask), 0.0)
        self.assertEqual(compute_corner_penalty(zero_map), 0.0)

        # Condition B: Informative but strictly out-of-lung (corner marker)
        corner_map = np.zeros((self.h, self.w), dtype=np.float32)
        corner_map[:10, :10] = 1.0  # concentrated in top-left corner
        self.assertEqual(check_heatmap_status(corner_map), STATUS_VALID)
        lo_corner = compute_lung_overlap(corner_map, lung_mask)
        cp_corner = compute_corner_penalty(corner_map)
        # LO must be 0 (no lung overlap), but CP must be 1.0 (pure corner activation)
        self.assertEqual(lo_corner, 0.0)
        self.assertAlmostEqual(cp_corner, 1.0, places=4)


class TestModelArchitecture(unittest.TestCase):
    def test_model_build_and_forward(self):
        from models.backbones import build_model
        from configs.base_config import DEVICE
        model = build_model(freeze_backbone=True)
        dummy_input = torch.randn(1, 3, 380, 380, device=DEVICE)
        with torch.no_grad():
            output = model(dummy_input)
        self.assertEqual(output.shape, (1, 1))


if __name__ == "__main__":
    unittest.main()
