"""Phase ledger structural validation. No external approval or test authentication."""
import datetime as dt
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import xml.etree.ElementTree as ET

BASELINE = "0c60dffb03a4e2e7a37cb82210f5299f93c03979"
BACKUP = "106386356f0ff5b13ab6617bca4d1cea4d9513e6"
MIGRATION_BASE = "23f104839c47bb66ebe69f548f8867992d8989cf"
MIGRATION_BRANCH_REF = "refs/heads/p00/hk-p00-t001-gov-20261207"
ZERO_SHA = "0" * 40
LEDGER = "docs/hamam/PHASE_STATUS.json"
AUTH = "docs/hamam/evidence/P00/owner-delegated-engineering-authorization.md"
AUTH_REF = "Sentinel_b350c21d3a588191bc0f09b5f9a15ba0"
AUTH_BLOB = "df26f450fac05cec2e3a8e84f3b7436cae343743"
AUTHORITY = {
    "authorization_reference": AUTH_REF,
    "authorized_agent": "ChatGPT DOT",
    "authorized_on": "2026-12-06",
    "record_path": AUTH,
    "scope": [
        "engineering_decisions_within_approved_v1_scope",
        "implementation_and_repository_changes_within_approved_scope",
        "build_and_ci_management",
        "automated_and_cloud_runtime_testing",
        "evidence_backed_technical_phase_acceptance",
        "sequential_phase_progression_after_all_gates_pass",
        "verified_final_v1_release_with_existing_signing_controls",
    ],
    "limits": dict.fromkeys([
        "product_scope_changes_require_separate_owner_approval",
        "paid_services_and_external_financial_commitments_require_owner_approval",
        "provider_and_license_constraints_remain_unchanged",
        "signing_identity_and_private_key_safeguards_remain_unchanged",
        "credentials_must_not_be_exposed_or_committed",
        "upstream_ai_generated_prs_and_issues_are_prohibited",
        "authorization_does_not_accept_any_candidate_or_phase",
    ], True),
}
IDS = [f"P{i:02}" for i in range(14)]
VERSIONS = ["baseline-v4.2"] + [f"0.{i}.0" for i in range(1, 12)] + ["1.0.0-RC1", "1.0.0"]
STATES = {"PENDING", "IN_PROGRESS", "BLOCKED", "AWAITING_DELEGATED_ACCEPTANCE", "PASS"}
FIELDS = ("accepted_sha", "successful_run_url", "apk_sha256", "evidence_path", "delegated_acceptance")
TOP = {"schema_version", "plan_version", "baseline_sha", "active_phase", "foundation", "notes", "delegated_authority", "phases", "deferred"}
DECISION_KEYS = {"decision", "decision_type", "agent_identity", "accepted_at", "authorization_reference", "candidate_sha", "successful_run_url", "apk_sha256", "phase_evidence_path", "runtime_evidence_path", "runtime_environment", "device_model", "android_api", "hardware_gate", "hardware_rationale", "decision_record_path"}
RUNTIME_KEYS = {"candidate_sha", "apk_sha256", "runtime_environment", "device_model", "android_api", "hardware_gate", "hardware_rationale", "result", "test_evidence_paths"}
GOV_PATHS = {
    "AGENTS.md", "docs/hamam/MASTER_SPEC.md", "docs/hamam/ROADMAP.md",
    "docs/hamam/PHASE_GATES.md", LEDGER, "docs/hamam/ACCEPTANCE_TEMPLATE.md",
    AUTH, "docs/hamam/evidence/P00/attempt-47573072473.md",
    ".github/workflows/hamam-phase-ci.yml", ".github/workflows/hamam-governance-validation.yml",
    "docs/hamam/ci/validate_phase_governance.py", "docs/hamam/ci/test_validate_phase_governance.py",
}
TRANSLATIONS = {f"app/src/main/res/values-{lang}/strings-hamam-p00-talkback.xml"
                for lang in "ar de es fr it ja ko nl pt ru tr".split()}
