# SciVerify Documentation

`SciVerify` is an offline, deterministic Python package (`>= 3.10`) for testing scientific Python implementations and unit test suites against declarative mathematical and physical contracts (`ScientificContract`).

## Installation

Install in editable mode from source (Python `3.10–3.13`, runtime dependencies `numpy>=1.24` and `z3-solver>=4.12`):

```bash
git clone https://github.com/shady-ismail/sciverify.git
cd sciverify
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

To also run the real-world historical and wild-library benchmarks (SciPy, Astropy, lifelines, xarray, PyOD, statsmodels, emcee):

```bash
pip install -e ".[dev,benchmark]"
```

## Four-Layer Verification Architecture

1. **Layer 1 — Static AST Tautology Audit (`sciverify.ast_tautology`):** Alpha-normalized AST structural matching flags test oracles that mirror implementation expressions (`TAUT-MIRROR`), permissive tolerances (`rtol`/`atol >= 1e-2`), shape-only smoke assertions (`TAUT-SMOKE`), toy numerical ranges (`[1e-5, 1e4]`), missing `NaN` inputs, and locked PRNG seeds.
2. **Layer 2 — Z3 SMT Witness Synthesis (`sciverify.z3_synthesizer`):** Uses Z3 bounded `QF_LIA` constraints to deterministically construct minimal failing inputs across six defect families, plus a `QF_FP` IEEE-754 binary64 absorption satisfiability witness (`prove-fp64`).
3. **Layer 3 — Scientific AST Mutator (`sciverify.scientific_mutator`):** Applies 11 domain-semantic scientific mutation operators (`keepdims`, `axis`, `ddof`, slice off-by-one, sign inversion, dimensional exponent, conservation drift, denominator bias, Monte Carlo dispersion/drift, NaN imputation shift) to measure candidate test sensitivity.
4. **Layer 4 — Metamorphic & 80-Digit Decimal Shadow (`sciverify.metamorphic_runner`, `sciverify.decimal_shadow`):** Evaluates candidate callables against Z3 witnesses and contract invariants, pairing pure-Python algebraic checks with an 80-digit `decimal.Decimal` shadow filtered by central-difference component-wise condition numbers.

## Supported Defect Families

| Family key | Target defect class | Primary invariants checked |
| --- | --- | --- |
| `ieee754_cancellation` | Catastrophic cancellation, `exp()` overflow, small-angle loss | Location-shift invariance, log-sum-exp equivariance, small-argument limits, 80-digit Decimal shadow |
| `broadcast_shape` | Missing `keepdims=True`, `(N,1)-(N,)` outer broadcasting | Matrix shape preservation, row normalization, elementwise MSE rank check |
| `cv_leakage` | Train/validation preprocessing leakage, rolling lookahead | Causal perturbation invariance on training outputs when held-out inputs change |
| `conservation_units` | Non-conserving time steppers, dimensional inhomogeneity | Multi-step total sum conservation, Buckingham-Pi scale homogeneity |
| `prng_parallel` | Identical/correlated worker PRNG seeds in parallel Monte Carlo | Cross-worker Pearson correlation bound (`|r| < 0.28`) |
| `nan_swallowing` | `nan_to_num` denominator dilution, silent NaN propagation errors | Valid-count mean/variance equivalence against clean reference subsets |

## Scope Boundaries and Known Limitations

- **Compiled extensions:** `decimal_shadow.py` AST-lifts pure-Python algebraic code (`float` literals and `math`/`np.sqrt`). Compiled C/Fortran internals (BLAS/LAPACK) and opaque ufuncs are skipped rather than lifted.
- **Non-smooth functions:** Finite-difference condition-number estimation is heuristic and can lose accuracy near discontinuities or exact zeros (outputs below `1e-200` are skipped).
- **Structural tautology matching:** `ast_tautology.py` detects syntactically isomorphic expressions up to identifier renaming; refactored semantically equivalent oracles are handled dynamically by Layers 2–4.
- **Explicit contracts:** Auditing arbitrary wild functions without a declared `ScientificContract` triggers heuristic false positives on location-dependent or positive-domain estimators (12.73% uncalibrated vs. 1.82% with declared contracts in Track B).

## Further Documentation

- [API & CLI Reference](api.md)
- [Worked Examples](examples.md)
- [Contributing Guide](../CONTRIBUTING.md)
- [Code of Conduct](../CODE_OF_CONDUCT.md)
- [Security Policy](../SECURITY.md)
- [Changelog](../CHANGELOG.md)
