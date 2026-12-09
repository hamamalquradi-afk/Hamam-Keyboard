"""Synthetic fixtures; none of these records is acceptance evidence."""
import copy
import json
import unittest
import validate_phase_governance as v

BASE = v.MIGRATION_BASE
HEAD = "1" * 40
HASH = "2" * 64
PREFIX = "docs/hamam/evidence/P00/"
class FixtureRepo:
    def __init__(self):
        self.files = {v.AUTH: "Owner authority, not acceptance"}
        self.diffs = {BASE: set(v.GOV_PATHS), v.BASELINE: set(v.GOV_PATHS), HEAD: {v.LEDGER, PREFIX+"report.md", PREFIX+"runtime.json", PREFIX+"runtime-log.txt", PREFIX+"delegated-acceptance.json"}}
        self.refs = {"baseline-v4.2": v.BASELINE, "upstream-main-backup": v.BACKUP}
        self.parent = BASE
    def git(self, *args):
        if args == ("rev-parse", "HEAD^"):
            return self.parent
        raise AssertionError("Unexpected fixture git command: " + repr(args))
    def ref(self, name):
        return self.refs[name]
    def ancestor(self, sha, head="HEAD"):
        return sha in {BASE, v.BASELINE, HEAD}
    def blob(self, path, revision="HEAD"):
        if path == v.AUTH:
            return v.AUTH_BLOB
        return self.files[path]
    def changed(self, base):
        return self.diffs[base]
    def exists_at(self, path, revision):
        return path in self.files
    def read(self, path, revision=None):
        return self.files[path]
    def evidence(self, path, phase):
        v.require(isinstance(path, str) and path.startswith("docs/hamam/evidence/"+phase+"/") and ".." not in path.split("/") and path not in {v.AUTH, PREFIX+"owner-defect-correction-authorization.md"} and path in self.files and bool(self.files[path]), "Missing/unsafe fixture evidence")
        return self.files[path]

def ledger():
    return {"schema_version":2, "plan_version":"1.0", "baseline_sha":v.BASELINE, "active_phase":"P00",
            "foundation":"FORK_PINNED_AND_REFERENCE_BRANCHES_VERIFIED", "notes":"Synthetic governance fixture",
            "delegated_authority":copy.deepcopy(v.AUTHORITY),
            "phases":[{"id":p, "version":ver, "status":"BLOCKED" if i==0 else "PENDING",
                       **dict.fromkeys(v.FIELDS)} for i,(p,ver) in enumerate(zip(v.IDS,v.VERSIONS))],
            "deferred":["V2.0.0 Hamam AI"]}

def legacy(data):
    old = copy.deepcopy(data)
    old["schema_version"] = 1
    del old["delegated_authority"]
    for p in old["phases"]:
        del p["delegated_acceptance"]
        p["owner_approval"] = None
    return old