# Six measured missing TalkBack labels in these 22 existing locales. Exact content only.
P00_TALKBACK_22 = {
    "bg": "0db55614b11ccd22bd1e81d39dea16871763a65c",
    "bn": "4bb17a5995ce6490d6ab90a963d2cd6daf85ecb7",
    "ca": "9ed1a7888461d4d120c4bf994c96dd816e0a5fbb",
    "cs": "0feb93bf0fbbb11bdacae313f5054a332234093d",
    "da": "934bdd42492ffec3b54f14c58cea923a392bf6d9",
    "el": "1e0375772732c681f313823f0fb8d651afa64c9b",
    "fa": "4eb03ef2897df0e91ad152320850f9822e7e37d2",
    "fi": "cbd828d856240eef4f9bff2b611d550738b8ae92",
    "gl": "dda68c0653ce8ccad6e53c199f988dcccde792bb",
    "hi": "b99addfbff745acbf45c2cdfd4724a85ea40b073",
    "hr": "02a7912e5af832fbedd7ea3924be3c7ca6d5bf86",
    "in": "afa68225e96206256ea18e3607e5f399e6a282b9",
    "iw": "5f7ed0700a43cde711af028aa9afad8d1c061d2b",
    "nb": "c7921c00fa07af349f2e6151c78bf5f1d3bc85b8",
    "pl": "ba6a51369779a76067ce0d6fb487a0cd4aaee15a",
    "ro": "ba22f23b9da1572e7bbd1810881ce42bbe312055",
    "sk": "0c7f4785ed65d125aad70f6cb138712cfd828c10",
    "sl": "9b5348f9779f8c6f143726c3e701f111c41e4933",
    "sv": "54247d56ec7145c534a61209c35d4084936b4f54",
    "th": "71da3d97fe8d0f5f85a47ac1f8fbaadcda558c3a",
    "uk": "cdf075c5b926741fe100e6efe1738c36946919e9",
    "vi": "61f056e626e7e63539425a6cd94a75b2c3d4e0cb",
}
P00_TALKBACK_22_PATHS = {
    f"app/src/main/res/values-{language}/strings-hamam-p00-talkback.xml": sha
    for language, sha in P00_TALKBACK_22.items()
}
# P00-HK-API21: only the reviewed subtype-loader startup fix, not a source path wildcard.
P00_DEFECT_AUTH = "docs/hamam/evidence/P00/owner-defect-correction-authorization.md"
P00_DEFECT_AUTH_BLOB = "eb951819a75d71242597756b5eeea86bd2dad6d4"
P00_API21_SUBTYPE_PATH = "app/src/main/java/helium314/keyboard/latin/utils/SubtypeUtils.kt"
P00_API21_SUBTYPE_BASELINE = "fb8481a94a19071801b6c7d35f25ac4c94125a49"
P00_API21_SUBTYPE_REVIEWED = "945e1b51da50cba0bd9652ef4eb8b7bee1d82f69"
# P00 inherited Hangul cursor/span and Emoji modifier repairs, plus the catalog test correction.
P00_REVIEWED_TEXT_DEFECTS = {
    "app/src/main/java/helium314/keyboard/event/HapticEvent.kt": (
        "cc0138edcf538dde282bef850a8c6767c26d3a50", "55b91e4450db25390c2220906d327021e2e1ff93"),
    "app/src/main/java/helium314/keyboard/latin/ClipboardHistoryManager.kt": (
        "5480eb24bccb6ba3b6c35d40d654f16be73e02d2", "03990ed937dfba30aab2cc7169b7372bb54f350c"),
    "app/src/main/java/helium314/keyboard/latin/RichInputMethodManager.kt": (
        "c8e0a89303666b605e98331d8c32293b5c5c4f36", "55bf2d9d3bf922cede2f17bbc2e7db8bbd00d5cc"),
    "app/src/main/java/helium314/keyboard/latin/utils/FoldableUtils.kt": (
        "8cb76488a5540af9d656e54ad9c01c45f1f5721c", "894be8623997711a8d2baec16ef48998f8595e88"),
    "app/src/main/java/helium314/keyboard/latin/utils/Ktx.kt": (
        "89c5559e950a2377999592b53f042818f35e0826", "59336e821ceebcdf625cbc60a46142b6d674016b"),
    "app/src/main/java/helium314/keyboard/latin/utils/UncachedInputMethodManagerUtils.java": (
        "fb4da9c4d0518ac0f8818d5d2745f4c0d8f9060f", "294247b91a17b7adc0901f810846501216e24037"),
    "app/src/main/java/helium314/keyboard/accessibility/AccessibilityUtils.kt": (
        "bb404a6da4b484b8cd3d49e7f4568a81f59fc1e4", "04a90c54a280e12f042beff626e5326cb3cb3274"),
    "app/src/test/java/helium314/keyboard/XLinkTest.kt": (
        "cfe41cf3703d8b15aee4a430de77546fc83dd5a8", "b28fe69acc9563435c20d43fd3462bca51ce5000"),
    "app/src/main/java/helium314/keyboard/latin/common/StringUtils.kt": (
        "50ec12b370ac48f32b07496c48e32a89769d5927", "ba8097cb54d5f823d06c2ac45174fbda5aafabf5"),
    "app/src/main/java/helium314/keyboard/latin/inputlogic/InputLogic.java": (
        "1722a5b6f908f3e09353701f6b962f82b6da8a38", "8e4b7ab0433da83fc934310d05420c6f579feace"),
    "app/src/test/java/helium314/keyboard/latin/InputLogicTest.kt": (
        "734306409c85bab45eb03654e98b0aa61f68de57", "7c5182625da9fc59f7a1573f3b28e5f766d05ab4"),
}
# Only the exact reviewed layout and community support references in these guides.
P00_REVIEWED_LAYOUT_REFERENCES = {
    "README.md": ("8ece21481bd0f205685d12227521e191e7fece1e", "b49cb7c8156e4621130fdf065cfd5a119dcbec33"),
    "layouts.md": ("4f9caf0e0034cb81210a234cb53b6881e2cd658b", "a82a1a77ad8ae000de070fbb2ef3a5c5aa3290ba"),
}
KEYS = {"spoken_clipboard_suggestion", "spoken_description_mode_dpad",
        "spoken_description_mode_numpad", "spoken_description_mode_number",
        "spoken_description_mode_clipboard", "spoken_description_emoji_category_eight_smiley"}

