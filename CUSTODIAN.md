<!--
SPDX-FileCopyrightText: 2026 Shady Ismail
SPDX-License-Identifier: MIT
-->

# Cryptographic Custodian Protocol — `sciverify`

A **Cryptographic Custodian** is an independent researcher or engineer who verifies each tagged `sciverify` release (`vX.Y.Z`) in a clean-room environment (~15–30 min/release) without requiring merge rights or repository administration access.

## Clean-Room Verification Command
```bash
git clone https://github.com/shady-ismail/sciverify.git
cd sciverify
./scripts/verify-release.sh v0.3.1
```

To also produce a detached OpenPGP attestation with your own key:
```bash
./scripts/verify-release.sh v0.3.1 --sign YOUR_GPG_KEY_ID
```

## What Is Verified
1. Git tag resolution (`refs/tags/<TAG>`) and tag signature status.
2. Exact SHA-256 parity between `<TAG>-source.tar.gz` and published `SHA256SUMS.signed.txt`.
3. File-by-file SHA-256 manifest equality between `git archive` of `<TAG>` and the extracted release tarball (immune to gzip header differences).
4. SLSA Build Level 3 `.intoto.jsonl` DSSE provenance subject digest match.
5. Sigstore Cosign `.sigstore.json` keyless signature verification against GitHub Actions OIDC identity (`sign-release.yml`).

## Submitting Your Verification Receipt
Post the generated `<TAG>-custodian-attestation.txt` and `<TAG>-custodian-attestation.txt.asc` on the release issue/discussion or via Pull Request.

## Offline & Strict Cryptographic Flags
- **Air-gapped verification:** Pre-download release artifacts into a directory and pass `--local-dir /path/to/assets` (disables all `curl` network access). Note: online `cosign` Rekor transparency verification requires network access unless verifying against an offline TUF root.
- **Strict enforcement:** Pass `--require-cosign` and/or `--require-slsa-verifier` (with `slsa-verifier` installed) to require full cryptographic SLSA Build L3 + Sigstore verification rather than DSSE payload subject inspection alone.
