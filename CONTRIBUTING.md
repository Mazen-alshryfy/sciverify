# Contributing to SciVerify

Thank you for your interest in improving deterministic verification for scientific Python!

## Ways to Contribute

- **Historical Bug Cases:** Report or submit reproducible numerical/statistical regression cases (with pinned package versions and failing vs. passing references) to `sciverify` or `https://github.com/shady-ismail/sciverify-benchmarks`.
- **Scientific Contracts & Mutators:** Propose new declarative `ScientificContract` invariants or domain-specific AST mutation operators.
- **Bug Reports & Feature Requests:** Open an issue on `https://github.com/shady-ismail/sciverify/issues` with Python version, OS, and a minimal reproducer.

## Local Development Setup

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e . pytest numpy z3-solver scipy pandas astropy lifelines emcee pyod
pytest -q
python -m benchmark.real_world_historical_eval
```

## Pull Request Guidelines

1. Keep `SciVerify` strictly **deterministic, offline, and zero-server** (no external network or LLM API dependencies).
2. Add unit tests covering every new verifier check, mutator, or bug fix; ensure `pytest -q` passes cleanly on Python `3.11–3.13`.
3. Follow clean PEP 8 formatting and type annotations where practical.
4. All contributions are accepted under the repository's **MIT License** (`LICENSE`).

## Security Reports

Please do **not** report security vulnerabilities in public issues or pull requests. See `SECURITY.md` for private reporting instructions.

## Developer Certificate of Origin (DCO)

All human-authored commits must include a `Signed-off-by` trailer (`git commit -s`) certifying compliance with the **Developer Certificate of Origin v1.1** (`https://developercertificate.org/`). Automated dependency bots (`dependabot[bot]`, `renovate[bot]`) are exempt.

## Governance, Attribution & Verification References

- Governance, Maintainer Ladder & Co-Authorship Policy: [GOVERNANCE.md](GOVERNANCE.md) · [MAINTAINERS.md](MAINTAINERS.md)
- Independent Release Verification: [CUSTODIAN.md](CUSTODIAN.md)
- Architecture, Security Assurance & Roadmap: [docs/ARCHITECTURE_AND_SECURITY_ASSURANCE.md](docs/ARCHITECTURE_AND_SECURITY_ASSURANCE.md)
