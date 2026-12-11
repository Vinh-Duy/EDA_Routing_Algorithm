# Historical Documentation Archive

This archive preserves earlier audits, design notes, verification logs, development reports, and acceptance matrices produced during the iterative engineering of the repository. Current public technical documentation lives directly in [docs/](../technical-report.md).

## Archive layout

- **`docs/archive/audits/`** — Earlier engineering audits, correctness findings, legacy project summary, verification record, and release checklist:
  - [correctness-audit.md](audits/correctness-audit.md) — initial C++ correctness review and documented layout repairs
  - [engineering-audit-2026-10-17.md](audits/engineering-audit-2026-10-17.md) — October 2026 audit, CI setup, and robustness verification
  - [verification-record-2026-10.md](audits/verification-record-2026-10.md) — historical baseline verification record
  - [project-summary-legacy.md](audits/project-summary-legacy.md) — earlier pre-physical-routing summary (superseded by [docs/project-portfolio.md](../project-portfolio.md))
  - [release-checklist.md](audits/release-checklist.md) — pre-publication release checklist
- **`docs/archive/development/`** — Historical phase reports, design specifications, acceptance matrices, forensic failure reports, decision log, evidence register, and handoff records from iterative development (`DECISION_LOG.md`, `EVIDENCE_REGISTER.md`, `PHASE_B_*` through `PHASE_H_*`).

## Preserved protected evidence paths

To ensure all historical SHA-256 fingerprints, campaign manifests, generator provenance, and automated verifiers remain valid without modification, two evidence directories intentionally retain their original repository paths outside `docs/archive/`:

- `docs/upgrade/evidence/` — frozen campaign manifests (`campaign.json`), execution summaries, and forensic failure inventories referenced by `benchmarks/verify_single_net_campaign.py`, `benchmarks/verify_multinet_campaign.py`, and hash-pinned `benchmarks/generate_phase_e_multinet_replacement.py`.
- `docs/verification/` — `preserved-evidence.json` (checked by `benchmarks/verify_evidence.py`) and October 2026 baseline/final verification logs.
