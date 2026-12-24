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
- **UI verification isolation**: Start the app locally inside the review orb rather than relying on the source orb's portal.
- **Callbacks vs Schedules**: Use `send_thread_message` callbacks or `wait_for_threads` (pick one) to collect child-thread results. Never create `set_schedule` jobs to poll child threads; check native event subscriptions first, and reserve `building-schedules` for standalone recurring tasks explicitly requested by the user.

### 3. Fresh-Eyes Independent Review Contract

An independent review only catches blind spots when the reviewer starts clean:

- **Minimal input closure**: Pass only the final candidate artifact or commit, the goal and user acceptance criteria, non-negotiable boundaries, verified source/data facts, and reproducible verification commands with raw evidence paths.
- **Strict exclusions**: Never pass implementation history, failed attempts, rationalizations, subjective progress summaries, or self-reported `PASS` conclusions. Rewrite any retained fact as checkable material with its source.
- **Grading contract**: The reviewer reruns discriminating checks against the final state and reports each criterion as `PASS`, `FAIL`, or `NOT RUN` with the exact command, exit code, or evidence path.
- **Tiered review triggers (L0-L3)**: Scale review cost with blast radius instead of reviewing every trivial diff equally:
  - **L0** (read-only queries, localized single-file fixes under deterministic tests with no interface/state change): deliver directly on real gate output without a review thread.
  - **L1** (incremental waves, scaffolding, prototypes, bulk mechanical edits): light-check progress with scripts/raw output, then run one consolidated fresh-eyes review on `<primary-reasoning-model>` at milestone merge or before PR/Ship.
  - **L2** (state persistence/concurrency, API/protocol changes, full UI flows, spec/instruction sign-off, major `NEEDS_FIX` rework): default two-pass `<primary-reasoning-model>` loop with immediate fresh-eyes review after implementation.
  - **L3** (core architecture, cross-language protocols, sync/migrations, security boundaries, or non-converging defects): add an independent cross-model final review on `<flagship-review-model>` (`high`/`xhigh`).
- **Trigger by phase, role, or failure mode (not message count)**: Open a fresh thread via `create_thread` when crossing distinct phases (research -> plan -> implementation -> major `NEEDS_FIX` rework -> new wave/module) or hitting failure modes (context compaction, `invalid_prompt`, dropped constraints, or two consecutive non-converging fix rounds). Do not reset healthy threads at an arbitrary message-count cutoff.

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
| `<fast-model>` / `<fast-model-id>` | `instructions/puck.*.md`, `settings/*` | Low-cost fast model for mechanical edits and UI patrols | Verified ID from `list_models` |
| `<primary-reasoning-model>` / `<primary-reasoning-model-id>` | `instructions/puck.*.md`, `settings/*` | Default workhorse for implementation, research, and routine review | Verified ID from `list_models` |
| `<flagship-review-model>` / `<flagship-review-model-id>` | `instructions/puck.*.md`, `settings/*` | Flagship model for architecture and cross-model final review | Verified ID from `list_models` |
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
