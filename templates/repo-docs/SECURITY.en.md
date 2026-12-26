# Security Spec (`docs/SECURITY.md`)

> Copy to `docs/SECURITY.md`. Replace every `[TBD]` with enforceable boundaries. Keep this file decision-dense (20-50 lines).

## 1. Protected Assets & Trust Boundaries
- **High-value assets**: `[TBD: user data, credentials, signing keys, state stores]`
- **Untrusted inputs**: `[TBD: network payloads, user files, CLI flags, external tool outputs]`
- **Trust boundary crossings**: `[TBD: where input is validated, sanitized, or sandboxed]`

## 2. AuthN, AuthZ & Isolation
- **Identity source**: `[TBD: session/token/OS credential mechanism]`
- **Authorization enforcement**: `[TBD: single choke point where permissions are checked]`
- **Tenant / process isolation**: `[TBD: sandbox, filesystem scope, or multi-tenant boundary]`

## 3. Secrets, Privacy & Data Handling
- **Secret storage & injection**: `[TBD: env vars, OS keychain, secret manager; never in git]`
- **Logging & telemetry redaction**: `[TBD: fields stripped from logs, errors, screenshots]`
- **Data retention & deletion**: `[TBD: retention window and user-triggered deletion path]`

## 4. Supply Chain & Release Guardrails
- **Dependency policy**: `[TBD: lockfile requirement, audit command, allowed registries]`
- **Protected paths & branches**: `[TBD: files/branches requiring explicit owner approval]`
- **Automated security gates**: `[TBD: secret scan, privacy gate, SAST/lint command]`

## 5. Security Review Tiers (L2/L3) & Incident Response
- **L2 security-adjacent routing (by author path)**: Flagship-authored routine auth, sensitive-data flows, or strict external contracts run `FP` (escalate `FP -> FPF` on P0/P1 security disputes); Primary-authored non-visual security-adjacent changes run `PF` (or `PP` sprint sweep escalating `PP -> PPF` on P0/P1 blockers).
- **Mandatory L3 review triggers**: `[TBD: core permission boundaries, sandbox isolation, crypto/protocol security models, migrations, or release paths]` — Flagship-authored (`F`) code runs `FPF`; Primary-authored (`P`) code runs `PPF`; major security designs run `PF` (escalate to `PFP` only on substantive disagreement).
- **Incident / rollback path**: `[TBD: contact, key rotation command, or rollback procedure]`
