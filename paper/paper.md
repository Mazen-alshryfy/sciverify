---
title: 'SciVerify: Contract-Based, SMT-Assisted, and Mutation Testing for Scientific Python'
tags:
  - Python
  - scientific computing
  - software testing
  - SMT solving
  - metamorphic testing
  - mutation testing
  - floating-point arithmetic
authors:
  - given-names: Shady Fouad Saber
    surname: Ismail
    orcid: 0009-0005-3920-2333
    corresponding: true
    affiliation: 1
affiliations:
  - name: Independent Researcher
    index: 1
date: 01 December 2026
bibliography: paper.bib
---

# Summary

In scientific Python workflows, numerical routines and their unit tests are often developed together, whether manually or with code-generation assistants. When a routine and its tests share the same simplifying assumptions, subtle defects frequently pass undetected: tests succeed on small, well-conditioned inputs while silently failing under realistic floating-point scales, non-square array shapes, missing values, or cross-validation splits.

`SciVerify` is a Python package for checking scientific code against declared mathematical and physical contracts alongside its existing test suite. The package operates locally without external network access and combines four checks: static abstract syntax tree (AST) tautology auditing, Z3 satisfiability modulo theories (SMT) counterexample synthesis, domain-specific scientific AST mutation testing, and metamorphic execution paired with an 80-digit `decimal.Decimal` differential shadow filtered by finite-difference condition numbers. It emits structured JSON summaries, concrete failing inputs, and reproduction steps through both a Python API and a command-line interface.

# Statement of need

Silent numerical and statistical bugs pose a distinct hazard in computational science because defective routines rarely raise runtime exceptions. Common failure classes include catastrophic IEEE-754 cancellation in one-pass variance estimators [@Goldberg1991; @Chan1983; @IEEE754_2019]; wrong-axis division in NumPy when `keepdims=True` is omitted on square test matrices or unintended $(N, N)$ outer-product broadcasting when combining $(N, 1)$ and $(N,)$ arrays [@Harris2020]; denominator dilution from replacing `NaN` entries with zeros via `nan_to_num`; preprocessing that leaks validation-fold statistics across cross-validation splits; and parallel Monte Carlo workers initialized with correlated pseudorandom seeds.

Generated code and generated tests can be mutually consistent without satisfying the underlying mathematical specification. A test suite can mirror the exact buggy formula of the implementation, check only output shapes or loose tolerances, or exercise only unit-scale inputs free of `NaN` values and scale separation. Under these conditions, continuous integration (CI) pipelines report green builds even when core numerical invariants fail [@Higham2002].

`SciVerify` targets computational scientists, research software engineers, and scientific Python maintainers who need deterministic local CI checks that surface crash-free numerical and methodological defects without heavyweight formal-proof annotations or external services.

# State of the field

Several established tools address adjacent aspects of Python and numerical testing, motivating a dedicated package built around explicit scientific contracts rather than extending a single upstream tool beyond its design scope.

Property-based testing frameworks such as Hypothesis [@MacIver2019] generate and shrink randomized inputs against user-written properties. Hypothesis is effective once strong invariants are supplied, but it does not inspect whether an existing test suite is tautological, nor does it solve SMT parameter constraints for IEEE-754 mantissa-absorption regimes or apply condition-number-filtered high-precision differential oracles. Symbolic execution and design-by-contract packages such as CrossHair [@CrossHair] and Deal [@Deal] enforce runtime contracts or translate pure-Python control flow to SMT constraints, but they are not structured around vectorized NumPy broadcasting regressions, fold-level causal isolation, or parallel PRNG correlation checks.