# Exact P00 resources for existing locales; only Belarusian needs one XLIFF argument.
P00_TALKBACK_EXTRA = {
    f"app/src/main/res/values-{language}/strings-hamam-p00-talkback-extra.xml": (language, sha)
    for language, sha in {"be": "6659c495551f9f8d21d8e14f5898c32dbc99241a", "ur": "be9356097a139bf576ce376225ab68d69cd12898", "ms": "5e6d7c166c60f62eb2b76bcd42fc98deea6ce01f",
                          "af": "a6acfe350d01ac6c641c9a4255a8722ec4a46dd3", "sw": "5e13649f6e69adca13cea2f7690cc9f195b34173",
                          "lt": "e457b09f8d2176a67f7169ff911f0141c5d4e7a4",
                          "lv": "2e972a35e2a08a4f20afb479aebbb37f1e46e1c9",
                          "hu": "fc69bb95ad96c779dddcb441b5374a7a3b88d24a",
                          "hy": "b4d8ab5478617e0528ffce688a3866d2fcb99b1d",
                          "mk": "3ada793224866ccea297ccdef8bcd251020a3af4",
                          "ml": "205f15e83ea5d04602ce18ea0b5843730f897e4c",
                          "mn": "82efa1171233bf66d7a29fb5b5af04bd36af4246",
                          "mr": "18ac7e451f700c75f03a3ac45719070bbb6b7ef7",
                          "uz": "208a1bb34005007fe5e976843af0d63aea2e780a",
                          "is": "f00bfed5197bbf74e8305f41f806b5264dada4ea",
                          "et": "3d70696ebc6624c22cd1e3a34090f36cb20ca63a",
                          "eu": "e647aff7fe0b385cdb704c9f4908fa382e8d6c36",
                          "ne": "8ed4607a81b240ac38235584c1aa0e1ad94d8109",
                          "az": "5711e2246e7e4b447f014749eaf7c8651e7b4154",
                          "bs": "73e42034df8e415db957c8f5ac1651227c5a767f",
                          "ka": "1edd0017826e34a92a312431389f069750d415ad",
                          "sq": "ed49e6d2315faa603cb72d4c77d6632cd63ac3a4",
                          "sr": "3559df521af540eec7c77afe80ad551c429ba4c3",
                          "kk": "c7020f723ae9c94a4fd74711328c3b8ba306f48f",
                          "ky": "83fd9fd0d02dfaa04189e4be4269044f147d7b76",
                          "lo": "1d8da70d2537db288a7654749a05e8ec03f9cbdc",
                          "am": "09501cf2a80a130189ee762abe62f0bdd6736c4d",
                          "my": "9f0b5026417586740c96ce65fa866003cedd7013",
                          "zu": "deb6e27eddda482fc11e954be7610eb50e0bef6a",
                          "si": "e10b5b78150bfb792e803c0a4562b9d6c1beeab0",
                          "km": "e22ef6f973e64af9ce6626e12159d4ef6394c02c",
                          "kn": "d8dd1d6948ce0a8e5925d0273455d4e85ea972f6",
                          "ta": "5140fe621b1e95d1c499c38fdc75719b0fbcf24c",
                          "gu": "bed351584f37a20e69ebb01556402b881eeb4670",
                          "pa": "a1caf1b53bb21d9c28817f3652ecdee1317656f6",
                          "te": "51c44ca33de169e30e31357d911097c0d717bfb6",
                          "tl": "3c955cda2de1304eb27f2f5bd85de3b7802f8f55",
                          "zh-rCN": "dfc636c51653be62a305b94d1ffce3cbab4df861",
                          "zh-rHK": "5ce5f5b547dea138ce8faca8653527c281e1f7c3",
                          "zh-rTW": "5ce5f5b547dea138ce8faca8653527c281e1f7c3",
                          "b+sr+Latn": "2e27864f5c12f0cd46247a37df77ad332d620eb5",
                          "en-rAU": "8e4f6e9e67079aa22da0143b80a5b171f4290747",
                          "en-rCA": "8e4f6e9e67079aa22da0143b80a5b171f4290747",
                          "en-rGB": "8e4f6e9e67079aa22da0143b80a5b171f4290747",
                          "en-rIN": "8e4f6e9e67079aa22da0143b80a5b171f4290747"}.items()
}
P00_TALKBACK_BE_ADDITIONAL_KEYS = {
    "spoken_close_more_suggestions", "spoken_close_popup_keys_keyboard",
    "spoken_description_unknown", "spoken_description_upper_case",
    "spoken_letter_0049", "spoken_letter_0130", "spoken_open_more_suggestions",
    "spoken_open_popup_keys_keyboard",
}


