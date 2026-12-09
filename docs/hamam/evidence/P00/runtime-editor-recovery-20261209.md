# P00 runtime editor compiler and packaging recovery — 2026-12-09

Task: HK-P00-T001-RUNTIME-HARNESS-FINAL-CLOSURE-20261209; plan V1.0; requirements R01, R10–R12.
Starting head: 0724a760b0d222591761294032fac35679aca6aa; main: 25cadab13e12c0d26806567af8715bb6e3924884.
Scope: synthetic API 35 emulator harness only; preserve product, assertions, baseline refs, dependencies, signing policy, and P00 BLOCKED.

Canonical run [48309513227](https://github.com/hamamalquradi-afk/Hamam-Keyboard/actions/runs/48309513227), failed job 148322804951: PulseAudio installed, emulator/KVM/boot, candidate install and IME selection reached; editor javac fails at lambda with missing metafactory. Diagnostic run 48309513095 passed. Lint and final acceptance failed. Reports artifact 16290076369; unaccepted APK artifact 16291506118.

Correction: replace two lambdas with explicit Android listener and Runnable, compile with existing Android API stubs and source/target 8; package all compiled classes in a JAR for D8, check class inventory, require DEX output, verify probe alignment/signature and record probe hash and installation. Retain visibility, orientation, network, denied contacts, crash and smoke assertions. Added compiler and packaging checks are harness checks, not additional product unit tests. No new dependency or product change. AI-assisted modification confined to owner fork.

Status at authoring: IMPLEMENTED in proposed change; actual Android compiler/D8/installation/smoke verification PENDING new CI. No claims of successful runtime, full typing coverage, Lint/translation completion or acceptance. Keep PR #2 draft and P00 BLOCKED.
