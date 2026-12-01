<!--
SPDX-FileCopyrightText: 2026 Shady Ismail
SPDX-License-Identifier: MIT
-->

# Architecture, Security Assurance Case & Roadmap — `sciverify`

## 1. Architecture Overview
`sciverify` combines five orthogonal verification engines orchestrated by `AdversarialVerificationEngine` (`sciverify/engine.py`):

- `sciverify/ast_tautology.py`: Static AST inspection detecting tautological assertions, silenced exceptions, and weak tolerance checks in scientific test suites.
- `sciverify/scientific_mutator.py`: Domain-specific AST mutation operators targeting numerical tolerances, sign inversions, normalization constants, and axis swaps.
- `sciverify/z3_synthesizer.py`: SMT-backed boundary and counterexample synthesis using `z3-solver` over `ScientificContract` (`sciverify/contracts.py`) invariants.
- `sciverify/decimal_shadow.py`: High-precision `decimal.Decimal` AST shadow execution (`compile_decimal_shadow`, `audit_componentwise_cancellation`) detecting catastrophic cancellation and IEEE-754 precision loss.
- `sciverify/metamorphic_runner.py`: Automated metamorphic relation checking (scaling, permutation, shift, and unit invariance).
- `sciverify/cli.py`: Reproducible command-line entrypoint for local and CI execution.

## 2. Security Design & Threat Model (Assurance Case)
| Security Property | Enforcement Mechanism | Verification Evidence |
| :--- | :--- | :--- |
| Explicit code-execution trust boundary | `sciverify` audits local user-supplied scientific Python modules; untrusted third-party code MUST be evaluated inside an isolated container/VM | `sciverify/engine.py`, `SECURITY.md` |
| Static & fuzzing assurance | Automated `CodeQL`, `ClusterFuzzLite` (`fuzz_sciverify.py`), `OpenSSF Scorecard` (`8.0/10`) | `.github/workflows/{codeql,cflite_batch,scorecard}.yml` |
| Reproducible test & coverage bar | 37 automated tests achieving `94.2%` statement coverage plus 18 historical scientific regression benchmarks | `tests/`, `benchmark/`, `.github/workflows/ci.yml` |
| Hash-pinned CI dependencies | CI installs strictly from `--require-hashes` pinned manifests | `.github/requirements-ci.txt`, `.github/requirements-build.txt` |
| Supply-chain provenance | Keyless Sigstore Cosign bundles + SLSA Build L3 `.intoto.jsonl` + `scripts/verify-release.sh` | `.github/workflows/sign-release.yml` |
| License & archival compliance | `FSFE REUSE 3.3` (`MIT`), Zenodo DOI `10.5281/zenodo.24563654`, Codeberg mirror, Software Heritage SWHID | `REUSE.toml`, `.zenodo.json`, `CITATION.cff` |

## 3. Coding Standards & Testing Policy
- Every code change must pass `pytest` across all unit, Decimal shadow, and 18 historical regression tests without reducing statement coverage below `80%` (current baseline `94.2%`).
- Every new file must comply with `FSFE REUSE 3.3` (`MIT` license metadata).

## 4. Roadmap
- **v0.3.x (Current):** Five-layer verification engine, 18 historical regression benchmark suite, JOSS manuscript draft (`paper/paper.md`), OpenSSF Best Practices Passing (`#17191`), Scorecard `8.0/10`.
- **v0.4.x (Next):** Onboard first independent Cryptographic Custodian (`CUSTODIAN.md`), expand domain mutators and Decimal shadow transcendental coverage via `good-first-issue`, prepare ACM Artifact Evaluation v2.1 reproducible container/Nix bundle.
- **v1.0.0 (`2027-05+`):** Open-history JOSS (`pyOpenSci -> JOSS`) peer-reviewed release and multi-maintainer governance (`bus_factor >= 2`) toward OpenSSF Silver/Gold.
