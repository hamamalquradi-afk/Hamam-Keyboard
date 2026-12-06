# PHASE ACCEPTANCE RECORD TEMPLATE

Copy into docs/hamam/evidence/Pxx/<candidate-sha>.md. This template is not evidence. Fill every applicable field with actual results. Missing, skipped or unverifiable requirements mean PENDING/BLOCKED, never PASS.

- Phase/task / project version / versionCode:
- Plan version and reviewed commit/hash:
- Entry status / predecessor accepted SHA / predecessor delegated decision record:
- Source candidate SHA / branch / changed paths / review:
- Requirement IDs and original-feature inventory reference:
- GitHub Actions run URL / run ID / exact head SHA / job conclusions / logs:
- Toolchain / build variants / ABIs / actual commands:
- Tests: suite, declared total, reported total, passed, failed, skipped, missing, XML/report evidence:
- APK artifact URL/ID/name, package, version, size, SHA-256, signing certificate SHA-256, signature/alignment/manifest verification:
- Security/privacy/license review, scans and actual results:
- Performance: device/environment, conditions, baseline, p50/p95/p99, memory/CPU/battery/network/size:
- Defects/limitations, impact, corrective work and recovery reference:
- Rollback/recovery reference, prior accepted artifact and backup:

## Runtime verification (mandatory)

- Environment class: ANDROID_EMULATOR / CLOUD_PHYSICAL_DEVICE / OWNER_PHYSICAL_DEVICE:
- Device/model and Android/API version:
- Host applications and versions:
- Fresh install / IME activation and selection / upgrade and data preservation:
- Test cases, expected behavior, actual behavior and evidence:
- Offline/online, permission-denial, lifecycle and privacy checks:
- Hardware-specific gates: PASS / NOT_REQUIRED / BLOCKED:
- If NOT_REQUIRED, explain why no hardware-specific requirement applies:
- If a hardware-specific gate applies, identify the physical-device evidence. Emulator-only evidence cannot satisfy it.

## Delegated technical acceptance decision

- Decision: ACCEPTED / REJECTED / BLOCKED
- Decision type: DELEGATED_TECHNICAL_ACCEPTANCE
- Actual executing agent identity (not a generic placeholder):
- Accepted at (ISO-8601 with timezone):
- Owner authorization reference: Sentinel_b350c21d3a588191bc0f09b5f9a15ba0
- Candidate SHA:
- Successful workflow URL (must target this repository and candidate SHA):
- APK SHA-256:
- Phase evidence path:
- Runtime evidence path:
- Runtime environment class and device/model:
- Hardware-gate result and rationale:
- Delegated decision JSON path: docs/hamam/evidence/Pxx/delegated-acceptance.json

The JSON decision record must exactly match the delegated_acceptance object in PHASE_STATUS.json. The agent must independently verify workflow success, APK bytes/hash/signature, runtime evidence and actual agent identity before recording ACCEPTED.

This is the delegated agent's evidence-backed technical decision under the owner's standing authorization. It is not an owner approval of the specific candidate and does not imply that the owner personally tested it.

## Final gate checklist

| Requirement or original feature | Expected behavior | Test / evidence | Actual result | PASS/FAIL/BLOCKED |
|---|---|---|---|---|
| Fill every applicable requirement bullet | | | | |
| Preserve all accepted predecessor functionality | | | | |
| Full build, tests, Lint and security gates | | | | |
| APK integrity and runtime verification | | | | |
| Hardware-specific requirements, if applicable | | | | |

## Next eligible action

- Phase status: PENDING / IN_PROGRESS / BLOCKED / AWAITING_DELEGATED_ACCEPTANCE / PASS
- Delegated decision record and ledger commit:
- Next eligible phase (only after valid PASS; otherwise current phase):

## Structured evidence contract (schema 2)

The acceptance JSON object uses exactly these keys:
`decision`, `decision_type`, `agent_identity`, `accepted_at`, `authorization_reference`, `candidate_sha`, `successful_run_url`, `apk_sha256`, `phase_evidence_path`, `runtime_evidence_path`, `runtime_environment`, `device_model`, `android_api`, `hardware_gate`, `hardware_rationale`, `decision_record_path`.

For a PASS ledger entry, decision is ACCEPTED, decision_type is DELEGATED_TECHNICAL_ACCEPTANCE, and agent_identity identifies the authorized accepting agent (ChatGPT DOT). Use a timezone-aware timestamp, actual SHA/run/hash, and separate tracked evidence files under the same phase directory. The runtime evidence JSON uses exactly `candidate_sha`, `apk_sha256`, `runtime_environment`, `device_model`, `android_api`, `hardware_gate`, `hardware_rationale`, `result`, and `test_evidence_paths` (nonempty list of distinct tracked test logs/reports under that phase directory). Runtime metadata must match the decision, and result must be PASS. Use a positive integer Android API level. The runtime JSON, phase evidence report and delegated acceptance JSON are distinct files. Do not use the authorization record, placeholders or synthetic fixtures as actual test evidence. For hardware_gate=NOT_REQUIRED, substantiate the absence of a hardware-specific requirement; for PASS supply physical-device evidence. CI only validates the structural contract; it does not establish that the reported facts are true.
