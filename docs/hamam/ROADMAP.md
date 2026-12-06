# HAMAM KEYBOARD — DEVELOPMENT ROADMAP V1.0
Normative companion: MASTER_SPEC.md and PHASE_GATES.md. P00–P13 fixed order. All security, privacy, licensing and performance rules apply from P00 onward. No parallel future-phase implementation. Each phase may have small tasks but cannot close until ALL assigned requirements pass and the delegated agent records evidence-backed technical acceptance under the owner's recorded authorization. All prior regression tests rerun on each candidate. Versions are project version names; monotonic versionCode established P01. P00 uses upstream version 4.2 for baseline only.

| Phase | Version | Scope | Requirement IDs |
|---|---|---|---|
| P00 | Baseline | Reproducible original build and project foundation | R01 inventory, R10–R12 |
| P01 | 0.1.0 | Brand, package, signing, foundation | R01 identity, R10–R12 |
| P02 | 0.2.0 | Settings redesign, appearance and profiles | R01 settings, R02 |
| P03 | 0.3.0 | Typing, gestures, core input | R03 |
| P04 | 0.4.0 | Dictionaries, hybrid suggestions and correction | R04 |
| P05 | 0.5.0 | Toolbar and suggestion strip | R05 |
| P06 | 0.6.0 | Clipboard and shortcuts | R06 |
| P07 | 0.7.0 | Hybrid voice dictation | R07 |
| P08 | 0.8.0 | PC/programming layouts, emoji, symbols, text tools | R08, R02 templates |
| P09 | 0.9.0 | Backup, restore, optional encrypted sync | R09 |
| P10 | 0.10.0 | Comprehensive security/privacy audit and fixes | R10 |
| P11 | 0.11.0 | Performance and full regression | R11 |
| P12 | 1.0.0-RC1 | Release candidate | R01–R12 |
| P13 | 1.0.0 | Stable release | R01–R12 |
| Future | 2.0.0 | Hamam AI, separate plan | R13 deferred |

## P00 — baseline
Entry: original fork and pinned baseline, plan in main. Verify reference branch SHA, clean source diff (only governance docs allowed), upstream build configuration, dependencies, workflows, license and existing tests. Inventory every original setting/feature/layout/tool and record defaults and regression cases. Enable Actions if fork settings require owner action. Establish clean CI build with actual SDK/NDK/JDK requirements; preserve upstream behavior. Create versioned baseline APK, hash, signature verification and CI evidence. Validate installation, IME activation, Arabic/English, offline behavior, gesture-delete, spacebar cursor, clipboard, settings and representative original functions in a supported cloud Android environment. Record whether each result came from an emulator or cloud-hosted physical device. Cloud testing replaces routine owner-run checks only when it demonstrates the same criteria; emulator evidence is not physical-device evidence, and hardware-specific gates remain BLOCKED without equivalent physical-device proof. Establish baseline latency/resource/size data and device matrix. Implement/check CI governance validation and obtain branch/ruleset controls where available; record blockers. Do not start branding until P00 accepted. Foundation commit exists, but build and acceptance are pending.

## P01 — identity and foundation
Entry: P00 PASS with a complete delegated technical acceptance record under the recorded owner authorization. Brand app in both languages, icon, launcher and IME label, About/license attribution, package identity independent from upstream, consistent namespace where needed without risky rewrite. Decide and freeze applicationId and signing (owner-approved, securely stored, stable across P01–P13), version codes, artifact naming, CI release build and migration policy. Test co-installation with original, install/enable/input, upgrade between two same-signer builds, version and certificate. All original features regression; preserve baseline branch. No unrelated feature implementation.

## P02 — settings and appearance
Redesign full settings hierarchy, Arabic RTL/English, accessibility, search, description, light/dark/system, live preview and per-section reset. Map every original preference to new UI and migrate without loss. Implement all R02 appearance options and ready profiles/custom profiles with switch/import/export; PC-specific templates delivered in P08. Test every control actually changes persisted behavior; rotation, screen sizes, original defaults, upgrade and malformed import. No placeholders for later phases; expose only functioning controls and retain current originals.

## P03 — typing and gestures
Preserve and improve input pipeline, direct editor composing/commit, rapid input, adjacent key accuracy, multilingual cursor/selection, swipe-delete, spacebar cursor, configurable gestures/hold/repeat/sound/vibration and safe undo. Test scripted rapid typing with zero dropped chars; cursor, deletion, mixed Unicode, focus switches, orientation, long-press, original gesture/glide and offline. Measure input latency versus baseline, no regressions.

## P04 — dictionaries and prediction
Build licensed expanded Arabic/English dictionaries into APK; dialects, domains, names, phrases, learning, personal dictionary, management, ranking, autocorrect and hybrid prediction, with privacy gates. Compare candidate data/providers and obtain owner approval; inventory counts/licenses/checksums. Validate fresh offline install without downloads, multilingual/corpus benchmarks, correction undo, personal learning and deletion, sensitive/incognito suppression, opt-in cloud and timeout/fallback. Measure latency/memory/size. Do not hide missing coverage or claim unavailable providers work.

