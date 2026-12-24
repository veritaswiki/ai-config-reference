# Prompt: Generate Repo Docs from Existing Code

> Run this prompt in an execution thread inside the target repository to reverse-engineer concise `docs/PRODUCT.md`, `docs/DESIGN.md`, and `docs/SECURITY.md` drafts plus the root `AGENTS.md` pointer.

```text
Inspect this repository and draft the three durable repo-level specs:
- docs/PRODUCT.md
- docs/DESIGN.md
- docs/SECURITY.md
and add a concise on-demand pointer section to root AGENTS.md (create it if absent).

Rules:
1. Ground every statement in real repo evidence (README, entry points, schemas/types,
   tests, CI workflows, .agents/setup, .amp/services.yaml, and recent git history).
   Never invent product intent, SLAs, or security guarantees.
2. Follow the decision-dense structure (20-50 lines per doc). Omit filler prose and
   tutorial explanations.
3. Mark every unverified intent, explicit non-goal, owner, or security assumption as
   `[TBD: specific question]` and cite the file path that prompted it.
4. In docs/DESIGN.md, record the real runnable local and E2E verification commands you
   actually verified in this repo (or mark `[TBD]` if a gate does not exist yet).
5. In docs/SECURITY.md, list concrete trust boundaries, secret handling, and which
   paths should trigger L3 cross-model review.
6. In root AGENTS.md, only add the minimal on-demand pointers and verification commands;
   do not copy spec prose into AGENTS.md.
7. Keep all output free of secrets, tokens, cookies, and private personal data.

Return:
- The files created or updated (with line counts).
- Verification commands you actually ran and their exit codes.
- A short prioritized list of `[TBD]` decisions that need human sign-off.
```
