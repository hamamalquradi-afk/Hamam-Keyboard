# PHASE ACCEPTANCE RECORD TEMPLATE
Copy into docs/hamam/evidence/Pxx/<candidate-sha>.md. Do not treat template as evidence. Fill all fields with actual results. Missing means PENDING/BLOCKED, not PASS.

- Phase/task / version / versionCode:
- Plan version and reviewed commit/hash:
- Entry status / predecessor accepted SHA / evidence:
- Source candidate SHA / branch / changed paths / review:
- Requirement IDs and original feature inventory reference:
- GitHub Actions run URL / run ID / exact head SHA / job conclusions / logs:
- Toolchain / variants / ABIs / commands:
- Tests: suite, totals, passed, failed, skipped, actual evidence links:
- APK artifact URL/ID/name, package, size, SHA-256, signing cert SHA-256, verification:
- Device test: model, Android, host app/version, fresh install, upgrade/data preservation, expected vs actual, evidence:
- Performance: devices/conditions, baseline, p50/p95/p99, memory/CPU/battery/network/size:
- Security/privacy/license review, scans, actual results:
- Defects/limitations, impact, owner decision; no hidden exceptions:
- Rollback/recovery reference, prior stable artifact and backup:

| Requirement or original feature | Expected behavior | Test / evidence | Actual result | PASS/FAIL/BLOCKED |
|---|---|---|---|---|
| Fill every applicable requirement bullet | | | | |

## Owner acceptance
- Candidate status: PENDING / IN_PROGRESS / BLOCKED / AWAITING_OWNER / PASS
- Explicit owner approval (date, exact phase and SHA, message reference or recorded confirmation):
- Accepted SHA / ledger update SHA / recovery reference:
- Next eligible phase (only after PASS; otherwise current phase):
