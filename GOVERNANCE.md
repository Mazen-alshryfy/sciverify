<!--
SPDX-FileCopyrightText: 2026 Shady Ismail
SPDX-License-Identifier: MIT
-->

# Governance — `sciverify`

## 1. Scientific Open-Source Stewardship
`sciverify` is an MIT-licensed, independent scientific-software verification toolkit maintained by Shady Ismail (`@shady-ismail`). Current active maintainer bus factor is **`1`**. This document defines transparent decision rules, scientific attribution, and an ethical path toward **`>= 2` independent maintainers**.

## 2. Decision-Making & Reproducibility Standards
- All changes merge via Pull Request after passing automated CI (`pytest`, historical regression benchmarks, `CodeQL`, `ClusterFuzzLite`, and `FSFE REUSE 3.3`).
- Breaking changes to `ScientificContract` APIs or CLI exit codes require a public GitHub Issue RFC open for at least 7 days and a SemVer bump in [CHANGELOG.md](CHANGELOG.md).
- Every release publishes a deterministic source tarball, `SHA256SUMS.signed.txt`, keyless **Sigstore Cosign** bundles (`.sigstore.json`), and **SLSA Build Level 3** provenance (`.intoto.jsonl`), mirrored to Codeberg and archived on **CERN Zenodo** (`DOI: 10.5281/zenodo.24563654`) and **UNESCO Software Heritage**.

## 3. Earned Maintainer Ladder (`bus_factor = 1 -> >= 2`)
1. **Contributor:** Opens reproducible bug reports, benchmark regressions, or DCO-signed PRs (`git commit -s`, per `https://developercertificate.org/`).
2. **Cryptographic Custodian (`CUSTODIAN.md`):** Independent peer running `scripts/verify-release.sh` on release tags (~30 min/release, zero repository write permissions).
3. **Co-Maintainer:** Earned through sustained public contribution:
   - At least **5 non-trivial merged Pull Requests** across at least **90 calendar days**, AND
   - Constructive public reviews on at least **3 issues or PRs**, AND
   - Independent status (distinct person, zero duplicate accounts).
   - Substantive scientific contributors are eligible for co-authorship on future `CITATION.cff` releases and peer-reviewed publications (e.g., JOSS / CODECHECK artifacts) following CRediT contributor-role standards.

## 4. Bus-Factor Continuity & Archival Succession
- **Planned Absence (`> 14 days`):** Notice posted in the repository issue tracker.
- **Unplanned Unavailability (`> 30 days`):** Once `>= 2` active maintainers exist, remaining maintainers assume release and security triage authority by majority vote. While `bus_factor = 1`, the MIT license, full **Codeberg EU mirror**, **CERN Zenodo DOI**, and **UNESCO Software Heritage SWHID** guarantee permanent, permissionless scientific continuity and forking.
- **Automated Bot Exemption:** `dependabot[bot]` and `renovate[bot]` commits are exempt from human `Signed-off-by` trailers.

## 5. Security & Conduct
- Security disclosures follow [SECURITY.md](SECURITY.md).
- Community interactions follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

> **OpenSSF Best Practices Disclosure:** Current badge level is **Passing** (`#17191`, `bus_factor = 1`). This project does **not** claim OpenSSF Silver or Gold certification until all Silver criteria—including `>= 2` independent maintainers—are formally verified.
