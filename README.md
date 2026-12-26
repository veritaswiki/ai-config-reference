# AI Config Reference for Amp

[English](README.md) | [简体中文](README.zh-CN.md)

A sanitized, battle-tested reference architecture for configuring [Amp](https://ampcode.com) user instructions (`puck_instructions` and `global_agent_guidance`), role-based model routing, fresh-eyes review contracts, and deterministic config validation.

## Why Prompts Break in Long Sessions

Most agent instruction sets fail in predictable ways as conversations and codebases grow:

1. **Prose bloat dilutes real rules.** Every extra paragraph added after an incident competes for attention with active source files and tool output. Once instructions turn into a sprawling manual, the agent ignores critical safety boundaries first.
2. **Rigid templates override judgment.** Prescribing turn-by-turn checklists, wide status tables, or interactive HTML dashboards consumes context on formatting theater instead of root-cause diagnosis and empirical verification.
3. **Prose cannot substitute for deterministic gates.** Asking an LLM politely to respect character caps, avoid leaked identifiers, or run a linter fails intermittently. Scripts, types, linters, and CI fail loudly every time.
4. **Polluted threads contaminate review.** Asking the thread that wrote the code (after ten rounds of trial and error) to verify its own diff invites confirmation bias and carried-over assumptions from stale commits.

## Four Synthesized Methodologies

This reference combines four complementary engineering disciplines into a compact two-layer configuration.

### 1. Lauren Tan (`@poteto`): Inverted Pyramid and Shift-Left

Push guarantees down from fragile prose into deterministic machinery:

```text
          [ Global User Prose ]          <- narrowest layer (safety, routing, contracts)
       [ Repo AGENTS.md & Specs ]        <- repo-local conventions and domain docs
     [ Tests, Scripts, CI, verify ]      <- reproducible executable gates
   [ Architecture, Types, Linters ]      <- invalid states unrepresentable by construction
```

- **Deterministic checks first**: Replace repeatable LLM patrols with scripts (`scripts/validate.py`, unit tests, linters, `.agents/setup`, `.amp/services.yaml`).
- **Shift-Left**: When the same mistake happens twice or an orb misses a dependency, codify a check or environment setup in the repo instead of appending another rule to global instructions.
- **Prototypes over abstract plans**: When an architectural fork is unclear, dispatch an execution thread to build a small runnable prototype rather than debating a speculative plan document.

### 2. Amp Architectural Boundaries

Respect the actual runtime boundaries of Amp rather than treating every agent surface as identical:

| Surface | Runtime Capabilities | What Belongs Here |
| --- | --- | --- |
| **Puck** (`puck_instructions`) | Coordination layer only. No execution orb; cannot run scripts or services; does not load execution-thread global instructions or plugins (skills are readable, not executable as scripts). | Goal alignment, thread triage, model-tier routing, fresh-eyes delegation, dialog relay, concise outcome reporting. |
| **Execution Threads** (`global_agent_guidance`) | Full orb workspace with shell, Git, tests, browser automation, and repo `AGENTS.md`. | Safety & push boundaries, Shift-Left engineering, empirical gates, local UI browser checks, cross-thread handoffs. |
| **`Task` Subagents** | Isolated worker context. Does **not** inherit `global_agent_guidance`. | Callers must explicitly pass a policy-compliant `model`, valid `effort` (verified via `list_models`), safety redlines, exclusions, and verification requirements in every prompt. |

Key Amp-native primitives codified in these templates:

- **Unpushed cross-thread diffs**: Use `download_thread_changes` and `download_thread_file` instead of hand-rolled `git bundle`.
- **UI verification & L1 evidence reuse**: The implementing orb always boots the app locally and runs real browser interaction checks confirming underlying state updates with zero errors, drift, or overflow. Routine L1 UI review may reuse same-commit real browser evidence or the source orb's portal; require the review orb to boot locally and rerun full interaction checks only for L2/L3 high-risk UI changes or questionable evidence.
- **Callbacks, dialogs, and schedules**: Use `send_thread_message` callbacks or `wait_for_threads` (pick one) to collect child-thread results. For `awaitingUserInput`, distinguish `requiresHuman` (`true` or unstated intent -> `relay_dialogs: true`; `false` with explicit user intent -> answer per dialog contract and verify resumed execution). Never create `set_schedule` jobs to poll child threads; check native event subscriptions first, and reserve `building-schedules` for standalone recurring tasks explicitly requested by the user.

### 3. Fresh-Eyes Review Contract & Dual-Workhorse Routing Topologies

An independent review only catches blind spots when the reviewer starts clean:

- **Minimal input closure**: Pass only the final candidate artifact or commit, the goal and user acceptance criteria, non-negotiable boundaries, verified source/data facts, and reproducible verification commands with raw evidence paths.
- **Strict exclusions**: Never pass implementation history, failed attempts, rationalizations, subjective progress summaries, or self-reported `PASS` conclusions. Rewrite any retained fact as checkable material with its source.
- **Grading contract**: The reviewer reruns discriminating checks against the final state and reports each criterion as `PASS`, `FAIL`, or `NOT RUN` with the exact command, exit code, or evidence path.
- **Dual-workhorse roles & `effort` sweet spots**: Two reasoning tiers (`P` = `<primary-reasoning-model>`, `F` = `<flagship-review-model>`, distinct from `<fast-model>` for mechanical edits/patrols and scripts for deterministic checks):
  - **`P` (`<primary-reasoning-model>`)**: Mainline coordination (Puck `high`, Project-Puck `medium`), open-ended exploration, broad research, non-visual prototypes, aggressive perf/benchmark sprints (lock invariants + same-env before/after), L0/L1 non-visual implementation, surface defect sweeps, and reverse gate/regression review of `F` output. Effort: routine/research/perf-iter `medium`; deep optimization/complex logic/review/arbitration `high`; hidden edge cases `xhigh` as needed.
  - **`F` (`<flagship-review-model>`)**: Precision scalpel, high-reliability executor, and cross-model gatekeeper — visual/frontend/desktop UI implementation & visual acceptance, clearly-scoped low-tolerance precision core (state machines, concurrency locks, storage, CRDT/sync, cross-language protocols, high-risk auth/contracts), targeted bug/`NEEDS_FIX` intervention, and L2/L3 cross-model final sign-off. Effort: explicit `high` default; `medium` only for `F1` or clear simple visual tweaks/single-module small edits; `xhigh` as needed for extreme debugging or L3 security sign-off; never `max`/`persistent`.
- **L0-L3 risk tiers & 9 topology shorthands** (left-to-right clean threads; decoupled from `effort`; naming a code runs that topology with default `effort`):
  - **L0**: `P1` / `F1` direct delivery on real gate output; skip review.
  - **L1**: `PP` / `FP` consolidated fresh-eyes review at milestone merge / pre-PR.
  - **L2**: `PF` / `FP` immediate fresh-eyes review; dynamic escalation `PP -> PPF` on sprint blockers, `FP -> FPF` on P0/P1 security/high-risk visual disputes (temporary `FF` only for pure pixel/motion disputes).
  - **L3**: Major designs run `PF` (`PFP` only on substantive disagreement); code runs `PPF` (`P`-authored) or `FPF` (`F`-authored).
  - **Anti-snowball & L3 closing boundary**: After L1/L2 round-1 independent review, if only P2 or localized details remain, the fixing thread closes them with real final-state gate output instead of opening R2/R3. L3's closing `F` pass in `PPF`/`FPF` is scheduled cross-model sign-off (not snowballing); if only P2 remains after it, close with final-state evidence and add no extra rounds.

| Code | Sequence | Default Scope & Escalation |
| --- | --- | --- |
| `P1` | `P` solo | L0 non-visual queries/localized fixes with deterministic gates, or pure research/exploratory prototypes. |
| `F1` | `F` solo | L0 simple visual tweaks, low-risk single-file UI fixes, or locked-root-cause precision micro-fixes. |
| `PP` | `P -> P` | L1 non-visual/perf merge or post-sprint surface sweep; P2-only closes, escalate `PPF` on P0/P1 blocker or non-convergence. |
| `PF` | `P -> F` | L2 non-visual core, aggressive perf merge final check, and L3 major design sign-off; escalate `PFP` on substantive disagreement. |
| `FP` | `F -> P` | L1/L2 visual UI pipeline, scoped L2 precision core & routine auth/sensitive-data; escalate `FPF` on P0/P1 security or high-risk visual dispute. |
| `FF` | `F -> F` | Non-default; temporary only for pure visual pixel/motion disputes where `P` cannot judge aesthetics. |
| `PPF` | `P -> P -> F` | `P`-authored L3 code, or targeted `F` intervention/closeout after `PP` hits a hard blocker. |
| `FPF` | `F -> P -> F` | `F`-authored L3 code (core permission boundaries, sandbox isolation, crypto/protocol security, L3 visual/engine refactors). |
| `PFP` | `P -> F -> P` | Exclusively round-3 source/evidence two-way arbitration on substantive L3 major-design disagreement; never code sign-off. |

- **Trigger clean contexts by role or failure mode (not message count)**: Advance a single coherent task in the healthy original thread. Open a fresh thread via `create_thread` when entering independent review, switching to an unrelated module/goal, or hitting failure modes (context compaction, `invalid_prompt`, dropped constraints, or two consecutive non-converging rounds). Do not reset healthy threads at an arbitrary message-count cutoff.

### 4. Boris Cherny (2026-12) Workflow Adapted to Amp

- **Add real context before adding rules**: When an agent makes a poor decision, ask what concrete evidence it lacked (error logs, CI runs, source files, MCP tools) and wire that context in before writing more prompt prose.
- **Separate periodic maintenance from polling**: Recurring maintenance (e.g., scheduled repo hygiene or dependency audits) belongs in explicit schedules via `building-schedules` with clear stop conditions; waiting on active threads belongs in event callbacks or `get_thread_status`.
- **Colocate nested `verify` skills**: Place verification instructions next to the subsystem they govern (for example, `services/payments/.agents/skills/verify/SKILL.md`) so execution threads load exact commands only when touching that subsystem.
- **Maintain repo-level durable specs**: Keep `docs/PRODUCT.md`, `docs/DESIGN.md`, and `docs/SECURITY.md` inside each repository so global user instructions stay short and domain-agnostic.

## Repository Layout

```text
.
├── README.md                                  # English guide (this file)
├── README.zh-CN.md                            # Simplified Chinese guide
├── LICENSE                                    # MIT License
├── .github/workflows/validate.yml             # CI gate running scripts/validate.py
├── instructions/
│   ├── puck.en.md                             # Sanitized Puck instructions (English, <= 8000 chars)
│   ├── puck.zh-CN.md                          # Sanitized Puck instructions (Chinese, <= 8000 chars)
│   ├── global-agents.en.md                    # Sanitized global AGENTS.md guidance (English, <= 8000 chars)
│   └── global-agents.zh-CN.md                 # Sanitized global AGENTS.md guidance (Chinese, <= 8000 chars)
├── settings/
│   ├── model-pins.example.txt                 # Role-based model tier pin template
│   ├── dictation-vocabulary.example.txt       # Speech-to-text technical vocabulary template
│   └── mode-model-overrides.example.json      # Structured role/effort override example
├── eval/
│   ├── blind-test-plan.en.md                  # 12-case blind A/B ablation plan (English)
│   └── blind-test-plan.zh-CN.md               # 12-case blind A/B ablation plan (Chinese)
├── templates/
│   ├── repo-docs/                             # Bilingual 20-50 line repo spec templates
│   │   ├── PRODUCT.en.md / PRODUCT.zh-CN.md   # Product scope, non-goals & invariants
│   │   ├── DESIGN.en.md / DESIGN.zh-CN.md     # Topology, types, verification & tradeoffs
│   │   ├── SECURITY.en.md / SECURITY.zh-CN.md # Trust boundaries, secrets & L3 triggers
│   │   ├── AGENTS-pointer.en.md / .zh-CN.md   # Minimal on-demand snippet for root AGENTS.md
│   │   └── GENERATE-PROMPT.en.md / .zh-CN.md  # Prompt to reverse-engineer drafts from code
│   └── profiles/
│       ├── profiles.en.md                     # Scenario profiles (UI / Engine / Infra-CLI)
│       └── profiles.zh-CN.md                  # Scenario profiles (Simplified Chinese)
└── scripts/
    └── validate.py                            # Deterministic validator (length, anti-patterns, JSON, privacy gate)
```

## Repository-Level Templates & Scenario Profiles

Keep global Amp instructions short and business-agnostic by placing project-specific facts inside each repository:

1. **Bootstrap the repo spec trio**: Copy `PRODUCT.<lang>.md`, `DESIGN.<lang>.md`, and `SECURITY.<lang>.md` from `templates/repo-docs/` into `docs/` (20-50 lines each, decision-dense with `[TBD]` slots). For an existing codebase, run [templates/repo-docs/GENERATE-PROMPT.en.md](templates/repo-docs/GENERATE-PROMPT.en.md) in an execution thread to reverse-engineer grounded drafts from real code.
2. **Wire an on-demand pointer in root `AGENTS.md`**: Paste [templates/repo-docs/AGENTS-pointer.en.md](templates/repo-docs/AGENTS-pointer.en.md) into the repo root `AGENTS.md` so agents load each spec only when touching relevant surfaces, instead of duplicating spec prose.
3. **Apply a scenario profile**: Use [templates/profiles/profiles.en.md](templates/profiles/profiles.en.md) to match your repo type (**Desktop / UI App**, **Core Engine / Protocol / Sync Service**, or **Infra / MCP / CLI Tooling**) to concrete L0-L3 review triggers, verification loops, and Shift-Left targets.

## Adopting This Setup in Your Amp Account

> **Important:** Amp does **not** automatically pull user settings from a GitHub repository. Treat your Git repository as the versioned source of truth, validate locally, and explicitly sync approved changes into your Amp account.

1. **Fork or clone the reference repo:**
   ```bash
   git clone https://github.com/<your-org>/ai-config-reference.git
   cd ai-config-reference
   ```
2. **Customize placeholders locally:**
   Pick either the English (`*.en.md`) or Chinese (`*.zh-CN.md`) pair under `instructions/`, and replace every `<placeholder>` token listed in the table below. Keep private repo names, internal hostnames, and personal identifiers out of public commits.
3. **Add your own local privacy blocklist (optional, recommended):**
   Create a gitignored `.privacy-blocklist` file in the repo root (one sensitive substring per line) so `scripts/validate.py` catches accidental leaks of your own private names before you push.
4. **Run the deterministic validation gate:**
   ```bash
   python3 scripts/validate.py
   ```
   Confirm exit code `0` before syncing or committing.
5. **Sync instructions into Amp:**
   - **Web UI**: Paste your localized `instructions/puck.<lang>.md` into `https://ampcode.com/settings/puck#puck-instructions` and `instructions/global-agents.<lang>.md` into `https://ampcode.com/settings/instructions#global-agents-md`.
   - **Via Amp / Puck**: Ask Amp to update `puck_instructions` and `global_agent_guidance` via `manage_amp` (`topic: "settings"`, `operation: "set"`), after reviewing the diff.
6. **Verify live model IDs before pinning:**
   Run `list_models` inside Amp to inspect active provider/model IDs and supported `effort` values, then map them into your local settings using `settings/model-pins.example.txt` and `settings/mode-model-overrides.example.json` as templates.
7. **Evaluate major edits with blind ablation:**
   When adding or removing behavioral rules, run the 12-case suite in [eval/blind-test-plan.en.md](eval/blind-test-plan.en.md) to verify positive gains without hurting negative cases.

## Customization Placeholder Inventory

| Placeholder | Files | Purpose | Example Local Value |
| --- | --- | --- | --- |
| `<your-org>` | `README*.md`, `settings/dictation-vocabulary.example.txt` | Your GitHub organization or handle | `acme-eng` |
| `<excluded-models>` | `instructions/*`, `settings/model-pins.example.txt`, `settings/mode-model-overrides.example.json` | Models excluded by personal or organizational policy | `provider-x/*` (or `none`) |
| `<fast-model>` / `<fast-model-id>` | `instructions/*`, `settings/*` | Low-cost fast model for mechanical tasks and lightweight patrols | Verified ID from `list_models` |
| `<primary-reasoning-model>` / `<primary-reasoning-model-id>` | `instructions/*`, `templates/*`, `settings/*` | `P` tier: coordination, open exploration, research, aggressive perf sprints, L0/L1 non-visual impl, surface sweeps, and reverse review | Verified ID from `list_models` |
| `<flagship-review-model>` / `<flagship-review-model-id>` | `instructions/*`, `templates/*`, `settings/*` | `F` tier: visual/UI impl & acceptance, scoped precision core, targeted bug/`NEEDS_FIX` fixes, and L2/L3 cross-model final sign-off | Verified ID from `list_models` |
| `<model-routing-skill>` | `instructions/puck.*.md`, `settings/model-pins.example.txt` | Optional personal Amp skill defining model routing | `model-router` |
| `<protected-paths-or-repos>` | `instructions/*` | Sensitive repos or infrastructure configs that agents must not alter outside explicit scope | `infra/prod-cluster, org/secrets-config` |
| `<restricted-channels>` | `instructions/*` | Model channels lacking required paid/data-privacy terms | `free-tier or non-ZDR endpoints` |
| `<supported-low-or-default-effort>` | `settings/mode-model-overrides.example.json` | Legal effort tier for your chosen fast model from `list_models` | `low` or `medium` |
| `<your-primary-repo>`, `<your-service-name>`, `<your-cli-binary>` | `settings/dictation-vocabulary.example.txt` | Domain vocabulary for voice dictation | `payments-api`, `billing-cli` |

## Automated Validation Gate

`scripts/validate.py` runs locally and in `.github/workflows/validate.yml` on every push and pull request. It exits with code `1` on any violation:

1. **Instruction budget**: Every `instructions/*.md` file must be non-empty and `<= 8000` characters (matching Amp's `maxLength` cap).
2. **Retired anti-patterns**: Rejects numeric message-count reset cutoffs (such as `200+ messages`), instructions prescribing polling schedules to wait on child threads, and instructions requiring per-turn interactive HTML status dashboards.
3. **JSON validity**: Parses every `settings/*.json` file to catch syntax errors early.
4. **Privacy leak gate**: Scans every non-`.git` text file in the repository (case-insensitively) against an encoded blocklist, non-placeholder Amp thread IDs, and any optional local `.privacy-blocklist` entries.