## P05 — bars
Implement both dual and merged modes, all R05 settings and original tools, 3–20 candidates, auto/manual fit, size/height/scroll, reordering and persistence, tools that exist in current build. Test switching idle/typing, RTL, long words, narrow screens, correct candidate commits, toolbar ordering/hiding/reset, no flicker/latency. Future tools integrated in owning phase, no dead buttons. All prior tests.

## P06 — clipboard/phrases
Implement R06, encrypted durable unlimited-by-policy storage, PIN/biometric, paging/indexing, folders/colors/favorites/search/edit/dedup/links/images, import/export and sensitive controls; shortcut expansions and triggers, dynamic variables, cursor placement, usage, clipboard integration. Test restart, storage-full, long text, large dataset (record volume), duplicate behavior, image permission handling, deletion, search latency, wrong PIN, denied access, privacy and upgrade. Verify exact paste and expansion without data loss.

## P07 — voice
Implement R07 actual local and approved cloud/hybrid engines; capture and live editor output with robust session state, silence handling, continuous mode, dialect/English/mixed language, punctuation, user edits, noise, mic lifecycle and privacy. Test offline and online real speech (recorded fixture where consented; manual on-device), long sessions and pauses, switch apps, edit during dictation, cancel, denied mic, interruptions/network failure, provider limits, no duplicates, no recording retained. Quantify word error rate and response delay on representative speech. Block if required mode not functioning.

## P08 — PC, programming, emoji and text tools
Deliver every R08 template preinstalled and R02 integration, all keys and symbols, proper modifier dispatch/locking/release, real editing fallback, custom sequences, math/emoji/decorations and all V1 text tools. Build compatibility matrix for Android native fields, browser/web fields, messaging, Termux/shell, RDP/VNC and selected code editor: app versions, keys, expected/actual result, limitations. Mandatory select-all/copy/cut/paste/undo/redo where supported; terminal Ctrl+C interrupt vs copy, Tab, navigation and modifier state. Test each template, custom import/export, first install, orientation, long presses, paired punctuation, emoji search, translation real provider/offline support where planned, diacritics and text conversion. No claim that OS-reserved keys work everywhere. Resolve unsupported cases explicitly with owner before gate.

## P09 — backup and sync
Implement all R09 categories, encrypted local automatic/manual backups, selective/full restore, key handling and optional E2EE cloud provider (owner approval first). Test upgrade/migration of all previous features, full/partial restore, wrong password/corrupted archive, versioning, interrupted/atomic restore, sync two devices, concurrent edits/conflicts/deletes, offline retries, disable controls, no plaintext or API secrets by default. No mandatory cloud account; no V2 AI UI.

## P10 — security
Audit all manifests, data flows, storage/crypto, Keystore, backup/sync, logs, cloud consent, incognito and known sensitive fields, privacy center/delete/export and no unnecessary permissions/trackers. Threat model, license/SBOM/secret/dependency scans, test with revoked permissions, local-only blocked traffic and network observation, lock bypass tests and invalid imports. Fix vulnerabilities and retest. No unresolved critical/high findings; no unapproved lower findings that undermine requirements. No waiver by implementer.

## P11 — performance
Benchmark R11 versus P00 and previous accepted phase on representative devices. Measure input p95 target <16 ms, suggestions <100 ms, warm open <300 ms, normal clipboard <200 ms with documented methodology, p50/p95/p99, memory/CPU/battery/network/APK/install sizes and stress/ANR/leak tests. Optimize without feature regression. Test large dictionaries/clipboard, prolonged typing/voice, low RAM and offline fallback. Report actual measurements and evidence. Zero lost chars/crashes/ANRs in acceptance suite. Run ALL regression and security tests. Do not waive targets silently.

## P12 — RC1
Freeze scope; clean reproducible candidate build, full requirement-to-test matrix R01–R12 and original feature inventory, full physical-device/host compatibility/upgrade/offline/online/security/performance tests; license and distribution compliance, signed APK hash, release notes, rollback instructions. Review open defects, confirm no Hamam AI, and complete evidence-backed delegated technical acceptance of the release candidate. No new features. Any defect reopens relevant gate and all affected later gates.

## P13 — stable
Only after RC1 accepted. Release metadata/version change and approved fixes only; rebuild exact final source, rerun all relevant automated and phone tests, verify release signer and hash, installation/update, data preservation, publish the signed stable APK with source/license obligations and release notes in the current repository under the delegated final-release authority, archive evidence and recovery point. The delegated agent records the final technical release decision; existing signing, credential, licensing and paid-service safeguards remain unchanged. V2 requires separate approval; no automatic transition.
