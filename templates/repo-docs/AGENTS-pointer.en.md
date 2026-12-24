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
- **L0** (direct delivery on green fast check): `[TBD: e.g., docs typos, isolated single-file fixes]`
- **L1** (consolidated `<primary-reasoning-model>` review at milestone): `[TBD: e.g., scaffolding, mechanical waves]`
- **L2** (immediate fresh-eyes `<primary-reasoning-model>` review): `[TBD: e.g., state, API, full UI flows]`
- **L3** (add `<flagship-review-model>` cross-model final review): `[TBD: e.g., schema migrations, auth/security, core protocol]`
```