class EventBaseResolutionTests(unittest.TestCase):
    def setUp(self):
        self.repo = FixtureRepo()
    def resolve(self, base, event, ref="refs/heads/p00/hk-p00-t001-gov-20261207", created=""):
        return v.resolve_base_sha(base, event, ref, created, self.repo)
    def test_new_branch_creation_uses_pinned_migration_base(self):
        self.assertEqual(self.resolve("0"*40, "push", created="true"), v.MIGRATION_BASE)
    def test_new_branch_creation_wrong_branch_rejected(self):
        with self.assertRaisesRegex(ValueError, "authorized governance branch"):
            self.resolve("0"*40, "push", ref="refs/heads/p00/other", created="true")
    def test_new_branch_creation_requires_push_event(self):
        with self.assertRaisesRegex(ValueError, "only valid for push"):
            self.resolve("0"*40, "pull_request", created="true")
    def test_new_branch_creation_requires_zero_before_sha(self):
        with self.assertRaisesRegex(ValueError, "all-zero before SHA"):
            self.resolve(v.MIGRATION_BASE, "push", created="true")
    def test_new_branch_creation_requires_true_created_flag(self):
        with self.assertRaisesRegex(ValueError, "Missing or malformed"):
            self.resolve("0"*40, "push", created="false")
    def test_new_branch_creation_rejects_malformed_created_flag(self):
        with self.assertRaisesRegex(ValueError, "Malformed GitHub event.created"):
            self.resolve("0"*40, "push", created="yes")
    def test_new_branch_creation_rejects_missing_created_flag(self):
        with self.assertRaisesRegex(ValueError, "Missing or malformed event base SHA"):
            self.resolve("0"*40, "push")
    def test_missing_event_name_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing or unsupported GitHub event"):
            self.resolve(v.MIGRATION_BASE, "")
    def test_new_branch_creation_requires_pinned_base_ancestry(self):
        self.repo.ancestor = lambda sha, head="HEAD": False
        with self.assertRaisesRegex(ValueError, "Pinned migration base is not an ancestor"):
            self.resolve("0"*40, "push", created="true")
    def test_normal_push_uses_explicit_before_sha(self):
        self.assertEqual(self.resolve(v.MIGRATION_BASE, "push", created="false"), v.MIGRATION_BASE)
    def test_normal_push_rejects_missing_before_sha(self):
        with self.assertRaisesRegex(ValueError, "Missing or malformed event base SHA"):
            self.resolve("", "push", created="false")
    def test_normal_push_rejects_malformed_before_sha(self):
        with self.assertRaisesRegex(ValueError, "Missing or malformed event base SHA"):
            self.resolve("not-a-sha", "push", created="false")
    def test_normal_push_rejects_zero_before_without_creation_event(self):
        with self.assertRaisesRegex(ValueError, "Missing or malformed event base SHA"):
            self.resolve("0"*40, "push", created="false")
    def test_normal_push_rejects_unrelated_base(self):
        with self.assertRaisesRegex(ValueError, "not an ancestor"):
            self.resolve("3"*40, "push", created="false")
    def test_pull_request_uses_explicit_base_sha(self):
        self.assertEqual(self.resolve(v.MIGRATION_BASE, "pull_request", ref="refs/pull/1/merge"), v.MIGRATION_BASE)
    def test_pull_request_rejects_missing_base_sha(self):
        with self.assertRaisesRegex(ValueError, "Missing or malformed event base SHA"):
            self.resolve("", "pull_request", ref="refs/pull/1/merge")
    def test_manual_dispatch_preserves_verified_parent_fallback(self):
        self.assertEqual(self.resolve("", "workflow_dispatch"), BASE)
    def test_manual_dispatch_rejects_invalid_parent(self):
        self.repo.parent = "not-a-sha"
        with self.assertRaisesRegex(ValueError, "no valid parent commit"):
            self.resolve("", "workflow_dispatch")
    def test_manual_dispatch_rejects_malformed_explicit_base(self):
        with self.assertRaisesRegex(ValueError, "Malformed manual-dispatch base SHA"):
            self.resolve("not-a-sha", "workflow_dispatch")
    def test_unsupported_event_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported GitHub event"):
            self.resolve(v.MIGRATION_BASE, "schedule")


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.repo = FixtureRepo()
        self.data = ledger()
        self.old = legacy(self.data)
    def check(self):
        return v.validate(self.data, self.old, self.repo, BASE)
    def reject(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            self.check()
    def candidate(self):
        self.old = ledger()
        self.old["phases"][0]["status"] = "AWAITING_DELEGATED_ACCEPTANCE"
        p = self.data["phases"][0]
        p.update(status="PASS", accepted_sha=HEAD, successful_run_url="https://github.com/hamamalquradi-afk/Hamam-Keyboard/actions/runs/123", apk_sha256=HASH, evidence_path=PREFIX+"report.md")
        d = {"decision":"ACCEPTED", "decision_type":"DELEGATED_TECHNICAL_ACCEPTANCE", "agent_identity":"ChatGPT DOT",
             "accepted_at":"2026-12-07T01:00:00+03:00", "authorization_reference":v.AUTH_REF, "candidate_sha":HEAD,
             "successful_run_url":p["successful_run_url"], "apk_sha256":HASH, "phase_evidence_path":p["evidence_path"],
             "runtime_evidence_path":PREFIX+"runtime.json", "runtime_environment":"CLOUD_PHYSICAL_DEVICE", "device_model":"Synthetic fixture device",
             "android_api":35, "hardware_gate":"PASS", "hardware_rationale":"Synthetic fixture only", "decision_record_path":PREFIX+"delegated-acceptance.json"}
        p["delegated_acceptance"] = d
        self.data["active_phase"] = "P01"
        self.repo.files[p["evidence_path"]] = "Synthetic report, not real acceptance evidence"
        self.repo.files[PREFIX+"runtime-log.txt"] = "Synthetic test output only"
        self.sync_decision()
        return d
    def sync_decision(self):
        d = self.data["phases"][0]["delegated_acceptance"]
        self.repo.files[d["decision_record_path"]] = json.dumps(d)
        self.repo.files[d["runtime_evidence_path"]] = json.dumps({**{k:d[k] for k in v.RUNTIME_KEYS-{"result","test_evidence_paths"}}, "result":"PASS", "test_evidence_paths":[PREFIX+"runtime-log.txt"]})
    def test_valid_migration(self):
        self.assertEqual(self.check(), ("P00", True))
    def test_migration_state_change(self):
        self.data["phases"][0]["status"] = "IN_PROGRESS"
        self.reject("Migration changed phase state")
    def test_authorization_ref(self):
        self.data["delegated_authority"]["authorization_reference"] = "forged"
        self.reject("Invalid delegated authority")
    def test_authority_limit(self):
        self.data["delegated_authority"]["limits"]["credentials_must_not_be_exposed_or_committed"] = 1
        self.reject("Invalid delegated authority")
    def test_scope_diff(self):
        self.repo.diffs[BASE].add("app/build.gradle.kts")
        self.reject("non-governance")
    def test_refs(self):
        self.repo.refs["baseline-v4.2"] = HEAD
        self.reject("Reference branch changed")
    def test_valid_acceptance_structure(self):
        self.candidate()
        self.assertEqual(self.check(), ("P01", False))
    def test_missing_decision(self):
        self.candidate()
        self.data["phases"][0]["delegated_acceptance"] = None
        self.reject("Invalid|invalid delegated decision")
    def test_wrong_agent(self):
        self.candidate()["agent_identity"] = "Unknown agent"
        self.reject("Unauthorized accepting")
    def test_emulator_hardware(self):
        self.candidate()["runtime_environment"] = "ANDROID_EMULATOR"
        self.sync_decision()
        self.reject("Emulator cannot")
    def test_bad_date(self):
        self.candidate()["accepted_at"] = "2026-12-07"
        self.reject("Invalid acceptance timestamp")
    def test_mismatched_record(self):
        self.candidate()
        self.repo.files[PREFIX+"delegated-acceptance.json"] = "{}"
        self.reject("Decision record does not match")
    def test_missing_runtime_log(self):
        self.candidate()
        del self.repo.files[PREFIX+"runtime-log.txt"]
        self.reject("Missing/unsafe")
    def test_wrong_runtime_sha(self):
        self.candidate()
        r = json.loads(self.repo.files[PREFIX+"runtime.json"])
        r["candidate_sha"] = "3"*40
        self.repo.files[PREFIX+"runtime.json"] = json.dumps(r)
        self.reject("Runtime/decision mismatch")
    def test_direct_acceptance(self):
        self.candidate()
        self.old["phases"][0]["status"] = "BLOCKED"
        self.reject("PASS requires prior")
    def test_later_phase(self):
        self.data["phases"][1]["status"] = "IN_PROGRESS"
        self.reject("Later phase started")
    def test_candidate_diff(self):
        self.candidate()
        self.repo.diffs[HEAD].add("app/src/main/AndroidManifest.xml")
        self.reject("Code or configuration changed")
    def test_unaccepted_metadata(self):
        self.data["phases"][0]["apk_sha256"] = HASH
        self.reject("Unaccepted phase contains")
    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            v.load_json('{"status":"BLOCKED","status":"PASS"}')
    def test_real_path_containment(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            repo = v.Repo(Path(tmp))
            with self.assertRaisesRegex(ValueError, "Evidence outside"):
                repo.evidence(PREFIX+"../P01/log.txt", "P00")
    def test_p00_app_restriction(self):
        self.repo.diffs[v.BASELINE].add("app/src/main/AndroidManifest.xml")
        self.reject("Unapproved P00 application")
    def test_emulator_nonhardware(self):
        d = self.candidate()
        d.update(runtime_environment="ANDROID_EMULATOR", hardware_gate="NOT_REQUIRED")
        self.sync_decision()
        self.assertEqual(self.check(), ("P01", False))


class P00ReviewedSubtypeTests(unittest.TestCase):
    def setUp(self):
        self.repo = FixtureRepo()
        self.repo.diffs[v.BASELINE] = {v.P00_API21_SUBTYPE_PATH}
        self.repo.files[v.P00_DEFECT_AUTH] = v.P00_DEFECT_AUTH_BLOB
        self.base_entry = f"100644 blob {v.P00_API21_SUBTYPE_BASELINE}\t{v.P00_API21_SUBTYPE_PATH}"
        self.head_entry = f"100644 blob {v.P00_API21_SUBTYPE_REVIEWED}\t{v.P00_API21_SUBTYPE_PATH}"
        self.repo.git = self.ls_tree

    def ls_tree(self, *args):
        if args == ("ls-tree", v.BASELINE, "--", v.P00_API21_SUBTYPE_PATH):
            return self.base_entry
        if args == ("ls-tree", "HEAD", "--", v.P00_API21_SUBTYPE_PATH):
            return self.head_entry
        raise AssertionError("Unexpected fixture git command: " + repr(args))

    def test_reviewed_regular_file_and_unchanged_authorization(self):
        v.validate_p00(self.repo)

    def test_different_subtype_content_is_rejected(self):
        self.head_entry = self.head_entry.replace(v.P00_API21_SUBTYPE_REVIEWED, "3" * 40)
        with self.assertRaisesRegex(ValueError, "Unapproved P00 subtype change"):
            v.validate_p00(self.repo)

    def test_deleted_subtype_file_is_rejected(self):
        self.head_entry = ""
        with self.assertRaisesRegex(ValueError, "Unapproved P00 subtype change"):
            v.validate_p00(self.repo)

    def test_subtype_mode_change_is_rejected(self):
        self.head_entry = self.head_entry.replace("100644", "100755")
        with self.assertRaisesRegex(ValueError, "Unapproved P00 subtype change"):
            v.validate_p00(self.repo)

    def test_changed_authorization_is_rejected(self):
        self.repo.files[v.P00_DEFECT_AUTH] = "3" * 40
        with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
            v.validate_p00(self.repo)

    def test_missing_authorization_is_rejected(self):
        del self.repo.files[v.P00_DEFECT_AUTH]
        with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
            v.validate_p00(self.repo)

    def test_unrelated_change_alongside_fix_is_rejected(self):
        self.repo.diffs[v.BASELINE].add("app/src/main/AndroidManifest.xml")
        with self.assertRaisesRegex(ValueError, "Unapproved P00 application source change"):
            v.validate_p00(self.repo)

    def test_changed_baseline_entry_is_rejected(self):
        self.base_entry = ""
        with self.assertRaisesRegex(ValueError, "Unexpected immutable subtype baseline"):
            v.validate_p00(self.repo)


class P00ReviewedTextDefectTests(unittest.TestCase):
    def fixture(self, override=None, change_authorization=False):
        repo = FixtureRepo()
        repo.diffs[v.BASELINE] = set(v.P00_REVIEWED_TEXT_DEFECTS)
        repo.files[v.P00_DEFECT_AUTH] = "3" * 40 if change_authorization else v.P00_DEFECT_AUTH_BLOB
        def tree(cmd, revision, separator, path):
            assert (cmd, separator) == ("ls-tree", "--")
            original, reviewed = v.P00_REVIEWED_TEXT_DEFECTS[path]
            if override and (revision, path) == override[:2]:
                return override[2]
            return f"100644 blob {original if revision == v.BASELINE else reviewed}\t{path}"
        repo.git = tree
        return repo

    def test_exact_five_reviewed_entries(self):
        self.assertEqual(len(v.P00_REVIEWED_TEXT_DEFECTS), 11)
        v.validate_p00(self.fixture())

    def test_each_unreviewed_entry_is_rejected(self):
        for path in v.P00_REVIEWED_TEXT_DEFECTS:
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Unapproved P00 text defect change"):
                v.validate_p00(self.fixture(("HEAD", path, f"100644 blob {'2'*40}\t{path}")))

    def test_deleted_fixture_does_not_pass(self):
        paths = [p for p in v.P00_REVIEWED_TEXT_DEFECTS if "/src/test/" in p]
        self.assertEqual(len(paths), 2)
        for path in paths:
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Unapproved P00 text defect change"):
                v.validate_p00(self.fixture(("HEAD", path, "")))

    def test_authorization_cannot_be_replaced(self):
        with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
            v.validate_p00(self.fixture(change_authorization=True))

    def test_original_entry_must_match_baseline(self):
        path = next(iter(v.P00_REVIEWED_TEXT_DEFECTS))
        with self.assertRaisesRegex(ValueError, "Unexpected immutable P00 text baseline"):
            v.validate_p00(self.fixture((v.BASELINE, path, "")))

class P00ReviewedLayoutReferenceTests(unittest.TestCase):
    def fixture(self, altered=None, authorization=True):
        repo = FixtureRepo()
        repo.diffs[v.BASELINE] = set(v.P00_REVIEWED_LAYOUT_REFERENCES)
        if authorization:
            repo.files[v.P00_DEFECT_AUTH] = v.P00_DEFECT_AUTH_BLOB

        def tree(cmd, revision, separator, path):
            assert (cmd, separator) == ("ls-tree", "--")
            old, reviewed = v.P00_REVIEWED_LAYOUT_REFERENCES[path]
            if altered and (revision, path) == altered:
                return ""
            return f"100644 blob {old if revision == v.BASELINE else reviewed}\t{path}"

        repo.git = tree
        return repo

    def test_allow_only_two_exact_guides(self):
        self.assertEqual(set(v.P00_REVIEWED_LAYOUT_REFERENCES), {"README.md", "layouts.md"})
        v.validate_p00(self.fixture())

    def test_reject_changes_to_either_entry_in_baseline_or_candidate(self):
        for path in v.P00_REVIEWED_LAYOUT_REFERENCES:
            for rev, msg in ((v.BASELINE, "Unexpected immutable P00 layout reference baseline"),
                             ("HEAD", "Unapproved P00 layout reference change")):
                with self.subTest(rev=rev, path=path), self.assertRaisesRegex(ValueError, msg):
                    v.validate_p00(self.fixture((rev, path)))

    def test_original_defect_authority_required(self):
        with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
            v.validate_p00(self.fixture(authorization=False))


class P00TalkbackBatchTests(unittest.TestCase):
    def fixture(self, path, *, current_blob=None, baseline_present=False, authorized=True):
        repo = FixtureRepo()
        repo.diffs[v.BASELINE] = {path}
        repo.files[path] = "<resources>" + "".join(
            f'<string name="{k}">Synthetic fixture label</string>' for k in sorted(v.KEYS)
        ) + "</resources>"
        if authorized:
            repo.files[v.P00_DEFECT_AUTH] = v.P00_DEFECT_AUTH_BLOB
        original_exists = repo.exists_at
        repo.exists_at = lambda p, rev: baseline_present if (p, rev) == (path, v.BASELINE) else original_exists(p, rev)
        original_blob = repo.blob
        repo.blob = lambda p, rev="HEAD": (current_blob or v.P00_TALKBACK_22_PATHS[path]) if (p, rev) == (path, "HEAD") else original_blob(p, rev)
        return repo

    def test_exact_existing_locale_entries_are_allowed(self):
        self.assertEqual(len(v.P00_TALKBACK_22_PATHS), 22)
        for path in v.P00_TALKBACK_22_PATHS:
            with self.subTest(path=path):
                v.validate_p00(self.fixture(path))

    def test_mismatched_blob_and_baseline_overwrite_are_rejected(self):
        for path in v.P00_TALKBACK_22_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "Unapproved P00 TalkBack translation blob"):
                    v.validate_p00(self.fixture(path, current_blob="1" * 40))
                with self.assertRaisesRegex(ValueError, "Translation addition would replace baseline file"):
                    v.validate_p00(self.fixture(path, baseline_present=True))

    def test_missing_authority_and_unlisted_locale_are_rejected(self):
        path = next(iter(v.P00_TALKBACK_22_PATHS))
        with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
            v.validate_p00(self.fixture(path, authorized=False))
        with self.assertRaisesRegex(ValueError, "Unapproved P00 application source change"):
            v.validate_p00(self.fixture("app/src/main/res/values-af/strings-hamam-p00-talkback.xml"))


class P00TalkbackExtraTests(unittest.TestCase):
    def fixture(self, language, *, bad_argument=False, bad_blob=False, authorization=True):
        path, = [p for p, pair in v.P00_TALKBACK_EXTRA.items() if pair[0] == language]
        _, digest = v.P00_TALKBACK_EXTRA[path]
        keys = v.KEYS | v.P00_TALKBACK_BE_ADDITIONAL_KEYS if language == "be" else v.KEYS
        strings = []
        for k in sorted(keys):
            value = "Synthetic fixture"
            if k == "spoken_description_upper_case":
                value += '<xliff:g id="LOWER_LETTER">' + ("%d" if bad_argument else "%s") + "</xliff:g>"
            strings.append(f'<string name="{k}">{value}</string>')
        repo = FixtureRepo()
        repo.files[path] = '<resources xmlns:xliff="urn:oasis:names:tc:xliff:document:1.2">' + "".join(strings) + "</resources>"
        if authorization:
            repo.files[v.P00_DEFECT_AUTH] = v.P00_DEFECT_AUTH_BLOB
        repo.diffs[v.BASELINE] = {path}
        may_exist = repo.exists_at
        repo.exists_at = lambda name, ref: False if (name, ref) == (path, v.BASELINE) else may_exist(name, ref)
        blob = repo.blob
        repo.blob = lambda name, ref="HEAD": (("1" * 40 if bad_blob else digest)
                                                  if name == path else blob(name, ref))
        return repo

    def test_exact_reviewed_resources_pass(self):
        self.assertEqual({l for l, _ in v.P00_TALKBACK_EXTRA.values()}, {"be", "ur", "ms", "af", "sw", "lt", "lv", "hu", "hy", "mk", "ml", "mn", "mr", "uz", "is", "et", "eu", "ne", "az", "bs", "ka", "sq", "sr", "kk", "ky", "lo", "am", "my", "zu", "si", "km", "kn", "ta", "gu", "pa", "te", "tl", "zh-rCN", "zh-rHK", "zh-rTW", "b+sr+Latn", "en-rAU", "en-rCA", "en-rGB", "en-rIN"})
        for l in sorted(l for l, _ in v.P00_TALKBACK_EXTRA.values()):
            with self.subTest(language=l):
                v.validate_p00(self.fixture(l))

    def test_af_and_sw_require_reviewed_blobs_and_unmodified_baseline(self):
        for lang in sorted(l for l, _ in v.P00_TALKBACK_EXTRA.values()):
            with self.subTest(language=lang):
                with self.assertRaisesRegex(ValueError, "Unapproved extra P00 TalkBack translation blob"):
                    v.validate_p00(self.fixture(lang, bad_blob=True))
                with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
                    v.validate_p00(self.fixture(lang, authorization=False))
                repo = self.fixture(lang)
                path, = repo.diffs[v.BASELINE]
                exists = repo.exists_at
                repo.exists_at = lambda name, rev: True if (name, rev) == (path, v.BASELINE) else exists(name, rev)
                with self.assertRaisesRegex(ValueError, "Translation addition would replace baseline file"):
                    v.validate_p00(repo)

    def test_belarusian_argument_and_authorization_cannot_change(self):
        with self.assertRaisesRegex(ValueError, "Belarusian TalkBack argument changed"):
            v.validate_p00(self.fixture("be", bad_argument=True))
        with self.assertRaisesRegex(ValueError, "Unapproved extra P00 TalkBack translation blob"):
            v.validate_p00(self.fixture("ur", bad_blob=True))
        with self.assertRaisesRegex(ValueError, "Missing or changed P00 defect authorization"):
            v.validate_p00(self.fixture("ms", authorization=False))


class P00TalkbackCompleteTests(unittest.TestCase):
    def test_positional_contract_matches_even_if_sentence_reorders_words(self):
        xmlns = 'xmlns:x="urn:oasis:names:tc:xliff:document:1.2"'
        a = '<x:g id="A">%1$s</x:g>'
        b = '<x:g id="B">%2$s</x:g>'
        def wrapped(value):
            return f'<resources {xmlns}><string name="sample">{value}</string></resources>'
        self.assertEqual(v.talkback_contract(wrapped(a + ' synthetic ' + b)),
                         v.talkback_contract(wrapped(b + ' synthetic ' + a)))
        self.assertNotEqual(v.talkback_contract(wrapped(a + b)),
                            v.talkback_contract(wrapped(a + b.replace('%2$s', '%2$d'))))

    def test_duplicate_key_and_unexpected_element_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate or empty"):
            v.talkback_contract('<resources><string name="dup">one</string><string name="dup">two</string></resources>')
        with self.assertRaisesRegex(ValueError, "Unexpected full P00 TalkBack markup"):
            v.talkback_contract('<resources><string name="sample"><b>not approved</b></string></resources>')

    def test_wrong_complete_locale_blob_does_not_exercise_any_translation_exception(self):
        approved = set(v.P00_TALKBACK_COMPLETE)
        self.assertEqual(approved, {
            v.P00_TALKBACK_FIL,
            "app/src/main/res/values-nn/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-cy/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-lb/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-tg/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-ast-rES/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-gd/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-as/strings-hamam-p00-talkback-complete.xml",
            "app/src/main/res/values-or/strings-hamam-p00-talkback-complete.xml",
        })
        for path in approved:
            with self.subTest(path=path):
                repo = FixtureRepo()
                repo.diffs[v.BASELINE] = {path}
                repo.files[path] = "0" * 40
                repo.files[v.P00_DEFECT_AUTH] = v.P00_DEFECT_AUTH_BLOB
                with self.assertRaisesRegex(ValueError, "Unapproved full P00 TalkBack translation blob"):
                    v.validate_p00(repo)


if __name__ == "__main__":
    unittest.main()
