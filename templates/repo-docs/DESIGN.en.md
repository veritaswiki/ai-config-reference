# Design Spec (`docs/DESIGN.md`)

> Copy to `docs/DESIGN.md`. Replace every `[TBD]` with concrete architectural facts. Keep this file decision-dense (20-50 lines).

## 1. System Topology & Ownership
- **Runtime & stack**: `[TBD: language(s), framework, build tool, target runtime]`
- **Module boundaries**:
  - `[TBD: module/dir A]` -> owns `[TBD: single responsibility]`
  - `[TBD: module/dir B]` -> owns `[TBD: single responsibility]`
- **State source of truth**: `[TBD: authoritative store, ownership, and sync direction]`

## 2. Data Model & Type Invariants
- **Core entities**: `[TBD: key types/schemas and file paths]`
- **Illegal states made unrepresentable**: `[TBD: union types, schema checks, DB constraints]`
- **Concurrency & persistence**: `[TBD: locking, transactions, idempotency, retry policy]`

## 3. External Interfaces & Protocols
- **Inbound / outbound contracts**: `[TBD: HTTP/RPC/IPC/CLI/file formats and schema path]`
- **Versioning & migrations**: `[TBD: forward/backward compatibility and migration rule]`

## 4. Verification & Shift-Left Gates
- **Fast local gate**: `[TBD: lint + typecheck + unit test command]`
- **End-to-end / UI / protocol gate**: `[TBD: integration, browser, or conformance command]`
- **Orb & service setup**: `[TBD: .agents/setup, .amp/services.yaml, colocated verify skills]`
- **Review escalation**: `[TBD: paths/modules that require L2 or L3 cross-model review]`

## 5. Key Tradeoffs & Rejected Alternatives
- **Decision**: `[TBD: chosen design]` | **Rejected**: `[TBD]` | **Why**: `[TBD]`
- **Decision**: `[TBD: chosen design]` | **Rejected**: `[TBD]` | **Why**: `[TBD]`
