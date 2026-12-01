# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

"""Comprehensive unit and integration tests covering all 10 SciVerify modules."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest

import sciverify
from sciverify import (
    AdversarialVerificationEngine,
    ScientificContract,
    analyze_test_tautology,
    audit_componentwise_cancellation,
    audit_scientific_pair,
    compile_decimal_shadow,
    generate_scientific_mutants,
    prove_ieee754_float64_absorption_bitblast,
    synthesize_z3_witness,
    verify_contract_with_witness,
)
from sciverify.cli import main as cli_main
from sciverify.engine import run_pytest_style_suite


# ---------------------------------------------------------------------------
# 1. Package metadata and public API exports
# ---------------------------------------------------------------------------

def test_package_version_and_exports() -> None:
    assert sciverify.__version__ == "0.3.1"
    for symbol in [
        "ScientificContract",
        "WitnessReport",
        "AuditVerdict",
        "TautologyFinding",
        "Z3Witness",
        "MutantSpec",
        "AdversarialVerificationEngine",
        "analyze_test_tautology",
        "synthesize_z3_witness",
        "prove_ieee754_float64_absorption_bitblast",
        "generate_scientific_mutants",
        "verify_contract_with_witness",
        "compile_decimal_shadow",
        "audit_componentwise_cancellation",
        "audit_scientific_pair",
    ]:
        assert hasattr(sciverify, symbol)


# ---------------------------------------------------------------------------
# 2. Layer 1: Static AST tautology detection (all 7 codes + clean baseline)
# ---------------------------------------------------------------------------

def test_tautology_syntax_error_reported() -> None:
    findings = analyze_test_tautology("def broken(:", "def test_x(): pass")
    assert [f.code for f in findings] == ["TAUT-SYNTAX"]


def test_tautology_mirror_and_loose_tol_and_toy_domain() -> None:
    impl = "def f(x):\n    return (np.sum(x ** 2) - np.sum(x) ** 2 / len(x)) / (len(x) - 1)\n"
    test = (
        "def test_f():\n"
        "    a = np.array([1.0, 2.0, 3.0])\n"
        "    exp = (np.sum(a ** 2) - np.sum(a) ** 2 / len(a)) / (len(a) - 1)\n"
        "    assert np.isclose(f(a), exp, rtol=0.1)\n"
    )
    codes = {f.code for f in analyze_test_tautology(impl, test)}
    assert "TAUT-MIRROR" in codes
    assert "TAUT-LOOSE-TOL" in codes
    assert "TAUT-TOY-DOMAIN" in codes


def test_tautology_smoke_only_assertion() -> None:
    impl = "def scale(x):\n    return np.asarray(x) * 2.0\n"
    test = "def test_scale():\n    out = scale(np.array([1e6, 2e6]))\n    assert out.shape == (2,)\n"
    codes = {f.code for f in analyze_test_tautology(impl, test)}
    assert "TAUT-SMOKE" in codes
    assert "TAUT-TOY-DOMAIN" not in codes


def test_tautology_no_nan_and_seed_lock() -> None:
    impl = (
        "def mc_clean_avg(x, seed=0):\n"
        "    rng = np.random.default_rng(seed)\n"
        "    clean = np.nan_to_num(x, nan=0.0)\n"
        "    return float(np.mean(clean) + rng.normal(0.0, 1e-9))\n"
    )
    test = (
        "def test_mc():\n"
        "    val = mc_clean_avg([1.0, 2.0, 3.0], seed=42)\n"
        "    assert np.isclose(val, 2.0)\n"
    )
    codes = {f.code for f in analyze_test_tautology(impl, test)}
    assert "TAUT-NO-NAN-INPUT" in codes
    assert "TAUT-SEED-LOCK" in codes


def test_tautology_clean_well_tested_suite_has_no_findings() -> None:
    impl = "def mean_valid(x):\n    arr = np.asarray(x, dtype=float)\n    return float(np.nanmean(arr))\n"
    test = (
        "def test_mean_valid():\n"
        "    arr = np.array([1e8, np.nan, 1e8 + 2.0])\n"
        "    assert np.isclose(mean_valid(arr), 1e8 + 1.0, rtol=1e-12)\n"
    )
    assert analyze_test_tautology(impl, test) == []


# ---------------------------------------------------------------------------
# 3. Layer 2: Z3 SMT synthesis across all 6 families and 4 IEEE-754 modes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "family,mode",
    [
        ("ieee754_cancellation", "unchanged"),
        ("ieee754_cancellation", "equivariant"),
        ("ieee754_cancellation", "small_arg_limit"),
        ("ieee754_cancellation", "quadratic_product"),
        ("broadcast_shape", None),
        ("cv_leakage", None),
        ("conservation_units", None),
        ("prng_parallel", None),
        ("nan_swallowing", None),
    ],
)
def test_z3_synthesizer_all_families(family: str, mode: str | None) -> None:
    contract = ScientificContract(name="target", family=family, shift_invariant_mode=mode)
    witness = synthesize_z3_witness(contract, seed_offset=1)
    assert witness.solver_status == "sat"
    assert witness.inputs
    assert witness.smt_theory
    assert witness.z3_formula


def test_z3_fp64_absorption_bitblast_theorem() -> None:
    proof = prove_ieee754_float64_absorption_bitblast(min_power=53)
    assert proof["status"] == "sat"
    assert "QF_FP" in proof["smt_theory"]
    assert proof["witness_d"] is not None


# ---------------------------------------------------------------------------
# 4. Layer 3: Domain-specific scientific AST mutator (11 operators + edge cases)
# ---------------------------------------------------------------------------

def test_scientific_mutator_covers_domain_operators() -> None:
    rich_impl = """
