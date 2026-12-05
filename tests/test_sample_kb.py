"""示例知识库快照：布局、配置、链接与 strict 检查。"""

import re
import unittest

from tests.support import (
    REPO_ROOT,
    SETUP_ASSETS,
    assert_windows_safe_path,
    kb_tree,
    links,
    parse_json,
    read_profile,
    read_text,
    reset_heading_cache,
    run_main,
    validate,
)

SAMPLE_KB = REPO_ROOT / "examples" / "sample-kb"
ASSET_PROFILE = SETUP_ASSETS / "kb-profile.example.yaml"

MINIMAL_KEYS = (
    "schema_version",
    "kb.name",
    "kb.language",
    "format.platform",
    "format.link_style",
    "structure.preset",
)

RESIDUE_MARKERS = (
    "<!--",
    "写作提示",
    "使用方式：",
    "完成前检查",
    "主题名称",
    "TODO",
    "{{",
    "待补充",
    "待填写",
)

EXPECTED_TREE = sorted({
    "START-HERE.md",
    "kb-profile.yaml",
    "notes",
    "notes/认知失调.md",
    "notes/冰箱为什么能保鲜.md",
    "notes/番茄工作法.md",
    "inbox",
    "inbox/冷冻肉能放多久.md",
    "attachments",
    "attachments/冰箱温区示意.svg",
})

EXPECTED_LINKS = {
    "notes/认知失调.md": ("[[冰箱为什么能保鲜]]", "[[番茄工作法]]"),
    "notes/冰箱为什么能保鲜.md": ("[[认知失调]]", "[[番茄工作法]]"),
    "notes/番茄工作法.md": ("[[认知失调]]", "[[冰箱为什么能保鲜]]"),
    "inbox/冷冻肉能放多久.md": ("[[冰箱为什么能保鲜]]",),
}


def combo_is_legal(platform, link_style, attachment_style):
    if platform == "plain":
        return link_style == "markdown" and attachment_style == "relative"
    if platform == "obsidian":
        return (link_style in {"markdown", "wikilink"}
                and attachment_style in {"relative", "wikilink"})
    if platform == "other":
        return link_style == "markdown" and attachment_style == "relative"
    return False


class SampleKbTests(unittest.TestCase):
    def tearDown(self):
        reset_heading_cache()

    def run_json(self, main, strict=True):
        argv = [str(SAMPLE_KB), "--json"]
        if strict:
            argv.append("--strict")
        code, out, _ = run_main(main, argv)
        return code, parse_json(out) if out.strip() else {}

    def test_layout_matches_snapshot(self):
        self.assertEqual(kb_tree(SAMPLE_KB), EXPECTED_TREE)

    def test_paths_are_windows_safe(self):
        for rel in kb_tree(SAMPLE_KB):
            with self.subTest(path=rel):
                assert_windows_safe_path(self, rel)

    def test_start_here_is_asset_copy(self):
        asset = read_text(SETUP_ASSETS / "START-HERE.md").replace("\r\n", "\n")
        sample = read_text(SAMPLE_KB / "START-HERE.md").replace("\r\n", "\n")
        self.assertEqual(sample, asset)

    def test_profile_matches_contract(self):
        profile = read_profile(SAMPLE_KB / "kb-profile.yaml")
        asset = read_profile(ASSET_PROFILE)

        self.assertEqual(profile["schema_version"], "1")
        for key in MINIMAL_KEYS:
            with self.subTest(key=key):
                self.assertIn(key, profile)
                self.assertTrue(profile[key].strip())

        self.assertTrue(combo_is_legal(
            profile["format.platform"],
            profile["format.link_style"],
            profile["format.attachment_style"],
        ))
        self.assertEqual(profile["structure.preset"], "standard")
        self.assertEqual(profile["structure.notes_dir"], "notes")
        self.assertEqual(profile["structure.attachment_dir"], "attachments")

        for key in ("structure.notes_dir", "structure.attachment_dir"):
            value = profile[key]
            self.assertNotIn("..", value)
            self.assertFalse(value.startswith(("/", "\\")))

        shared = (set(profile) & set(asset)) - {"kb.name"}
        self.assertTrue(shared)
        for key in sorted(shared):
            with self.subTest(shared=key):
                self.assertEqual(profile[key], asset[key])

    def test_validate_strict_is_clean(self):
        code, payload = self.run_json(validate().main)
        self.assertEqual(code, 0, payload)
        self.assertEqual(payload.get("findings"), [])

    def test_links_strict_is_clean(self):
        code, payload = self.run_json(links().main)
        self.assertEqual(code, 0, payload)
        self.assertEqual(payload.get("findings"), [])

    def test_single_h1_and_no_residue(self):
        for path in sorted(SAMPLE_KB.rglob("*.md")):
            text = read_text(path)
            h1 = [line for line in text.splitlines() if re.match(r"^# \S", line)]
            with self.subTest(path=path.name):
                self.assertEqual(len(h1), 1, "应恰好一个 H1")
            for marker in RESIDUE_MARKERS:
                with self.subTest(path=path.name, marker=marker):
                    self.assertNotIn(marker, text)

    def test_link_graph_is_connected(self):
        for rel, targets in EXPECTED_LINKS.items():
            text = read_text(SAMPLE_KB / rel)
            for target in targets:
                with self.subTest(path=rel, target=target):
                    self.assertIn(target, text)

    def test_attachment_embed_resolves(self):
        doc = read_text(SAMPLE_KB / "notes" / "冰箱为什么能保鲜.md")
        self.assertIn("![[冰箱温区示意.svg]]", doc)
        svg = SAMPLE_KB / "attachments" / "冰箱温区示意.svg"
        self.assertTrue(svg.is_file())
        self.assertGreater(svg.stat().st_size, 0)

    def test_evidence_records_are_optional_and_unique(self):
        evidence_docs = [
            path for path in (SAMPLE_KB / "notes").glob("*.md")
            if "## 附：证据记录（可选）" in read_text(path)
        ]
        self.assertEqual(len(evidence_docs), 2)
        for path in evidence_docs:
            text = read_text(path)
            with self.subTest(path=path.name):
                self.assertIn(
                    "| 主张 | 类型 | 来源 | 位置 | 支持程度 | 局限 |", text
                )
                self.assertIn("E3", text)

        for path in (SAMPLE_KB / "kb-profile.yaml",
                     SAMPLE_KB / "START-HERE.md"):
            text = read_text(path)
            for token in ("E0", "E1", "E2", "E3"):
                with self.subTest(path=path.name, token=token):
                    self.assertNotIn(token, text)


if __name__ == "__main__":
    unittest.main()
