# API and CLI Reference

## Command-Line Interface (`sciverify` / `python -m sciverify`)

### `sciverify prove-fp64`

Runs the Z3 `QF_FP` satisfiability check searching for an IEEE-754 binary64 floating-point value $d \ge 2^{\text{min\_power}}$ satisfying $\mathrm{fl}(d + 1.0) = d$ under round-to-nearest-even (`RNE`).

```bash
sciverify prove-fp64 --min-power 53
```

Returns exit code `0` and prints a JSON object containing `status`, `smt_theory`, `theorem`, and `witness_d`.

### `sciverify audit`

Audits an implementation file and unit test file against a scientific defect family.

```bash
sciverify audit path/to/impl.py path/to/test_impl.py \
  --fn target_function \
  --family ieee754_cancellation
```

- `--fn`: Entry function name inside `impl_file`.
- `--family`: One of `ieee754_cancellation`, `broadcast_shape`, `cv_leakage`, `conservation_units`, `prng_parallel`, `nan_swallowing`.
- **Exit codes:** `0` if `sciverify_passed` is `true`; `1` if a contract violation witness is discovered.

### `sciverify benchmark`

Runs the deterministic synthetic adversarial benchmark and writes `benchmark_summary.json`, `family_breakdown.csv`, and `sample_witnesses.json`.

```bash
sciverify benchmark --per-family 900 --out-dir benchmark/results
```

## Python API (`import sciverify`)

### Core Dataclasses (`sciverify.contracts`)

- **`ScientificContract`**: Frozen dataclass declaring `name`, `family`, `description`, `shift_invariant_mode` (`"unchanged"`, `"equivariant"`, `"small_arg_limit"`, `"quadratic_product"`), `scale_degree`, `expected_shape_kind` (`"vector_N"`, `"matrix_ND"`, `"scalar_pair_N"`), `conserved_quantity` (`"total_sum"`, `"probability_simplex"`, `"dimensional_homogeneity"`), `causal_isolation`, `parallel_independent`, `nan_policy` (`"valid_count_mean"`, `"valid_count_var"`, `"propagate_nan_mask"`), `rtol`, `atol`, `params`, and optional `reference_oracle`.
- **`WitnessReport`**: Concrete verification outcome with `passed`, `defect_code`, `defect_summary`, `smt_theory`, `z3_formula`, `witness_description`, `observed_value`, `expected_invariant`, and `numeric_discrepancy`.
- **`AuditVerdict`**: Full four-layer report combining `naive_pytest_passed`, `sciverify_passed`, `tautology_flags`, `mutation_kill_ratio`, `surviving_mutants`, `total_mutants`, `witness`, and `wall_time_ms`.

### Verification Engine (`sciverify.engine`)

- **`audit_scientific_pair(case_id, impl_source, test_source, entry_fn_name, contract, seed_offset=0, run_mutations=True) -> AuditVerdict`**: Executes all four layers end-to-end.
- **`AdversarialVerificationEngine(run_mutations=True)`**: Stateful wrapper exposing `.audit(...)` for batch and CI pipelines.

### Individual Layer Functions

- **`analyze_test_tautology(impl_source, test_source) -> list[TautologyFinding]`** (`sciverify.ast_tautology`): Static AST audit returning findings with codes `TAUT-MIRROR`, `TAUT-LOOSE-TOL`, `TAUT-SMOKE`, `TAUT-TOY-DOMAIN`, `TAUT-NO-NAN-INPUT`, `TAUT-SEED-LOCK`, or `TAUT-SYNTAX`.
- **`synthesize_z3_witness(contract, seed_offset=0) -> Z3Witness`** (`sciverify.z3_synthesizer`): Synthesizes a minimal deterministic input dictionary for the declared contract.
- **`prove_ieee754_float64_absorption_bitblast(min_power=53) -> dict`** (`sciverify.z3_synthesizer`): Runs Z3 `QF_FP` satisfiability search for binary64 absorption.
- **`generate_scientific_mutants(impl_source, max_mutants=6) -> list[MutantSpec]`** (`sciverify.scientific_mutator`): Produces up to `max_mutants` domain-semantic AST mutants.
- **`verify_contract_with_witness(fn, contract, witness, impl_source=None, entry_name=None) -> WitnessReport`** (`sciverify.metamorphic_runner`): Executes `fn` against the synthesized witness and verifies contract invariants.
- **`compile_decimal_shadow(impl_source, entry_name) -> Callable | None`** and **`audit_componentwise_cancellation(fp64_fn, impl_source, entry_name, candidate_tuples, rel_err_threshold=1e-3, max_well_conditioned_kappa=1e4) -> dict`** (`sciverify.decimal_shadow`): AST-lifts pure-Python algebraic code into 80-digit `Decimal` arithmetic with component-wise condition-number filtering.
