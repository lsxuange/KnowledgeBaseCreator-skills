"""QUICKSTART 与文档入口的一致性。"""

import re
import unittest

from tests.support import (
    REPO_ROOT,
    SETUP_ASSETS,
    SPEC_DIR,
    make_tmp,
    read_profile,
    read_text,
    write_text,
)

QUICKSTART = REPO_ROOT / "QUICKSTART.md"
README = REPO_ROOT / "README.md"
PACKAGING = REPO_ROOT / "spec" / "packaging.md"
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

MINIMAL_KEYS = {
    "schema_version",
    "kb.name",
    "kb.language",
    "format.platform",
    "format.link_style",
    "structure.preset",
}

SETUP_PROMPT = (
    "用 knowledgebase-setup 帮我建一个生活知识库，主要记录做饭、家庭健康、旅行和日常理财。\n"
    "使用中文和 Obsidian。先给我目录方案和配置，不要直接写文件。"
)
CREATOR_PROMPT = (
    "用 knowledgebase-creator 帮我写一篇“家庭常备药如何分类存放”。\n"
    "先说明需要哪些资料；不要编造来源，不确定的地方要标注。"
)


def text(path):
    return read_text(path).replace("\r\n", "\n")


class QuickstartTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.quickstart = text(QUICKSTART)
        cls.readme = text(README)

    def test_three_steps_in_order(self):
        install = self.quickstart.index("## 1. 安装")
        build = self.quickstart.index("## 2. 建库")
        write = self.quickstart.index("## 3. 写第一篇")
        self.assertLess(install, build)
        self.assertLess(build, write)

    def test_each_step_has_expected_result_and_readme_anchor(self):
        self.assertGreaterEqual(self.quickstart.count("- 预期结果："), 3)
        for anchor in (
            "README.md#安装细节",
            "README.md#profile-解析与目录路由",
            "README.md#常见问题",
        ):
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, self.quickstart)

    def test_prompts_are_verbatim_in_readme_and_quickstart(self):
        for prompt in (SETUP_PROMPT, CREATOR_PROMPT):
            with self.subTest(prompt=prompt.splitlines()[0]):
                self.assertIn(prompt, self.quickstart)
                self.assertIn(prompt, self.readme)

    def test_minimal_config_has_six_required_fields(self):
        match = re.search(r"```yaml\n(.*?)```", self.quickstart, re.S)
        self.assertIsNotNone(match, "QUICKSTART 缺少 yaml 最小配置块")
        root = make_tmp(self)
        path = root / "kb-profile.yaml"
        write_text(path, match.group(1))
        self.assertEqual(set(read_profile(path)), MINIMAL_KEYS)

    def test_no_unverified_runtimes(self):
        for name in ("Cursor", "Copilot", "Windsurf", "Codex", "Qoder"):
            with self.subTest(name=name):
                self.assertNotIn(name, self.quickstart)

    def test_links_to_sample_kb(self):
        self.assertIn("examples/sample-kb", self.quickstart)

    def test_new_and_legacy_library_links_and_confirmation_are_visible(self):
        for value in (self.quickstart, self.readme):
            self.assertIn("examples/seven-category-kb", value)
            self.assertIn("examples/sample-kb", value)
            self.assertIn("notes_dir: .", value)
            self.assertIn("确认前零写入", value)
            self.assertIn("不重复", value)
            self.assertIn("纯日记", value)
        asset = text(SETUP_ASSETS / "START-HERE.md")
        self.assertIn("分类存放", asset)
        self.assertIn("已有库", asset)
        self.assertIn("永久授权", asset)

    def test_length_within_budget(self):
        lines = len(self.quickstart.splitlines())
        self.assertGreaterEqual(lines, 60)
        self.assertLessEqual(lines, 160)


class DocsIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = text(README)
        cls.packaging = text(PACKAGING)
        cls.changelog = text(CHANGELOG)

    def test_readme_lists_onboarding_assets(self):
        self.assertIn("QUICKSTART.md", self.readme)
        self.assertIn("examples/sample-kb", self.readme)
        self.assertIn("validate_markdown.py examples/sample-kb", self.readme)

    def test_packaging_lists_onboarding_assets(self):
        self.assertIn("QUICKSTART.md", self.packaging)
        self.assertIn("examples/", self.packaging)

    def test_changelog_mentions_onboarding_assets(self):
        self.assertIn("QUICKSTART", self.changelog)
        self.assertIn("examples/sample-kb", self.changelog)

    def test_profile_annotations_are_comments_only(self):
        for path in (
            SETUP_ASSETS / "kb-profile.example.yaml",
            SPEC_DIR / "kb-profile.example.yaml",
        ):
            for key, value in read_profile(path).items():
                with self.subTest(path=path.name, key=key):
                    self.assertNotIn("#", value)

    def test_setup_example_marks_required_and_optional(self):
        asset = text(SETUP_ASSETS / "kb-profile.example.yaml")
        self.assertGreaterEqual(asset.count("[必填]"), 6)
        self.assertGreaterEqual(asset.count("[可选"), 9)


if __name__ == "__main__":
    unittest.main()
