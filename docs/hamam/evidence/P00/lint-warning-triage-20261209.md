# P00 accessibility lifecycle fix and Lint warning triage

Task HK-P00-T001-LINT-RUNTIME-RECOVERY-20261209, V1.0, R01/R10–R12. Parent 583d465e512b2f156bd63d17d40f01d13b8112fb. Main 25cadab13e12c0d26806567af8715bb6e3924884. P00 BLOCKED; PR #2 draft. AI-assisted owner-fork work; no upstream contribution. Concurrent Asturian/Scottish Gaelic recovery preserved in full. No duplicate translation changes.

Actual Lint XML, artifact 16221807013, identified StaticFieldLeak in AccessibilityUtils and RichInputMethodManager. LatinIME.java calls AccessibilityUtils.init(this) on the IME service, and the process-lifetime singleton retains the service strongly with no release in onDestroy. Retain application context strongly, IME context weakly for localized resources, use application context for both system managers, and fall back to application context when the weak reference clears. Password obscuring, resource selection for live service, settings, permissions and signing unchanged. Exact new blob 04a90c54a280e12f042beff626e5326cb3cb3274; original immutable blob bb404a6da4b484b8cd3d49e7f4568a81f59fc1e4. Governance exact-blob authorization and tamper fixtures updated. Android regression and memory/lifecycle runtime measurement pending. RichInputMethodManager.init(this) is invoked from App.kt (Application); other callers and lifecycle still require review. No blanket suppression.

## Independent evidence
Local kotlinc + loopback HTTP server test of copied internal-link checker logic from 8267dd48c198546d3b57d4a8ad5e849cc0b8183f: 11/11 passed (file anchor, directory, transient 500, persistent 503 rejection, 404 rejection, 403 rejection, missing path, out-of-range anchor, reversed range, directory anchor, path escape). Not the Android suite.

Actual prior APK artifact 16222121455: independently computed APK SHA-256 8a2cf13ac2e28a16e05dd263b4a0cb80161dd0fabcb38bf703ab046f208d0650 matches CI; 22456433 bytes; ZIP CRC verified. Local jarsigner verified JAR signature but reported self-signed test certificate, missing timestamp and archive-stream consistency warnings. CI apksigner v1/v2/v3 and zipalign passed; local Android apksigner unavailable. Source SHA e0daf3eb49baecd995583ac338c266973fe75dd5 verified PR test merge of main and 5ea4c7927716113174930135fc811c95b0958147. Not this candidate; no acceptance. Manifest report: helium314.keyboard, 4.2/4201, min API21 target API37, four ABI families; READ_CONTACTS inherited, no INTERNET listed. 18 bundled dictionaries, including en-GB/en-US, no bundled Arabic dictionary in inspected baseline. Actual install, privacy, typing, accessibility and performance unverified.

## Pre-fix inventory and initial triage (per variant)
- StaticFieldLeak 2: one service retention corrected in source; Application initializer reviewed for second.
- UnsafeDynamicallyLoadedCode 1: optional app-private library, checksum validation and Nouserlib exclusion observed; verify import provenance, checksum override and runtime.
- InlinedApi 2: hinge feature gate and NO_HAPTICS constant; API21 runtime review.
- DuplicateIncludedIds 1: emoji and clipboard bottom row; check lookup scope.
- ContentDescription 5: two clipboard images, gathering indicator, resize and drag handles; review semantics before localized labels.
- InconsistentArrays 1: tablet override intentionally empty per XML comment; verify touch behavior.
- PrivateResource 1: autofill drawable dependency; review supported replacement.
- ConfigurationScreenWidthHeight 2, AppBundleLocaleChanges 1, LocalContextResourcesRead 5: configuration, locale and responsive runtime checks.
- CustomViewStyleable 3: naming convention; verify inflation.
- AndroidGradlePluginVersion 1, GradleDependency 3, NewerVersionAvailable 4: pinned dependency/security review, no unapproved upgrade.
- NotifyDataSetChanged 3: profile clipboard and emoji lists.
- Untranslatable 7, UnusedTranslation 2, Typos 3: language-specific review; preserve translations.
- UnusedAttribute 30, UnusedResources 18: check SDK fallbacks and indirect references before removal.
- SuspiciousImport 1, UseCompoundDrawables 1, MergeRootFrame 1, WrongCommentType 1, TrimLambda 1 hint: source/style/layout review.

All 99 warnings and one hint inventoried, not closed. No suppression or final disposition. Ten full locales remain (680 expected missing pairs), pending actual CI reports. Historical AOSP Assamese TalkBack source located in Gitiles diff b5baa478d368abdd1cf1c6e70f40a03d454af030; corresponding GitHub mirror fetch failed 404; do not import unverified source. No phase acceptance, merge, release, or future-phase implementation.