General-purpose mutation frameworks such as Mutmut [@Mutmut] and Cosmic Ray [@CosmicRay] assess test strength through syntactic edits [@Jia2011], whereas `SciVerify` supplies eleven domain-semantic scientific mutators tailored to numerical blind spots (for example stripping `keepdims=True`, flipping Bessel's correction `ddof`, transposing reduction axes, shifting slice bounds by one step, perturbing conservation factors, or altering `nan_to_num` fill constants). `SciVerify` uses the Z3 SMT solver [@DeMoura2008] strictly as an internal solver dependency rather than competing with it. Numerical synthesis tools such as Herbie [@Panchekha2015] automatically rewrite scalar floating-point expressions for accuracy; `SciVerify` is complementary because it detects when existing Python implementations and their tests conceal instability or contract violations. Coverage-guided fuzzers primarily seek crashes and memory errors, whereas `SciVerify` targets crash-free scientific logic defects through metamorphic relations [@Chen2018].

# Software design

`SciVerify` is packaged for Python `>= 3.10` with only two runtime dependencies (`numpy` and `z3-solver`). Its workflow centers on an explicit `ScientificContract` dataclass and four verification layers (\autoref{fig:architecture}).

![Four-layer deterministic verification architecture of SciVerify. Candidate implementations, test suites, and declarative contracts pass through AST tautology auditing, Z3 SMT witness synthesis, domain-specific mutation testing, and metamorphic/high-precision differential execution to yield structured JSON verdicts and concrete counterexamples.\label{fig:architecture}](architecture.png)

1. **Layer 1 — Static AST tautology audit (`ast_tautology.py`):** `_NormalizedExprHasher` performs alpha-normalized AST structural matching (abstracting local variable names) to flag test oracles that duplicate non-trivial implementation expressions (`TAUT-MIRROR`). Additional static passes flag permissive tolerances (`rtol` or `atol >= 1e-2`), shape-only smoke assertions (`TAUT-SMOKE`), numeric test literals confined to `[1e-5, 1e4]`, missing `NaN` inputs when code calls missing-data APIs, and stochastic tests lacking cross-stream dispersion or correlation checks. Because structural matching cannot detect semantically equivalent re-implementations written with different control flow, Layer 1 acts as an early diagnostic rather than a standalone soundness gate.
2. **Layer 2 — Z3 SMT witness synthesis (`z3_synthesizer.py`):** Given a `ScientificContract` across six defect families (`ieee754_cancellation`, `broadcast_shape`, `cv_leakage`, `conservation_units`, `prng_parallel`, and `nan_swallowing`), Z3 solves bounded linear-integer (`QF_LIA`) parameter constraints to construct deterministic adversarial inputs—for instance selecting a shift exponent $k \in [28, 33]$ with $2k \ge 56$ so $(2^k + x_i)^2$ exceeds the 53-bit binary64 significand [@Welford1962; @Chan1983]. The module also provides a standalone `QF_FP` satisfiability check (`prove-fp64`) that returns a concrete IEEE-754 binary64 witness $d$ satisfying $\mathrm{fl}(d + 1.0) = d$ under round-to-nearest-even; this yields a checkable satisfying model rather than a formal proof certificate.
3. **Layer 3 — Scientific AST mutation (`scientific_mutator.py`):** Eleven domain-semantic AST mutators perturb candidate implementations and re-execute the candidate test suite to measure exact mutation kill ratios and surviving mutants.
4. **Layer 4 — Metamorphic execution and 80-digit Decimal shadow (`metamorphic_runner.py`, `decimal_shadow.py`):** Candidate callables are evaluated on synthesized witnesses for shift invariance, equivariance, shape semantics, conservation laws, causal fold perturbation, parallel PRNG stream correlation, and missing-data masks. For pure-Python algebraic routines, `decimal_shadow.py` AST-lifts float literals and `sqrt` calls into 80-digit `decimal.Decimal` arithmetic (`prec = 80`) and estimates each output component's local relative condition number via central differences ($h_{\mathrm{rel}} = 10^{-25}$, skipping exact zeros below $10^{-200}$):
$$\kappa_i(x) = \sum_j \left| \frac{\max(|x_j|, 1) \cdot \partial_j f_i(x)}{y_{\mathrm{true}, i}} \right|.$$
Algorithmic cancellation is reported only when $\kappa_i(x) \le 10^4$ and $\mathrm{RelErr}_i / \max(1, \kappa_i(x)) > 10^{-3}$, preventing false alarms on inherently ill-conditioned problems.

Two deliberate architectural trade-offs define current scope boundaries. First, AST lifting to `Decimal` supports pure-Python algebraic code and avoids compiled C/Fortran extension complexity; compiled BLAS/LAPACK internals, opaque NumPy ufuncs, and non-smooth functions where finite-difference conditioning degrades are explicitly skipped or marked unsupported. Second, auditing arbitrary callables without explicit contracts relies on heuristic invariance checks that misclassify location-dependent or positive-domain estimators; declaring a `ScientificContract` eliminates this ambiguity while keeping per-function audits under one millisecond.

# Research impact statement

`SciVerify` provides deterministic, locally reproducible benchmarks (Python 3.12, offline, pinned with SHA-256 checksums) together with the archived companion regression corpus `SciVerify-Benchmarks` (DOI `10.5281/zenodo.24563658`) [@Ismail2026Benchmarks]:

| Evaluation suite | Scope | Baseline / Naive | SciVerify result | Artifact SHA-256 prefix |
| --- | --- | --- | --- | --- |
| Synthetic torture benchmark | 5,400 buggy + 600 sound controls (6 families) | 16.8% caught (83.2% false green) | 100.0% caught, 0 false positives (503.9 cases/s) | `316bb5be...` |
| Track A: Historical regressions | 18 bugs across SciPy, Astropy, lifelines, xarray, PyOD, statsmodels, emcee | 1/18 caught (5.6%) | 14/18 caught (77.8%); 4/18 missed | `c3ca7195...` |
| Track B: Unmodified wild libraries | 160 callables across 7 libraries (55 single-array supported) | Uncalibrated heuristic: 7/55 FP (12.73%) | Contract-declared: 1/55 FP (1.82%), 0.41 ms median | `c3ca7195...` |

Track A reproduces 18 historical regressions from SciPy [@Virtanen2020], Astropy [@Astropy2022], lifelines [@DavidsonPilon2019], xarray [@Hoyer2017], PyOD [@Zhao2019], statsmodels [@Seabold2010], and emcee [@ForemanMackey2013]. `SciVerify` detects 14 of 18 cases versus 1 of 18 for typical unit tests. Four regressions are missed in `v0.3.1` because current contract families do not yet model special-function asymptotic branches (`betainc`), discrete survival tie-breaking conventions, locale-dependent FITS header parsing, or 32-bit integer index overflow in sparse CSR matrices; these four misses represent concrete targets for subsequent contract releases. In Track B, auditing 160 unmodified callables across the same seven libraries explicitly skips 105 multi-argument, stateful, or domain-restricted callables (`65.6%`) and reduces false positives on the 55 supported callables from `12.73%` (uncalibrated heuristic) to `1.82%` (`1/55`) under declared contracts at `0.41 ms` median (`3.26 ms` p95) latency.

The repository implements community standards for MIT licensing, FSFE REUSE 3.3 SPDX metadata, `CITATION.cff` metadata, automated CI and historical regression checks, OpenSSF Best Practices Passing certification (`#17191`), OpenSSF Scorecard verification (`8.0/10`), and persistent archiving on Zenodo and Software Heritage.

# AI usage disclosure

Generative AI coding and review assistants—specifically Google Gemini (via Antigravity IDE, 2026) along with multi-model automated peer-critique checks (OpenAI GPT-4o / GPT-4.1, DeepSeek-V4-Pro, Mistral-Large-3, and xAI Grok-4.20)—were used during development for unit-test scaffolding, documentation drafting, CI supply-chain workflow hardening, and editorial copy-editing and red-team review of this manuscript. No generative AI model was used to synthesize or alter empirical benchmark outputs; all reported metrics were produced locally by deterministic Python 3.12 execution. The author conceived the verification problem, designed the four-layer architecture, scientific contract schema, Z3 constraints, condition-number-filtered Decimal shadow, and empirical benchmarks, and independently reviewed, executed, and verified all source code, tests, benchmark artifacts, and bibliographic references.

# References