# Individually reviewed additive resources; compare keys/arguments to the immutable source.
P00_TALKBACK_FIL = "app/src/main/res/values-fil/strings-hamam-p00-talkback-complete.xml"
P00_TALKBACK_FIL_BLOB = "c411669d723dd0c9eabaf6becbd00b6191504c5e"
P00_TALKBACK_COMPLETE = {
    "app/src/main/res/values-as/strings-hamam-p00-talkback-complete.xml": "263bc053e0f6b3f2e9c3bc8b19fcd3e136177d97",
    "app/src/main/res/values-or/strings-hamam-p00-talkback-complete.xml": "29b00221eff5c54f3b01b7c5ecd5d34044556367",
    P00_TALKBACK_FIL: P00_TALKBACK_FIL_BLOB,
    "app/src/main/res/values-nn/strings-hamam-p00-talkback-complete.xml": "1e7db4dc6be8a5004d83fd30c08a362e93dc396e",
    "app/src/main/res/values-cy/strings-hamam-p00-talkback-complete.xml": "972d9c1b65223bac814f4dab24f8bca076c271c1",
    "app/src/main/res/values-lb/strings-hamam-p00-talkback-complete.xml": "d7426e8faa92f12d56916a1f64d55824adeae2dc",
    "app/src/main/res/values-tg/strings-hamam-p00-talkback-complete.xml": "214135c76c153f5ceaca2069e58236742930a74a",
    "app/src/main/res/values-ast-rES/strings-hamam-p00-talkback-complete.xml": "85d047641e95d8b4f16546be97fb6e50fe09393c",
    "app/src/main/res/values-gd/strings-hamam-p00-talkback-complete.xml": "e6090fb71488b21a47dd8ff14d4c92ccdad0e941",
}
P00_TALKBACK_SOURCE = "app/src/main/res/values/strings-talkback-descriptions.xml"
P00_TALKBACK_SOURCE_BLOB = "f6c089fd5ce9d358a0c8466ae7e5920b39597fcb"
TALKBACK_XLIFF = "{urn:oasis:names:tc:xliff:document:1.2}g"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result

def load_json(text):
    return json.loads(text, object_pairs_hook=unique_pairs)

def digest(value, length):
    return isinstance(value, str) and bool(re.fullmatch(f"[0-9a-f]{{{length}}}", value)) and value != "0" * length

def valid_text(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip().lower() not in {"n/a", "none", "unknown", "tbd", "placeholder", "pending", "todo"}

def typed_equal(a, b):
    return json.dumps(a, sort_keys=True, separators=(",", ":")) == json.dumps(b, sort_keys=True, separators=(",", ":"))

class Repo:
    def __init__(self, root):
        self.root = Path(root).resolve()
    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], text=True).strip()
    def ancestor(self, sha, head="HEAD"):
        return subprocess.run(["git", "-C", str(self.root), "merge-base", "--is-ancestor", sha, head], capture_output=True).returncode == 0
    def read(self, path, revision=None):
        if revision:
            return self.git("show", f"{revision}:{path}")
        return (self.root / path).read_text(encoding="utf-8")
    def blob(self, path, revision="HEAD"):
        return self.git("rev-parse", f"{revision}:{path}")
    def exists_at(self, path, revision):
        return subprocess.run(["git", "-C", str(self.root), "cat-file", "-e", f"{revision}:{path}"], capture_output=True).returncode == 0
    def changed(self, base):
        return set(self.git("diff", "--no-renames", "--name-only", base, "HEAD").splitlines())
    def ref(self, branch):
        return self.git("rev-parse", "--verify", "refs/remotes/origin/" + branch)
    def evidence(self, path, phase):
        require(isinstance(path, str) and "\\" not in path, "Invalid evidence path")
        p = PurePosixPath(path)
        parent = PurePosixPath("docs/hamam/evidence") / phase
        require(not p.is_absolute() and str(p) == path and ".." not in p.parts and p.is_relative_to(parent) and p != parent, "Evidence outside phase")
        file = self.root / path
        require(file.is_file() and file.resolve().is_relative_to(self.root / parent) and file.resolve() == file and file.stat().st_size > 0, "Missing/unsafe/empty evidence: " + path)
        require(self.exists_at(path, "HEAD"), "Evidence not tracked at HEAD")
        require(path != AUTH and not path.endswith("/owner-defect-correction-authorization.md"), "Authorization is not candidate evidence")
        return self.read(path)

