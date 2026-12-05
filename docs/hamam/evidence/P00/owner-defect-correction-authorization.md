# P00 defect correction — owner authorization
Date: 2026-12-06 (current session). Phase P00 / task HK-P00-T001 / plan V1.0.
Reviewed main: 8664fee38c258cfea9da70893bcee09a45f99e5a. Immutable baseline reference: 0c60dffb03a4e2e7a37cb82210f5299f93c03979.
Source: explicit owner message in project conversation, headed "HAMAM KEYBOARD — OWNER AUTHORIZATION".
## Owner's authorization (verbatim)
I authorize the correction of verified inherited HeliBoard defects within Phase P00, subject to the following mandatory conditions:
- Resolve the root causes of all verified test failures.
- Complete missing translations accurately while preserving all original languages.
- Resolve all verified Lint errors.
- Investigate every Lint warning and correct confirmed security, memory, compatibility, accessibility and stability defects.
- Preserve all original application features and intended behavior.
- Preserve the original keyboard appearance.
- Preserve the original toolchain and dependency versions.
- Do not suppress errors, weaken tests or conceal defects.
- Do not introduce new product features.
- Preserve the clean baseline-v4.2 reference.
- Document every defect, modification, technical justification and verification result.
- Review the complete approved project specification before every task.
- Verify Build #7 results before initiating further corrective builds.
- Obtain separate owner approval for changes outside this authorized scope.

Continue Phase P00 recovery until all mandatory acceptance requirements have passed.

This authorization permits defect correction only. It does not constitute Phase P00 acceptance or authorization to begin Phase P01.

Mandatory engineering priorities:
1. Stability.
2. Typing speed.
3. Feature quality.
4. Resource optimization.

## Entry verification and controls
Six mandatory documents, upstream licenses and AI_USAGE, prior attempt evidence reviewed at the stated SHA. Requirements R01 baseline inventory and R10–R12. P00 BLOCKED; all later phases PENDING, acceptance fields null. No change to main or baseline in this record. Build #7 run 47568882060 (https://github.com/hamamalquradi-afk/Hamam-Keyboard/actions/runs/47568882060) was still in progress at verification; governance, JDK provisioning, SDK and NDK, task discovery and compilation successful, original unit suite running. No final test/lint/APK conclusions.
Record-only branch p00-owner-authorization created to preserve authorization without triggering a subsequent main build. Main governance currently restricts P00 source changes: future authorized defect corrections must be individually evidenced and narrowly permitted by reviewed paths/diffs; preserve all phase order, test, lint and acceptance gates. Integrate this record with the next reviewed correction after actual Build #7 results. No approval to waive tests, change plan requirements, release APK, or start P01.
Remaining: review complete Build #7 reports; reproduce root causes; review each warning; accurate translation and verified defect patches only, regression tests, complete clean CI, APK metadata/signature/hash, feature inventory, physical device/security/privacy/performance checks, owner acceptance. Any unmet requirement remains BLOCKED. No unapproved toolchain or dependency changes. AI assistance disclosed; no upstream contribution.
