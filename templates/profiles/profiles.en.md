# Scenario Profiles for Amp Repo Setup

[English](profiles.en.md) | [简体中文](profiles.zh-CN.md)

Use this guide to combine the repository spec trio (`docs/PRODUCT.md`, `docs/DESIGN.md`, `docs/SECURITY.md`), the L0-L3 review tiers, verification loops, and Shift-Left gates for your repository type.

## Quick Comparison

| Dimension | 1. Desktop / UI App | 2. Core Engine / Protocol / Sync Service | 3. Infra / MCP / CLI Tooling |
| --- | --- | --- | --- |
| **Highest-leverage spec** | `PRODUCT.md` (UX invariants) + `DESIGN.md` (state ownership) | `DESIGN.md` (data model, protocol, concurrency) + `SECURITY.md` | `SECURITY.md` (blast radius, secrets) + `PRODUCT.md` (CLI/tool contract) |
| **Default feature review** | **L2** (`<primary-reasoning-model>` fresh-eyes + local browser check) | **L2** for module work; **L3** (`<flagship-review-model>`) for protocol/sync/migrations | **L1** for isolated commands; **L2** for tool schemas; **L3** for auth/deploy/prod paths |
| **Primary verification loop** | Local dev server in review orb + real browser interaction (`agent-browser`) | Deterministic unit + property/conformance + replay/migration tests | Flag/schema contract tests + disposable sandbox integration + privacy/secret scan |
| **Top Shift-Left targets** | `.amp/services.yaml`, visual/DOM assertions, colocated UI `verify` skill | Strict types/schemas, fuzz/property tests, golden wire fixtures | Schema validators, dry-run modes, pre-commit/CI lint & privacy gates |

---

## Profile 1: Desktop / UI App

Applies to web apps, Electron/Tauri apps, native desktop/mobile clients, and interactive dashboards.

### Repo-Docs Trio Emphasis
- **`docs/PRODUCT.md`**: Pin core user journeys, offline/latency budgets, keyboard/accessibility baselines, and explicit UX non-goals so agents do not add unrequested chrome.
- **`docs/DESIGN.md`**: Document UI state source of truth (client store vs. server/IPC), rendering boundaries, and design tokens/component ownership.
- **`docs/SECURITY.md`**: Specify CSP/XSS boundaries, IPC/preload exposure rules, local storage vs. OS keychain rules, and screenshot/log redaction fields.

### L0-L3 Review & Fresh-Eyes Mapping
- **L0**: Copy tweaks, token/color fixes, or single-component unit-tested fixes with no layout or state-flow impact. Deliver directly on green checks.
- **L1**: Scaffolding new views, batch styling migrations, or exploratory UI prototypes. Light-check intermediate waves with scripts/screenshots, then run one consolidated fresh-eyes `<primary-reasoning-model>` review before merge/PR.
- **L2**: Full user flows, form/state persistence, routing, IPC/API wiring, or major `NEEDS_FIX` rework. Run an immediate fresh-eyes `<primary-reasoning-model>` review after pass one.
- **L3**: Auth flows, credential storage, native bridge/preload permission boundaries, or persistent rendering/state-sync bugs that fail two fix rounds. Add a `<flagship-review-model>` (`high`/`xhigh`) cross-model final review.

### Verification Loop
- Always start the app locally inside the review orb rather than relying on the implementation orb's portal.
- Exercise real pointer and keyboard flows in a browser (`agent-browser` at 2x viewport or native UI runner), verifying underlying state persistence, zero console/runtime errors, and no layout drift or overflow. Do not stop at static `?view=` snapshots.
- Include targeted screenshots or short interaction recordings in the fresh-eyes evidence package without leaking private data.

### Shift-Left Sinking
- Commit `.amp/services.yaml` and `.agents/setup` so every orb boots the dev server and test harness reliably.
- Place colocated `verify` skills next to complex surfaces (e.g., `apps/desktop/.agents/skills/verify/SKILL.md`).
- Enforce component/state contracts via TypeScript/Swift/Rust types, design-system lint rules, and Playwright/browser smoke tests in CI.

---

## Profile 2: Core Engine / Protocol / Sync Service

Applies to storage engines, CRDT/sync layers, cross-language wire protocols, compilers/parsers, and stateful backend services.

### Repo-Docs Trio Emphasis
- **`docs/PRODUCT.md`**: Pin compatibility windows (client/server skew, file format versions), durability guarantees, and latency/throughput budgets.
- **`docs/DESIGN.md`**: Make this the primary engineering contract: state machines, invariants enforced by types/schemas, concurrency/locking rules, idempotency, and migration strategy.
- **`docs/SECURITY.md`**: Define parser/deserializer trust boundaries, tenant isolation, cryptographic primitives, and replay/DoS limits.