def first_open(phases):
    return next((i for i, p in enumerate(phases) if p["status"] != "PASS"), len(phases))

def validate_decision(p, repo):
    d = p["delegated_acceptance"]
    require(isinstance(d, dict) and set(d) == DECISION_KEYS, "Missing/invalid delegated decision fields")
    require(d["decision"] == "ACCEPTED" and d["decision_type"] == "DELEGATED_TECHNICAL_ACCEPTANCE", "Invalid decision")
    require(d["agent_identity"] == AUTHORITY["authorized_agent"] and d["authorization_reference"] == AUTH_REF, "Unauthorized accepting agent/reference")
    require(isinstance(d["accepted_at"], str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", d["accepted_at"]), "Invalid acceptance timestamp")
    accepted = dt.datetime.fromisoformat(d["accepted_at"].replace("Z", "+00:00"))
    require(accepted.astimezone(dt.timezone.utc).date() >= dt.date(2026, 12, 6), "Acceptance predates authority")
    for dk, pk in (("candidate_sha", "accepted_sha"), ("successful_run_url", "successful_run_url"),
                   ("apk_sha256", "apk_sha256"), ("phase_evidence_path", "evidence_path")):
        require(d[dk] == p[pk], "Decision/ledger mismatch: " + dk)
    require(digest(p["accepted_sha"], 40) and repo.ancestor(p["accepted_sha"]), "Invalid accepted SHA or lineage")
    require(digest(p["apk_sha256"], 64), "Invalid APK hash")
    require(isinstance(p["successful_run_url"], str) and re.fullmatch(r"https://github\.com/hamamalquradi-afk/Hamam-Keyboard/actions/runs/[1-9][0-9]*", p["successful_run_url"]), "Invalid successful run URL")
    require(d["runtime_environment"] in {"ANDROID_EMULATOR", "CLOUD_PHYSICAL_DEVICE", "OWNER_PHYSICAL_DEVICE"}, "Invalid runtime environment")
    require(valid_text(d["device_model"]) and type(d["android_api"]) is int and d["android_api"] > 0, "Missing device/API")
    require(d["hardware_gate"] in {"PASS", "NOT_REQUIRED"} and valid_text(d["hardware_rationale"]), "Hardware gate unresolved")
    require(not (d["runtime_environment"] == "ANDROID_EMULATOR" and d["hardware_gate"] == "PASS"), "Emulator cannot establish physical hardware gate")
    require(d["decision_record_path"] == f"docs/hamam/evidence/{p['id']}/delegated-acceptance.json", "Invalid decision record path")
    paths = [p["evidence_path"], d["runtime_evidence_path"], d["decision_record_path"]]
    require(all(isinstance(x, str) for x in paths) and len(set(paths)) == 3, "Distinct evidence records required")
    report = repo.evidence(paths[0], p["id"])
    require(valid_text(report), "Empty phase evidence")
    runtime = load_json(repo.evidence(paths[1], p["id"]))
    require(isinstance(runtime, dict) and set(runtime) == RUNTIME_KEYS, "Invalid runtime record")
    for k in RUNTIME_KEYS - {"result", "test_evidence_paths"}:
        require(typed_equal(runtime[k], d[k]), "Runtime/decision mismatch: " + k)
    require(runtime["result"] == "PASS", "Runtime not PASS")
    links = runtime["test_evidence_paths"]
    require(isinstance(links, list) and bool(links) and all(isinstance(x, str) for x in links) and len(set(links)) == len(links), "Missing runtime test evidence")
    for link in links:
        require(link not in paths, "Circular runtime evidence")
        require(valid_text(repo.evidence(link, p["id"])), "Empty runtime test evidence")
    require(typed_equal(load_json(repo.evidence(paths[2], p["id"])), d), "Decision record does not match ledger")
    return paths + links

def validate(data, old, repo, base):
    require(isinstance(data, dict) and set(data) == TOP, "Invalid ledger fields")
    require(type(data["schema_version"]) is int and data["schema_version"] == 2 and data["plan_version"] == "1.0", "Unknown ledger schema or plan")
    require(data["baseline_sha"] == BASELINE and data["foundation"] == "FORK_PINNED_AND_REFERENCE_BRANCHES_VERIFIED", "Baseline/foundation changed")
    require(data["deferred"] == ["V2.0.0 Hamam AI"], "Deferred scope changed")
    require(valid_text(data["notes"]), "Missing ledger notes")
    require(typed_equal(data["delegated_authority"], AUTHORITY), "Invalid delegated authority or limits")
    require(repo.blob(AUTH) == AUTH_BLOB, "Authorization record changed or missing")
    require(repo.ref("baseline-v4.2") == BASELINE and repo.ref("upstream-main-backup") == BACKUP, "Reference branch changed")
    require(repo.ancestor(BASELINE), "Baseline outside candidate lineage")
    phases = data["phases"]
    require(isinstance(phases, list) and len(phases) == len(IDS), "Invalid phase count")
    accepted_paths = {}
    for i, p in enumerate(phases):
        require(isinstance(p, dict) and set(p) == {"id", "version", "status", *FIELDS}, "Invalid phase fields")
        require(p["id"] == IDS[i] and p["version"] == VERSIONS[i], "Phase order/version changed")
        require(p["status"] in STATES, "Invalid phase state")
    first = first_open(phases)
    require(data["active_phase"] == IDS[min(first, 13)], "Active phase mismatch")
    for i, p in enumerate(phases):
        if i < first:
            accepted_paths[i] = validate_decision(p, repo)
        else:
            require(i == first or p["status"] == "PENDING", "Later phase started early")
            require(all(p[k] is None for k in FIELDS), "Unaccepted phase contains acceptance fields")
    require(digest(base, 40) and repo.ancestor(base), "Missing/invalid base SHA or lineage")
    require(isinstance(old, dict) and old.get("plan_version") == "1.0" and old.get("baseline_sha") == BASELINE and old.get("deferred") == data["deferred"], "Invalid previous ledger")
    old_phases = old["phases"]
    require([p["id"] for p in old_phases] == IDS and [p["version"] for p in old_phases] == VERSIONS, "Previous phase identity/version changed")
    old_first = first_open(old_phases)
    changed = repo.changed(base)
    migration = old.get("schema_version") == 1
    if migration:
        require(base == MIGRATION_BASE and old_first == first == 0 and old["active_phase"] == data["active_phase"] == "P00", "Unauthorized schema migration")
        require([p["status"] for p in old_phases] == [p["status"] for p in phases] == ["BLOCKED"] + ["PENDING"] * 13, "Migration changed phase state")
        for p in old_phases:
            require(all(k in p and p[k] is None for k in (*FIELDS[:-1], "owner_approval")), "Cannot migrate existing candidate acceptance")
        require(bool(changed) and changed <= GOV_PATHS, "Migration contains non-governance changes")
    else:
        require(old.get("schema_version") == 2 and typed_equal(old.get("delegated_authority"), data["delegated_authority"]), "Unauthorized authority/schema change")
        require(first <= old_first + 1, "More than one phase accepted at once")
        if first > old_first:
            require(old_first < 14 and old_phases[old_first]["status"] == "AWAITING_DELEGATED_ACCEPTANCE", "PASS requires prior AWAITING_DELEGATED_ACCEPTANCE")
            newly = phases[old_first]
            after_candidate = repo.changed(newly["accepted_sha"])
            require(all(path == LEDGER or path.startswith(f"docs/hamam/evidence/{newly['id']}/") for path in after_candidate), "Code or configuration changed after tested candidate")
        if first < old_first:
            require(phases[first]["status"] == "BLOCKED", "Reopened phase must be BLOCKED")
        for i, p in enumerate(phases):
            if i < min(first, old_first):
                require(typed_equal(p, old_phases[i]), "Previously accepted ledger evidence changed")
                for path in accepted_paths[i]:
                    require(repo.blob(path, base) == repo.blob(path), "Previously accepted evidence file changed")
            if i > old_first and first >= old_first:
                require(typed_equal(p, old_phases[i]), "Later phase changed in same transition")
    if first == 0 or old_first == 0:
        validate_p00(repo)
    return data["active_phase"], migration

def talkback_contract(xml):
    root = ET.fromstring(xml)
    require(root.tag == "resources" and not root.attrib, "Invalid full P00 TalkBack resource root")
    contract = {}
    for e in root:
        require(e.tag == "string" and set(e.attrib) == {"name"}, "Unexpected full P00 TalkBack element")
        name = e.attrib["name"]
        value = "".join(e.itertext())
        require(name and name not in contract and value.strip(), "Duplicate or empty full P00 TalkBack label")
        markers = []
        for a in e:
            require(a.tag == TALKBACK_XLIFF and "id" in a.attrib and len(a) == 0 and a.text,
                    "Unexpected full P00 TalkBack markup")
            markers.append((tuple(sorted(a.attrib.items())), a.text))
        arguments = sorted(re.findall(r"%(?:[1-9][0-9]*\$)?[A-Za-z]", value))
        contract[name] = (sorted(markers), arguments)
    return contract


def validate_p00(repo):
    changed = repo.changed(BASELINE)
    if changed & TRANSLATIONS:
        require(repo.exists_at("docs/hamam/evidence/P00/owner-defect-correction-authorization.md", "HEAD"), "Missing original P00 defect authorization")
    for path in changed:
        if path in TRANSLATIONS or path in P00_TALKBACK_22_PATHS:
            if path in P00_TALKBACK_22_PATHS:
                require(repo.exists_at(P00_DEFECT_AUTH, "HEAD") and repo.blob(P00_DEFECT_AUTH) == P00_DEFECT_AUTH_BLOB,
                        "Missing or changed P00 defect authorization")
                require(repo.blob(path) == P00_TALKBACK_22_PATHS[path],
                        "Unapproved P00 TalkBack translation blob")
            require(not repo.exists_at(path, BASELINE), "Translation addition would replace baseline file")
            root = ET.fromstring(repo.read(path))
            require(root.tag == "resources" and not root.attrib and len(root) == len(KEYS), "Invalid approved translation resource")
            require(all(e.tag == "string" and set(e.attrib) == {"name"} and len(e) == 0 and e.text and e.text.strip() for e in root), "Unexpected translation structure")
            require({e.attrib["name"] for e in root} == KEYS, "Unexpected translated resource keys")
        elif path in P00_TALKBACK_EXTRA:
            require(repo.exists_at(P00_DEFECT_AUTH, "HEAD") and repo.blob(P00_DEFECT_AUTH) == P00_DEFECT_AUTH_BLOB,
                    "Missing or changed P00 defect authorization")
            language, reviewed = P00_TALKBACK_EXTRA[path]
            require(repo.blob(path) == reviewed, "Unapproved extra P00 TalkBack translation blob")
            require(not repo.exists_at(path, BASELINE), "Translation addition would replace baseline file")
            root = ET.fromstring(repo.read(path))
            expected = KEYS | P00_TALKBACK_BE_ADDITIONAL_KEYS if language == "be" else KEYS
            require(root.tag == "resources" and not root.attrib and len(root) == len(expected),
                    "Invalid extra P00 translation resource")
            require(all(e.tag == "string" and set(e.attrib) == {"name"} and e.text and e.text.strip() for e in root),
                    "Unexpected extra P00 translation structure")
            require({e.attrib["name"] for e in root} == expected, "Unexpected extra P00 translation keys")
            for e in root:
                if e.attrib["name"] == "spoken_description_upper_case":
                    require(len(e) == 1 and e[0].tag == "{urn:oasis:names:tc:xliff:document:1.2}g" and
                            e[0].get("id") == "LOWER_LETTER" and e[0].text == "%s" and
                            "".join(e.itertext()).count("%s") == 1, "Belarusian TalkBack argument changed")
                else:
                    require(len(e) == 0 and "%" not in e.text, "Unexpected extra P00 translation argument")
        elif path in P00_TALKBACK_COMPLETE:
            require(repo.exists_at(P00_DEFECT_AUTH, "HEAD") and repo.blob(P00_DEFECT_AUTH) == P00_DEFECT_AUTH_BLOB,
                    "Missing or changed P00 defect authorization")
            require(repo.blob(path) == P00_TALKBACK_COMPLETE[path], "Unapproved full P00 TalkBack translation blob")
            require(not repo.exists_at(path, BASELINE), "Translation addition would replace baseline file")
            require(repo.blob(P00_TALKBACK_SOURCE, BASELINE) == P00_TALKBACK_SOURCE_BLOB,
                    "Unexpected immutable full P00 TalkBack source")
            baseline = talkback_contract(repo.read(P00_TALKBACK_SOURCE, BASELINE))
            require(len(baseline) == 68 and talkback_contract(repo.read(path, "HEAD")) == baseline,
                    "Full P00 TalkBack keys or argument contract changed")
        elif path == P00_API21_SUBTYPE_PATH:
            require(repo.exists_at(P00_DEFECT_AUTH, "HEAD") and repo.blob(P00_DEFECT_AUTH) == P00_DEFECT_AUTH_BLOB,
                    "Missing or changed P00 defect authorization")
            baseline_entry = f"100644 blob {P00_API21_SUBTYPE_BASELINE}\t{path}"
            reviewed_entry = f"100644 blob {P00_API21_SUBTYPE_REVIEWED}\t{path}"
            require(repo.git("ls-tree", BASELINE, "--", path) == baseline_entry,
                    "Unexpected immutable subtype baseline")
            require(repo.git("ls-tree", "HEAD", "--", path) == reviewed_entry,
                    "Unapproved P00 subtype change")
        elif path in P00_REVIEWED_TEXT_DEFECTS:
            require(repo.exists_at(P00_DEFECT_AUTH, "HEAD") and repo.blob(P00_DEFECT_AUTH) == P00_DEFECT_AUTH_BLOB,
                    "Missing or changed P00 defect authorization")
            original, reviewed = P00_REVIEWED_TEXT_DEFECTS[path]
            require(repo.git("ls-tree", BASELINE, "--", path) == f"100644 blob {original}\t{path}",
                    "Unexpected immutable P00 text baseline")
            require(repo.git("ls-tree", "HEAD", "--", path) == f"100644 blob {reviewed}\t{path}",
                    "Unapproved P00 text defect change")
        elif path in P00_REVIEWED_LAYOUT_REFERENCES:
            require(repo.exists_at(P00_DEFECT_AUTH, "HEAD") and repo.blob(P00_DEFECT_AUTH) == P00_DEFECT_AUTH_BLOB,
                    "Missing or changed P00 defect authorization")
            original, reviewed = P00_REVIEWED_LAYOUT_REFERENCES[path]
            require(repo.git("ls-tree", BASELINE, "--", path) == f"100644 blob {original}\t{path}",
                    "Unexpected immutable P00 layout reference baseline")
            require(repo.git("ls-tree", "HEAD", "--", path) == f"100644 blob {reviewed}\t{path}",
                    "Unapproved P00 layout reference change")
        else:
            require(path == "AGENTS.md" or path.startswith("docs/hamam/") or path.startswith(".github/workflows/"), "Unapproved P00 application source change: " + path)

def resolve_base_sha(base_sha, event_name, event_ref, event_created, repo):
    """Resolve only event-authenticated bases; never guess a moving branch tip."""
    base = base_sha or ""
    created = event_created or ""
    require(event_name in {"push", "pull_request", "workflow_dispatch"}, "Missing or unsupported GitHub event")
    require(created in {"", "false", "true"}, "Malformed GitHub event.created value")

    if created == "true":
        require(event_name == "push", "Branch-creation context is only valid for push events")
        require(event_ref == MIGRATION_BRANCH_REF, "Branch creation is not on the authorized governance branch")
        require(base == ZERO_SHA, "Branch creation requires the all-zero before SHA")
        require(digest(MIGRATION_BASE, 40), "Pinned migration base is malformed")
        require(repo.ancestor(MIGRATION_BASE), "Pinned migration base is not an ancestor of the candidate")
        return MIGRATION_BASE

    if event_name == "workflow_dispatch":
        if base and base != ZERO_SHA:
            require(digest(base, 40), "Malformed manual-dispatch base SHA")
            require(repo.ancestor(base), "Manual-dispatch base SHA is not an ancestor of the candidate")
            return base
        # Preserve the existing manual-dispatch behavior, but resolve and verify
        # the checked-out commit's immutable parent rather than a branch name.
        parent = repo.git("rev-parse", "HEAD^")
        require(digest(parent, 40), "Manual dispatch has no valid parent commit")
        require(repo.ancestor(parent), "Manual-dispatch parent is not an ancestor of the candidate")
        return parent

    require(digest(base, 40), "Missing or malformed event base SHA")
    require(repo.ancestor(base), "Event base SHA is not an ancestor of the candidate")
    return base


def main():
    repo = Repo(Path.cwd())
    base = resolve_base_sha(
        os.environ.get("BASE_SHA"),
        os.environ.get("EVENT_NAME", os.environ.get("GITHUB_EVENT_NAME", "")),
        os.environ.get("EVENT_REF", os.environ.get("GITHUB_REF", "")),
        os.environ.get("EVENT_CREATED", ""),
        repo,
    )
    data = load_json(repo.read(LEDGER))
    old = load_json(repo.read(LEDGER, base))
    active, migration = validate(data, old, repo, base)
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as out:
            print("active_phase=" + active, file=out)
            print("governance_only=" + str(migration).lower(), file=out)
    print(f"Ledger validation PASS: {active}; P00={data['phases'][0]['status']}; accepted={first_open(data['phases'])}/14; governance_only={str(migration).lower()}")
    print("CI validates structure/lineage only; agent must independently verify authorization, identity, workflow outcome, APK and runtime evidence.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError, ET.ParseError) as exc:
        raise SystemExit(f"Governance validation FAILED: {exc}") from exc