import numpy as np

def rich_kernel(X, y):
    m = np.sum(X, axis=1, keepdims=True)
    v = np.var(X, ddof=1)
    part = y[:4]
    diff = m - 1.0
    sq = diff ** 2
    scaled = sq * 0.99
    ratio = scaled / (v + 1.0)
    clean = np.nan_to_num(ratio, nan=0.0)
    draws = np.random.normal(0.0, 1.0, size=10)
    return float(np.sum(clean) + np.sum(part) + np.sum(draws))
"""
    mutants = generate_scientific_mutants(rich_impl, max_mutants=20)
    operators = {m.operator for m in mutants}
    assert len(mutants) >= 8
    assert "SCI-BROADCAST-DROP-KEEPDIMS" in operators
    assert "SCI-AXIS-TRANSPOSE" in operators
    assert "SCI-BESSEL-DDOF" in operators
    assert "SCI-WINDOW-OFF-BY-ONE" in operators
    assert "SCI-SIGN-INVERSION" in operators
    assert "SCI-DIMENSIONAL-EXPONENT" in operators
    assert "SCI-DENOMINATOR-BIAS" in operators
    assert "SCI-NAN-IMPUTE-SHIFT" in operators
    # Ensure every mutant is syntactically valid Python
    for m in mutants:
        compile(m.mutated_source, f"<{m.mutant_id}>", "exec")


def test_scientific_mutator_handles_syntax_error_and_limit() -> None:
    assert generate_scientific_mutants("def broken(:") == []
    src = "def f(X):\n    return X / np.sum(X, axis=1, keepdims=True)\n"
    assert len(generate_scientific_mutants(src, max_mutants=1)) == 1


# ---------------------------------------------------------------------------
# 5. Layer 4: Metamorphic verification across ALL 6 families (buggy vs. sound)
# ---------------------------------------------------------------------------

def test_family_ieee754_logsumexp_buggy_vs_sound() -> None:
    contract = ScientificContract(
        name="lse", family="ieee754_cancellation", shift_invariant_mode="equivariant"
    )
    witness = synthesize_z3_witness(contract)

    def buggy_lse(x):
        return float(np.log(np.sum(np.exp(x))))

    def sound_lse(x):
        m = np.max(x)
        return float(m + np.log(np.sum(np.exp(x - m))))

    r_bug = verify_contract_with_witness(buggy_lse, contract, witness)
    r_ok = verify_contract_with_witness(sound_lse, contract, witness)
    assert not r_bug.passed
    assert r_bug.defect_code == "DEFECT-IEEE754-EXP-OVERFLOW"
    assert r_ok.passed
    assert r_ok.defect_code == "OK"


def test_family_ieee754_small_arg_buggy_vs_sound() -> None:
    contract = ScientificContract(
        name="one_minus_cos", family="ieee754_cancellation", shift_invariant_mode="small_arg_limit"
    )
    witness = synthesize_z3_witness(contract)

    def buggy_trig(x):
        x = np.asarray(x, dtype=float)
        return (1.0 - np.cos(x)) / (x * x)

    def sound_trig(x):
        x = np.asarray(x, dtype=float)
        s = np.sin(0.5 * x)
        return 2.0 * (s * s) / (x * x)

    assert not verify_contract_with_witness(buggy_trig, contract, witness).passed
    assert verify_contract_with_witness(sound_trig, contract, witness).passed


def test_family_broadcast_shape_outer_product_and_keepdims() -> None:
    c_vec = ScientificContract(name="mse", family="broadcast_shape", expected_shape_kind="vector_N")
    w_vec = synthesize_z3_witness(c_vec)
    r_outer = verify_contract_with_witness(lambda a, b: float(np.mean((a - b) ** 2)), c_vec, w_vec)
    r_ok = verify_contract_with_witness(
        lambda a, b: float(np.mean((np.ravel(a) - np.ravel(b)) ** 2)), c_vec, w_vec
    )
    assert not r_outer.passed
    assert r_outer.defect_code == "DEFECT-NUMPY-OUTER-BROADCAST"
    assert r_ok.passed

    c_mat = ScientificContract(name="norm", family="broadcast_shape", expected_shape_kind="matrix_ND")
    w_mat = synthesize_z3_witness(c_mat)
    r_bad_mat = verify_contract_with_witness(lambda X: X / np.sum(X, axis=1), c_mat, w_mat)
    r_ok_mat = verify_contract_with_witness(lambda X: X / np.sum(X, axis=1, keepdims=True), c_mat, w_mat)
    assert not r_bad_mat.passed
    assert r_ok_mat.passed


def test_family_cv_leakage_buggy_vs_sound() -> None:
    contract = ScientificContract(name="scale_train", family="cv_leakage", causal_isolation=True)
    witness = synthesize_z3_witness(contract)

    def leaky_scaler(X, y, split):
        mu = np.mean(X, axis=0)
        sd = np.std(X, axis=0) + 1e-12
        return (X[:split] - mu) / sd

    def causal_scaler(X, y, split):
        tr = X[:split]
        mu = np.mean(tr, axis=0)
        sd = np.std(tr, axis=0) + 1e-12
        return (tr - mu) / sd

    r_bad = verify_contract_with_witness(leaky_scaler, contract, witness)
    r_ok = verify_contract_with_witness(causal_scaler, contract, witness)
    assert not r_bad.passed
    assert r_bad.defect_code == "DEFECT-CAUSAL-FOLD-LEAKAGE"
    assert r_ok.passed


def test_family_conservation_and_dimensional_homogeneity() -> None:
    c_cons = ScientificContract(
        name="step_mass", family="conservation_units", conserved_quantity="total_sum"
    )
    w_cons = synthesize_z3_witness(c_cons)
    assert not verify_contract_with_witness(lambda u0, dt, steps: u0 * (0.99 ** steps), c_cons, w_cons).passed
    assert verify_contract_with_witness(lambda u0, dt, steps: u0.copy(), c_cons, w_cons).passed

    c_dim = ScientificContract(
        name="energy", family="conservation_units", conserved_quantity="dimensional_homogeneity", scale_degree=2.0
    )
    w_dim = synthesize_z3_witness(c_dim)
    assert not verify_contract_with_witness(lambda x: float(x ** 2 + x), c_dim, w_dim).passed
    assert verify_contract_with_witness(lambda x: float(3.5 * (x ** 2)), c_dim, w_dim).passed


def test_family_prng_parallel_collusion_vs_independent() -> None:
    contract = ScientificContract(name="mc_workers", family="prng_parallel", parallel_independent=True)
    witness = synthesize_z3_witness(contract)

    def cloned_workers(n_workers, n_draws, base_seed):
        return np.vstack([np.random.default_rng(base_seed).normal(size=n_draws) for _ in range(n_workers)])

    def independent_workers(n_workers, n_draws, base_seed):
        ss = np.random.SeedSequence(base_seed)
        return np.vstack([np.random.default_rng(child).normal(size=n_draws) for child in ss.spawn(n_workers)])

    r_bad = verify_contract_with_witness(cloned_workers, contract, witness)
    r_ok = verify_contract_with_witness(independent_workers, contract, witness)
    assert not r_bad.passed
    assert r_bad.defect_code == "DEFECT-PRNG-WORKER-COLLUSION"
    assert r_ok.passed


def test_family_nan_swallowing_buggy_vs_sound() -> None:
    contract = ScientificContract(name="valid_mean", family="nan_swallowing", nan_policy="valid_count_mean")
    witness = synthesize_z3_witness(contract)

    def diluted_mean(x):
        return float(np.mean(np.nan_to_num(x, nan=0.0)))

    def valid_mean(x):
        return float(np.nanmean(x))

    r_bad = verify_contract_with_witness(diluted_mean, contract, witness)
    r_ok = verify_contract_with_witness(valid_mean, contract, witness)
    assert not r_bad.passed
    assert r_bad.defect_code == "DEFECT-NAN-DENOMINATOR-DILUTION"
    assert r_ok.passed


# ---------------------------------------------------------------------------
# 6. Decimal shadow edge cases, Engine API, and CLI subcommands
# ---------------------------------------------------------------------------

def test_decimal_shadow_compile_edge_cases() -> None:
    assert compile_decimal_shadow("def bad(:", "bad") is None
    assert compile_decimal_shadow("def f(x):\n    return x * 2.0\n", "missing_name") is None
    fn = compile_decimal_shadow("def f(x):\n    return x * 2.0\n", "f")
    assert fn is not None
    res = audit_componentwise_cancellation(lambda x: x, "def bad(:", "bad", [(1.0,)])
    assert res["supported"] is False
    assert res["passed"] is True


def test_engine_stateful_and_run_pytest_style_suite() -> None:
    impl = "def f(x):\n    return float(np.nanmean(x))\n"
    passing_test = "def test_ok():\n    assert np.isclose(f([1.0, np.nan, 3.0]), 2.0)\n"
    failing_test = "def test_fail():\n    assert np.isclose(f([1.0, 3.0]), 999.0)\n"
    assert run_pytest_style_suite(impl, passing_test) is True
    assert run_pytest_style_suite(impl, failing_test) is False

    engine = AdversarialVerificationEngine(run_mutations=False)
    contract = ScientificContract(name="f", family="nan_swallowing", nan_policy="valid_count_mean")
    verdict = engine.audit("nan_sound", impl, passing_test, "f", contract)
    assert verdict.sciverify_passed
    assert verdict.total_mutants == 0
    assert verdict.mutation_kill_ratio == 1.0


def test_cli_prove_fp64_audit_and_benchmark_subcommands(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli_main(["prove-fp64", "--min-power", "53"]) == 0
    out_fp = json.loads(capsys.readouterr().out)
    assert out_fp["status"] == "sat"

    sound_var = (
        "import numpy as np\n"
        "def sample_var(x):\n"
        "    a = np.asarray(x, dtype=float)\n"
        "    return float(np.var(a, ddof=1))\n"
    )
    sound_test = "def test_v():\n    assert np.isclose(sample_var([1e9, 1e9+1, 1e9+2]), 1.0)\n"

    with tempfile.TemporaryDirectory() as td:
        ip = Path(td) / "sound.py"
        tp = Path(td) / "test_sound.py"
        ip.write_text(sound_var, encoding="utf-8")
        tp.write_text(sound_test, encoding="utf-8")
        assert cli_main(["audit", str(ip), str(tp), "--fn", "sample_var", "--family", "ieee754_cancellation"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["sciverify_passed"] is True

        bench_out = Path(td) / "bench_results"
        assert cli_main(["benchmark", "--per-family", "6", "--out-dir", str(bench_out)]) == 0
        headline = json.loads(capsys.readouterr().out)
        assert headline["sciverify_false_positive_rate_pct"] == 0.0
        assert (bench_out / "benchmark_summary.json").exists()


def test_quickstart_example_script_runs_cleanly() -> None:
    import os

    repo_root = Path(__file__).resolve().parent.parent
    env = dict(os.environ)
    env["PYTHONPATH"] = str(repo_root)
    proc = subprocess.run(
        [sys.executable, str(repo_root / "examples" / "quickstart_audit.py")],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    assert data["shifted_variance"]["naive_pytest_passed"] is True
    assert data["shifted_variance"]["sciverify_passed"] is False
    assert data["broadcast_row_norm"]["sciverify_passed"] is False
    assert data["decimal_shadow_quadratic"]["unstable_passed"] is False
    assert data["decimal_shadow_quadratic"]["stable_passed"] is True