### L0-L3 Review & Fresh-Eyes Mapping
- **L0**: Isolated pure-function bug fix covered by deterministic unit tests with zero wire/storage/concurrency change.
- **L1**: Internal refactors preserving behavior, test-fixture expansion, or benchmark harnesses. Consolidate into one fresh-eyes `<primary-reasoning-model>` review at milestone merge.
- **L2**: State persistence, concurrency primitives, API/protocol field additions, or performance changes with explicit invariant benchmarks. Immediate fresh-eyes `<primary-reasoning-model>` review.
- **L3**: Core architecture changes, cross-language wire protocols, sync/conflict-resolution logic, storage/schema migrations, security boundaries, or non-converging defects. Mandatory `<flagship-review-model>` (`high`/`xhigh`) cross-model final review.

### Verification Loop
- Fresh-eyes brief must supply the exact commit/diff, invariants, and reproducible commands (unit, property/fuzz, cross-language conformance, and migration/rollback tests). Never pass trial-and-error logs or self-reported `PASS` claims.
- For performance or latency targets, lock correctness invariants first and attach before/after benchmark evidence from the final commit.

### Shift-Left Sinking
- Encode protocol and state-machine legality in types, schemas, and golden cross-language fixtures so invalid transitions fail at compile or CI time.
- When fixing core state-machine, wire-codec, concurrency/conflict-resolution, or sync bugs, add a property-based test (using Rust `proptest` / TS `fast-check`, or a deterministic seeded-PRNG multi-seed invariant harness where strict dependency allowlists apply) with a pinned reproducible seed alongside deterministic replay tests, instead of relying only on a single hardcoded regression case.
- Put subsystem `verify` skills next to protocol/sync packages (e.g., `crates/sync/.agents/skills/verify/SKILL.md`) with exact conformance commands.

---

## Profile 3: Infra / MCP / CLI Tooling

Applies to developer CLIs, MCP servers, automation scripts, build/release pipelines, and infrastructure-as-code repositories.

### Repo-Docs Trio Emphasis
- **`docs/PRODUCT.md`**: Pin CLI flags, exit codes, stdout/stderr formatting (machine-readable JSON vs. human output), and backward-compatibility rules for scripts and MCP tool schemas.
- **`docs/DESIGN.md`**: Document idempotency guarantees, external API/SDK dependencies, retry/timeout behavior, and local-vs-remote execution boundaries.
- **`docs/SECURITY.md`**: Make this a first-class gate: least-privilege credentials, dry-run/plan defaults, protected branches/environments, secret redaction, and explicit human-approval boundaries for destructive or shared-state actions.

### L0-L3 Review & Fresh-Eyes Mapping
- **L0**: Help text, non-breaking flag documentation, or isolated parser unit fixes under deterministic tests.
- **L1**: Adding low-risk read-only subcommands, scaffolding new MCP tools, or mechanical script updates. Light-check outputs, then run one fresh-eyes `<primary-reasoning-model>` review before PR/Ship.
- **L2**: Mutating commands, MCP tool schema/contract changes, CI workflow edits, or multi-step automation pipelines. Immediate fresh-eyes `<primary-reasoning-model>` review.
- **L3**: Auth/secret handling, sandbox/permission boundaries, production infra/deploy scripts, release/publishing pipelines, or cross-repo sync tooling. Mandatory `<flagship-review-model>` (`high`/`xhigh`) cross-model final review, plus explicit user approval before any live apply/release.

### Verification Loop
- Validate against disposable local fixtures, mock/local endpoints, or `--dry-run` plans; never test unverified mutations against shared or production infrastructure.
- Run deterministic contract checks (JSON Schema/CLI help snapshots, exit-code assertions, privacy/secret scans, and `shellcheck`/linters) against the final commit state.

### Shift-Left Sinking
- Keep one top-level deterministic gate (such as `scripts/validate.py` or `make verify`) wired into CI on every push and pull request.
- Enforce secret/privacy scanning and strict schema validation automatically so prose rules are backed by hard failures.
- Commit `.agents/setup` with pinned CLI/runtime versions so every orb runs the same toolchain.

---

## Combining Profiles in Monorepos

For repositories spanning multiple archetypes (for example, a desktop client, a shared sync engine, and a release CLI):
1. Keep one concise trio at the root (`docs/PRODUCT.md`, `docs/DESIGN.md`, `docs/SECURITY.md`) covering repo-wide invariants.
2. Add colocated `AGENTS.md` and `.agents/skills/verify/SKILL.md` inside each major subsystem directory, adopting the matching profile above.
3. Apply the **highest** applicable L0-L3 review tier whenever a single change crosses subsystem boundaries.
