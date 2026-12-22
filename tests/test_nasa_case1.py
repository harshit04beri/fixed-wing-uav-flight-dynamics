"""Reference-based verification of NASA CR-2144 B-747 flight condition 4."""

import copy
import tempfile
import unittest
from pathlib import Path

import numpy as np

from validation.nasa_case_1.benchmark import (
    build_case_model,
    evaluate,
    load_case,
    pair_roots,
    source_descriptor,
    write_run,
)


class NasaCaseOneTests(unittest.TestCase):
    def setUp(self):
        self.case = load_case()

    def test_published_modal_factors_and_poles(self):
        report = evaluate(self.case)
        self.assertTrue(report["modal_benchmark_pass"], report["comparisons"])
        self.assertEqual(report["modal_analysis"]["stability"], "stable")

    def test_source_implicit_equations_match_production_builder(self):
        model = build_case_model(self.case)
        E, F, G = source_descriptor(self.case)
        foot = self.case["conversions_and_assumptions"]["metres_per_foot"]
        S = np.diag([foot, foot, 1, 1])
        # Residual equations, not a second copy of the explicit builder formula.
        np.testing.assert_allclose(E @ np.linalg.solve(S, model.A @ S), F,
                                   atol=1e-12, rtol=1e-12)
        np.testing.assert_allclose(E @ np.linalg.solve(S, model.B), G,
                                   atol=1e-12, rtol=1e-12)

    def test_feet_to_metres_similarity_preserves_poles_and_elevator(self):
        si = build_case_model(self.case)
        imperial_case = copy.deepcopy(self.case)
        foot = self.case["conversions_and_assumptions"]["metres_per_foot"]
        imperial_case["conversions_and_assumptions"]["metres_per_foot"] = 1.0
        imperial_case["conversions_and_assumptions"]["gravity_m_s2"] /= foot
        imperial = build_case_model(imperial_case)
        S = np.diag([foot, foot, 1, 1])
        np.testing.assert_allclose(si.A, S @ imperial.A @ np.linalg.inv(S), atol=1e-12)
        np.testing.assert_allclose(si.B, S @ imperial.B, atol=1e-12)
        self.assertLess(si.B[2, 0], 0, "positive NASA elevator must pitch nose down")

    def test_pole_matching_ignores_eigensolver_order(self):
        expected = np.array([-1+2j, -1-2j, -.01+.03j, -.01-.03j])
        actual = expected[[3, 0, 2, 1]]
        np.testing.assert_array_equal(pair_roots(actual, expected), expected)

    def test_unaligned_axes_are_rejected(self):
        self.case["condition"]["alpha_deg"] = 2.0
        with self.assertRaisesRegex(ValueError, "aligned axes"):
            build_case_model(self.case)

    def test_wrong_pitch_derivative_fails_reference_comparison(self):
        self.case["derivatives_imperial"]["Mw"]["value"] *= 1.2
        self.assertFalse(evaluate(self.case)["modal_benchmark_pass"])

    def test_existing_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory) / "existing.txt"
            sentinel.write_text("preserve me")
            with self.assertRaises(FileExistsError):
                write_run(directory, plots=False)
            self.assertEqual(sentinel.read_text(), "preserve me")
            self.assertEqual(list(Path(directory).iterdir()), [sentinel])


if __name__ == "__main__":
    unittest.main()
