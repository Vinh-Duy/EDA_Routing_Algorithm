# Phase H — Final Independent Release Audit

## 1. Review state

- Git branch: `main`
- HEAD before and during audit: `4bba9d10a719b5d31e2c6cfb33641063fd6a15f9`
- Working tree was already modified and contains completed/forensic evidence, implementation changes, and untracked release documentation. No reset or cleanup of owner evidence was performed.
- The audit did not rerun scored observations, rewrite ledgers, or pool campaigns.

## 2. Independent verification

The following checks passed in the audited working source:

- Clean build: `make clean && make`
- C++ regression: `make test`, 32 C++ test groups and 82 Python tests, 2 optional skips
- ASan/UBSan: `make sanitize`, 32 C++ test groups
- CLI smoke: 24 routing cases and 30 benchmark observations, zero execution/validation errors
- Local CI target: `make ci`, 82 Python tests and smoke gate passed after process-test timing margins were repaired
- Historical single-net verifier: campaign `7c570...` valid, 1,800 observations and 1,800 attempts
- Replacement multi-net verifier: campaign `674e2e...` valid, 960 observations, 780 complete and 180 incomplete
- Clean-source snapshot: build, legacy route, legacy validator, Plotly/Matplotlib dependency install, static PNG, and smoke gate passed outside the owner's working directory
- Physical snapshot: one representative physical route and independent physical validator passed
- Documentation link audit: zero missing local README/docs links
- Credential/private-key scan: no common credential pattern found in release-source content
- Static visualization PNG: generated as a 933×993 RGBA image from preserved route/layout/config data

The historical single-net verifier reports completed status but intentionally notes protected source/executable fingerprints differ after engineering changes. It remains valid as historical evidence rather than release-source identity.

## 3. Blocking defects found and repaired

1. **Broken `make clean` target:** `clean:	rm ...` was parsed incorrectly. It was repaired to a standard recipe on a separate indented line.
2. **Broken README/reproduction legacy validator command:** the user-facing examples omitted `--input` and `--output`. Both were corrected to flags accepted by `validate_output.py`.
3. **Intermittent process-control timing in `make ci`:** polling and resume deadlines in process-control tests were too short for loaded execution and a ledger could be observed before its attempt record. Test margins and attempt-record guards were corrected. Repeated local `make ci` subsequently passed.

No production routing or campaign algorithm was changed to repair these release defects.

## 4. Technical claim audit

- Single-net multisource: 28,235 nodes and 1,305 searches versus 45,170 and 1,755; approximately 37.49% and 25.64% reductions.
- Measured mean runtime: 0.1986 ms versus 0.3272 ms, approximately 39.3% lower on the synthetic tested machine/corpus.
- Paired complete-route wirelength, VIA count, and weighted objective were identical in E1 complete pairs.
- Across two statistically separate campaigns: 1,800 + 960 = 2,760 observations. They are not pooled or treated as independent layouts.
- Replacement multi-net: 36 certified feasible layouts, all four variants at 100% complete zero-overflow; paired effects zero.
- D1/D2 increased reroute and node work without observed feasibility or quality improvement; D3 matched D0 work on the feasible population.

The README and reports distinguish synthetic from industrial workloads, heuristics from exact optimization, and local CI from hosted CI.

## 5. Release hygiene

- No credential/private-key pattern was found in release-source content.
- No license file exists. This is an owner decision and was not changed.
- Personal absolute paths occur in preserved campaign ledgers and forensic evidence; they are historical evidence and should not be interpreted as portable release-source dependencies.
- The repository ignores `router`, `build/`, `.venv/`, `__pycache__`, and route HTML output. Local generated caches are ignored and not required release content.
- Historical raw attempts and campaigns must be packaged separately or intentionally tracked. They must not be deleted or rewritten.
- No new scored campaign was executed.
- Hosted GitHub Actions was not executed in this session; the workflow is configured, not verified as hosted-success evidence.

## 6. Intended release file set

Release sources should include the C++ implementation, tests, build/CI files, README, visualization, requirements, technical docs, portfolio docs, changelog, release notes/checklist, and verified example data.

Preserved evidence should include historical campaigns and forensic ledgers, but may be distributed separately as evidence/reproducibility archives. Absolute-path ledgers should remain unchanged and should not be normalized as if they were source configuration.

## 7. Remaining non-blocking limitations

- No license file: owner decision.
- 2 optional Python/Plotly tests may skip without plotting dependencies.
- Hosted CI has not been executed by GitHub in this session.
- Runtime evidence is local and non-portable.
- The grid model is educational and does not represent industrial process rules or manufacturing constraints.
- No global optimality claim applies to the complete router.

## 8. Final disposition

**Verdict: READY FOR OWNER-APPROVED RELEASE WITH DOCUMENTED LIMITATIONS.**

Technical release readiness is supported. Publication remains conditional on owner license selection and optional hosted-CI confirmation.

## 9. Owner checklist

- Optionally add an owner-approved license.
- Optionally run and inspect hosted GitHub Actions.
- Review the staged Git diff and evidence archive boundaries.
- Create the suggested commit `Release: close EDA routing project and document verified evidence`.
- Suggested release tag: `v1.0-phase-e-h-closure`.
- Suggested release notes: `CHANGELOG.md` plus the Phase E and Phase H verdict summaries.
- Do not commit, tag, push, publish, or create a GitHub release without owner approval.
