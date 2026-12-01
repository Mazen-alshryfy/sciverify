# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""Runnable quickstart examples demonstrating SciVerify on real numerical defects."""

from __future__ import annotations

import json

from sciverify import (
    AdversarialVerificationEngine,
    ScientificContract,
    audit_componentwise_cancellation,
)


def demo_shifted_variance() -> dict:
    """Expose catastrophic IEEE-754 cancellation hidden behind a green toy test."""
    buggy_impl = """
import numpy as np

def sample_variance(x):
    arr = np.asarray(x, dtype=float)
    n = len(arr)
    return float((np.sum(arr ** 2) - (np.sum(arr) ** 2) / n) / (n - 1))
"""
    toy_test = """
import numpy as np

def test_sample_variance():
    val = sample_variance([1.0, 2.0, 3.0, 4.0])
    assert np.isclose(val, 1.6666666667, rtol=1e-3)
"""
    engine = AdversarialVerificationEngine(run_mutations=True)
    contract = ScientificContract(
        name="sample_variance",
        family="ieee754_cancellation",
        shift_invariant_mode="unchanged",
        description="Sample variance must be invariant under constant additive location shifts.",
    )
    verdict = engine.audit("demo_var", buggy_impl, toy_test, "sample_variance", contract)
    return {
        "case": verdict.case_id,
        "naive_pytest_passed": verdict.naive_pytest_passed,
        "sciverify_passed": verdict.sciverify_passed,
        "tautology_flags": verdict.tautology_flags,
        "defect_code": verdict.witness.defect_code if verdict.witness else None,
        "witness": verdict.witness.witness_description if verdict.witness else None,
    }


def demo_broadcast_row_norm() -> dict:
    """Expose a missing keepdims=True NumPy broadcasting defect hidden by an identity matrix test."""
    buggy_impl = """
import numpy as np

def normalize_rows(matrix):
    arr = np.asarray(matrix, dtype=float)
    return arr / np.sum(arr, axis=1)
"""
    identity_test = """
import numpy as np

def test_normalize_rows():
    out = normalize_rows(np.eye(3))
    assert np.allclose(out, np.eye(3))
"""
    engine = AdversarialVerificationEngine(run_mutations=True)
    contract = ScientificContract(
        name="normalize_rows",
        family="broadcast_shape",
        expected_shape_kind="matrix_ND",
        description="Row normalization must preserve matrix shape and sum each row to 1.",
    )
    verdict = engine.audit("demo_broadcast", buggy_impl, identity_test, "normalize_rows", contract)
    return {
        "case": verdict.case_id,
        "naive_pytest_passed": verdict.naive_pytest_passed,
        "sciverify_passed": verdict.sciverify_passed,
        "tautology_flags": verdict.tautology_flags,
        "defect_code": verdict.witness.defect_code if verdict.witness else None,
    }


def demo_decimal_shadow_quadratic() -> dict:
    """Compare unstable textbook quadratic root vs. stable Citardauq formulation."""
    unstable = """
import math

def small_root(a, b, c):
    disc = math.sqrt(b * b - 4.0 * a * c)
    return (-b + disc) / (2.0 * a)
"""
    stable = """
import math

def small_root(a, b, c):
    disc = math.sqrt(b * b - 4.0 * a * c)
    return (2.0 * c) / (-b - disc)
"""
    def unstable_fn(a: float, b: float, c: float) -> float:
        import math
        return (-b + math.sqrt(b * b - 4.0 * a * c)) / (2.0 * a)

    def stable_fn(a: float, b: float, c: float) -> float:
        import math
        return (2.0 * c) / (-b - math.sqrt(b * b - 4.0 * a * c))

    probes = [(1.0, 1e9, 1.0)]
    u_res = audit_componentwise_cancellation(unstable_fn, unstable, "small_root", probes)
    s_res = audit_componentwise_cancellation(stable_fn, stable, "small_root", probes)
    return {
        "unstable_passed": u_res["passed"],
        "unstable_rel_err": round(float(u_res.get("relative_error", 0.0)), 6),
        "unstable_cond": round(float(u_res.get("condition_number_kappa", 1.0)), 3),
        "stable_passed": s_res["passed"],
    }


def main() -> None:
    report = {
        "shifted_variance": demo_shifted_variance(),
        "broadcast_row_norm": demo_broadcast_row_norm(),
        "decimal_shadow_quadratic": demo_decimal_shadow_quadratic(),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
