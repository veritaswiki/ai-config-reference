# Root `AGENTS.md` On-Demand Pointer

> Paste the snippet below into your repository's root `AGENTS.md` and replace every `[TBD]`. Do not duplicate spec prose into `AGENTS.md`; point to the docs and executable gates instead.

```markdown
## Durable Specs (Read On Demand)
- Product scope, non-goals, and user invariants: `docs/PRODUCT.md` (read before changing UX, API behavior, or scope).
- Architecture, state ownership, and module boundaries: `docs/DESIGN.md` (read before refactoring or adding modules).
- Threat model, auth boundaries, and secret rules: `docs/SECURITY.md` (read before touching auth, storage, network, or release scripts).

## Verification & Shift-Left Gates
- Fast check (every code change): `[TBD: e.g., pnpm lint && pnpm test]`
- Full / UI / protocol check (before review or PR): `[TBD: e.g., pnpm test:e2e]`
- Subsystem verification skills: check for colocated `.agents/skills/verify/SKILL.md` under modified directories.
- Environment setup: `[TBD: .agents/setup and .amp/services.yaml, or "none"]`

## Review Tier Overrides (L0-L3)
> Topology legend (`P` = `<primary-reasoning-model>`, `F` = `<flagship-review-model>`, distinct from `<fast-model>`):
- **L0** (`P1` / `F1`, direct delivery on green gate): `[TBD: e.g., docs typos, isolated single-file fixes, simple visual tweaks]`
- **L1** (`PP` / `FP`, consolidated fresh-eyes review at milestone; routine L1 UI may reuse same-commit real browser evidence or source orb portal): `[TBD: e.g., scaffolding, mechanical waves, exploratory prototypes]`
- **L2** (`PF` / `FP`, immediate fresh-eyes review; escalate `PP -> PPF` on sprint blockers, `FP -> FPF` on P0/P1 security/high-risk visual disputes, temp `FF` for pure pixel/motion disputes; P2-only closes with final-state gate output, no R2/R3): `[TBD: e.g., core logic, perf merges, state/concurrency, API contracts, full UI flows, routine auth]`
- **L3** (major design `PF` -> `PFP` only on substantive disagreement; code `PPF` when `P`-authored or `FPF` when `F`-authored; closing `F` pass closes on P2-only with final-state evidence): `[TBD: e.g., schema migrations, core permission/sandbox/crypto security, cross-language protocols, L3 UI/engine refactors]`
```
