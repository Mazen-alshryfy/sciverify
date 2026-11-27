# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `0.3.x` (current) | Yes |
| `< 0.3.0` | No |

## Architecture & Threat Model

`SciVerify` is an offline, deterministic verification engine for scientific Python (`numpy`, `z3-solver`). It opens **zero network sockets**, makes **zero external API or LLM calls**, and processes all ASTs and numerical contracts strictly locally.

Because `SciVerify` imports and executes candidate scientific Python callables to evaluate numerical invariants, always run `sciverify` on untrusted third-party code inside an isolated virtual environment or container.

## Reporting a Vulnerability

Please report security vulnerabilities **privately** rather than opening a public issue:

1. **Preferred (Private & Encrypted):** Use GitHub Private Vulnerability Reporting via the **Security -> Advisories -> Report a vulnerability** button on this repository (`https://github.com/shady-ismail/sciverify/security/advisories/new`).
2. **Direct Maintainer Email:** `shadyfinancial@gmail.com` (Maintainer: Shady Ismail, ORCID `0009-0005-3920-2333`).

### Response Timeline & Safe Harbor

- **Acknowledgement:** Within **48 hours** of receipt.
- **Triage & Fix Target:** Critical/High issues targeted within **7–14 days**; coordinated disclosure with credit to the reporter upon patch release.
- **Safe Harbor:** Good-faith security research conducted in accordance with this policy will not face legal action from the project maintainer.
