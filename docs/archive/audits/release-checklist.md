# Release Checklist

## Source and build

- [ ] `make clean`
- [ ] `make CXX=g++`
- [ ] `make CXX=clang++`
- [ ] `make test`
- [ ] `make sanitize`
- [ ] `python3 tests/smoke_cli.py`
- [ ] Representative legacy and physical CLI examples validate
- [ ] Static visualization example generates without browser interaction

## Reproducibility

- [ ] README commands execute from a clean checkout
- [ ] Relative documentation and image links resolve
- [ ] Historical campaign verifiers pass without rerunning campaigns
- [ ] 2,760 completed campaign observations remain separate
- [ ] Aborted and partial evidence remains preserved
- [ ] No new authorization or scored execution is added

## Documentation

- [ ] Technical claims match evidence reports
- [ ] No industrial-router or optimality claims
- [ ] Negative findings are retained
- [ ] Architecture and algorithm docs match current source
- [ ] Changelog and release notes are accurate
- [ ] License decision remains with the repository owner

## Repository

- [ ] Generated caches and temporary files are ignored or excluded
- [ ] Large raw evidence is tracked only when intentional
- [ ] No credentials or absolute personal secrets remain
- [ ] Build directories contain no required source evidence
- [ ] Git diff is reviewed
- [ ] No commit, tag, push, or hosted release is created without owner approval

## Suggested tag

After an owner-approved independent release review: `v1.0-phase-e-h-closure`.

This tag is a recommendation only; do not create it automatically.
