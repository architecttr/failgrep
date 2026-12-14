# Security Policy

## Scope

failgrep processes logs **locally**. It makes no network calls and sends no telemetry. The main security-relevant risks are:

- A crafted log causing catastrophic regex backtracking (ReDoS) or excessive memory use.
- Sensitive data remaining in distilled output (failgrep extracts, it does not anonymize — review output before sharing).

## Reporting a vulnerability

Please **do not** open a public issue. Use GitHub's [private vulnerability reporting](https://github.com/architecttr/failgrep/security/advisories/new) on this repository. We aim to acknowledge reports within 7 days.

## Supported versions

Only the latest released minor version receives fixes while the project is pre-1.0.
