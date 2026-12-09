"""两份 kb-profile 示例的字段与组合一致性。"""

import unittest

from tests.support import REPO_ROOT, SETUP_ASSETS, SPEC_DIR, read_profile, read_text

MINIMAL_KEYS = (
    "schema_version",
    "kb.name",
    "kb.language",
    "format.platform",
    "format.link_style",
    "structure.preset",
)


def combo_is_legal(platform, link_style, attachment_style):
    if platform == "plain":
        return link_style == "markdown" and attachment_style == "relative"
    if platform == "obsidian":
        return (link_style in {"markdown", "wikilink"}
                and attachment_style in {"relative", "wikilink"})
    if platform == "other":
        return link_style == "markdown" and attachment_style == "relative"
    return False


class KbProfileConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = read_profile(SPEC_DIR / "kb-profile.example.yaml")
        cls.asset = read_profile(
            SETUP_ASSETS / "kb-profile.example.yaml"
        )

    def test_both_examples_parse(self):
        self.assertTrue(self.spec)
        self.assertTrue(self.asset)

    def test_schema_version_is_one(self):
        self.assertEqual(self.spec["schema_version"], "1")
        self.assertEqual(self.asset["schema_version"], "1")

    def test_six_minimal_fields_present(self):
        for name, profile in (("spec", self.spec), ("assets", self.asset)):
            for key in MINIMAL_KEYS:
                with self.subTest(example=name, key=key):
                    self.assertIn(key, profile)
                    self.assertTrue(profile[key].strip())

    def test_minimal_values_agree_except_name(self):
        for key in MINIMAL_KEYS:
            if key == "kb.name":
                continue
            with self.subTest(key=key):
                self.assertEqual(self.spec[key], self.asset[key])

    def test_shared_values_do_not_drift(self):
        shared = (set(self.spec) & set(self.asset)) - {"kb.name"}
        self.assertTrue(shared)
        for key in sorted(shared):
            with self.subTest(key=key):
                self.assertEqual(self.spec[key], self.asset[key])

    def test_platform_combo_is_legal(self):
        for name, profile in (("spec", self.spec), ("assets", self.asset)):
            with self.subTest(example=name):
                self.assertTrue(combo_is_legal(
                    profile["format.platform"],
                    profile["format.link_style"],
                    profile["format.attachment_style"],
                ))

    def test_structure_dirs_are_root_relative(self):
        for name, profile in (("spec", self.spec), ("assets", self.asset)):
            for key in ("structure.notes_dir", "structure.attachment_dir"):
                value = profile[key]
                with self.subTest(example=name, key=key):
                    self.assertNotIn("..", value)
                    self.assertFalse(value.startswith(("/", "\\")))
                    if key == "structure.attachment_dir":
                        self.assertTrue(value == "none" or bool(value))
                    else:
                        self.assertTrue(bool(value))

    def test_standard_preset_uses_documented_dirs(self):
        for name, profile in (("spec", self.spec), ("assets", self.asset)):
            with self.subTest(example=name):
                self.assertEqual(profile["structure.preset"], "standard")
                self.assertEqual(profile["structure.notes_dir"], "notes")
                self.assertEqual(
                    profile["structure.attachment_dir"], "attachments"
                )

    def test_root_domain_and_legacy_profile_values_are_both_preserved(self):
        root = read_profile(REPO_ROOT / "examples" / "seven-category-kb" / "kb-profile.yaml")
        self.assertEqual(root["schema_version"], "1")
        self.assertEqual(root["structure.preset"], "domain")
        self.assertEqual(root["structure.notes_dir"], ".")
        self.assertEqual(root["format.platform"], "plain")
        self.assertTrue(combo_is_legal(root["format.platform"], root["format.link_style"],
                                       root["format.attachment_style"]))
        for key in MINIMAL_KEYS:
            self.assertTrue(root[key])
        for profile in (self.spec, self.asset):
            self.assertEqual(profile["structure.notes_dir"], "notes")
            self.assertEqual(profile["structure.preset"], "standard")

    def test_new_recommendation_is_distinct_from_missing_field_default(self):
        for rel in ("spec/kb-profile.md", "spec/compatibility.md",
                    "skills/knowledgebase-setup/references/structure-presets.md"):
            value = read_text(REPO_ROOT / rel)
            with self.subTest(path=rel):
                self.assertIn("domain", value)
                self.assertIn("notes_dir", value)
                self.assertIn("notes", value)
                self.assertIn("默认", value)

    def test_comment_lines_do_not_create_keys(self):
        for name, profile in (("spec", self.spec), ("assets", self.asset)):
            with self.subTest(example=name):
                self.assertNotIn("plain", profile)
                self.assertNotIn("obsidian", profile)


if __name__ == "__main__":
    unittest.main()
