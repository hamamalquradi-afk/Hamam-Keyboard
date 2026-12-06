# Owner Delegated Engineering and Technical Acceptance Authorization

Authorization reference: `Sentinel_b350c21d3a588191bc0f09b5f9a15ba0`
Authorized agent: `ChatGPT DOT`
Authorized on: `2026-12-06`
Repository: `hamamalquradi-afk/Hamam-Keyboard`
Approved plan: `V1.0`
Scope: `P00–P13`, within the already approved V1.0.0 product specification.

## Source and meaning

Source: explicit owner instruction delivered directly to ChatGPT DOT on 2026-12-06. This record registers the owner's standing delegation of engineering and technical acceptance authority. It is not acceptance of any phase, candidate, build, APK, or release.

This authorization is not acceptance of any phase, candidate, build, APK, or release.

## Delegated authority

The owner delegates to ChatGPT DOT, within the approved V1.0 scope:

- Engineering and architecture decisions needed to implement the approved specification.
- Source-code, documentation, build-configuration and CI changes within the approved scope.
- Defect correction, refactoring, test creation and test repair without weakening intended assertions.
- Build and CI execution, dependency/toolchain diagnosis within existing safeguards, and release-candidate generation.
- Automated, emulator-based and cloud-hosted physical Android runtime testing.
- Independent technical review of implementation and actual acceptance evidence.
- Evidence-backed technical acceptance of completed phases.
- Sequential phase progression only after every applicable gate passes.
- Final technical acceptance and verified V1.0.0 release preparation/publication under the existing signing and repository controls.

Routine owner sign-off is not required for each engineering decision, completed task, phase acceptance or final technical release within this delegation. Each phase acceptance must be a separate, evidence-backed decision by the executing agent, recorded under its actual identity. Do not impersonate the owner or record a delegated decision as an owner approval.

## Runtime testing and device evidence

Validated cloud testing may replace routine owner-run testing only where it demonstrates the same acceptance criteria. Every runtime record must clearly identify its environment as an Android emulator, cloud-hosted physical device, or owner physical device, and include the device/model and Android/API version.

An emulator is not a physical device and must never be represented as one. Emulator evidence can satisfy software-level tests only. A hardware-specific gate remains BLOCKED whenever equivalent physical-device proof is unavailable. Cloud-hosted physical-device testing may satisfy the equivalent physical-device criteria when the evidence demonstrates that it did.

## Unchanged safeguards and limits

This delegation does not amend product scope, requirements, phase order, technical acceptance criteria, toolchain/dependency constraints, branch/reference integrity, security/privacy requirements, signing configuration, licensing obligations, upstream contribution policy, or CI protections.

Separate owner approval remains required for:
- Product-scope changes or deviations from the approved V1.0 specification.
- Provider/service selection or changes where MASTER_SPEC.md requires owner approval.
- Paid services, subscriptions, external financial commitments, or new billable resources.
- Signing identity changes, private-key changes/rotation, or access to signing material not already authorized.
- Licensing deviations, new distribution obligations, or uncertain license compatibility.
- New credentials, account access, or permissions not already granted.

Never expose, log, commit or transmit credentials, private keys, API keys or recovery secrets. Do not create another repository, change repository visibility, rewrite history destructively, or submit AI-generated PRs/issues upstream. Keep all work in the existing owner fork. Existing release settings and signing safeguards remain unchanged.

## Acceptance record requirements

For each accepted phase, record a separate delegated decision containing:
- Decision type and outcome.
- Actual executing agent identity.
- ISO-8601 acceptance date/time including timezone.
- This exact authorization reference.
- Exact tested candidate commit SHA.
- Successful GitHub Actions workflow URL and exact head SHA.
- APK SHA-256 and signing verification evidence.
- Phase evidence path and runtime evidence path.
- Explicit runtime environment class, device/model and Android/API version.
- Hardware-gate result and rationale.
- Path to the structured delegated decision JSON.

The phase ledger and decision JSON must agree exactly. The delegated agent must independently inspect actual workflow conclusions, downloaded APK bytes and hashes, signature verification, runtime evidence and test results before accepting. CI may validate schema, metadata consistency, path containment, transition order and Git lineage; CI does not independently authenticate this owner instruction, the executing agent's identity, workflow outcome, APK bytes/hash or the truth of runtime evidence.

## Current phase status at authorization registration

P00 remains BLOCKED. P01–P13 remain PENDING. No candidate SHA, workflow, APK, phase evidence or runtime evidence is accepted by this authorization record. The authorization only changes who may make a later technical acceptance decision after the existing gates have genuinely passed.
