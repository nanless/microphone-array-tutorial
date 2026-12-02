"""Optional comparisons requiring the matching installed package and its locked checkout."""

import importlib.metadata
import unittest

from codes.chapters.ch04.core.upstream_contracts import CACHE
from codes.chapters.ch07.examples.compare_online_wpe_reference import (
    NARA_WPE_VERSION, compare_locked_upstream,
)
from codes.chapters.ch07.wpe_temporal_contract import report


class TestLockedWPEComparisons(unittest.TestCase):
    def setUp(self):
        try:
            version = importlib.metadata.version("nara-wpe")
        except importlib.metadata.PackageNotFoundError:
            self.skipTest("optional nara-wpe package is not installed")
        self.assertEqual(version, NARA_WPE_VERSION, "installed nara-wpe differs from the locked version")
        checkout = CACHE / "nara_wpe"
        if not checkout.exists() and not checkout.is_symlink():
            self.skipTest("optional fixed nara-wpe source checkout is absent")
        # The actual comparisons verify the present checkout and installed bytes.

    def test_online_reference(self):
        result = compare_locked_upstream()
        self.assertEqual(result["status"], "checked")
        self.assertLess(result["adapted_numpy_vs_upstream_max_abs"], 1e-12)

    def test_temporal_contract(self):
        result = report()["locked_upstream"]
        self.assertEqual(result["status"], "checked")
        self.assertEqual(result["online"]["earlier_online_output_max_abs_difference"], 0.0)
        self.assertTrue(all(row["bitwise_equal_to_whole"] for row in result["online"]["outer_chunk_checks"]))
        self.assertGreater(result["offline_control"]["earlier_output_max_abs_difference"], 0.01)
