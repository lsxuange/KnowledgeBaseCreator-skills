"""端到端冒烟：模拟空目录 -> Setup 建库 -> Creator 写文档。

不使用 LLM、网络或 subprocess；按文档规则搭建 fixture，验证目录树、
kb-profile 最小字段、模板残留与两个脚本的通过状态。
"""

import re
import unittest

from tests.support import (
    CREATOR_ASSETS,
    SETUP_ASSETS,
    assert_windows_safe_path,
    kb_tree,
    links,
    make_tmp,
    parse_json,
    read_profile,
    read_text,
    reset_heading_cache,
    run_main,
    validate,
    write_bytes,
    write_text,
)

TEMPLATES = CREATOR_ASSETS / "templates"
START_HERE = SETUP_ASSETS / "START-HERE.md"
PROFILE = SETUP_ASSETS / "kb-profile.example.yaml"

PRESET_EXTRA_DIRS = {
    "minimal": (),
    "standard": ("inbox",),
    "domain": ("inbox", "notes/生活", "notes/法律"),
}

RESIDUE_MARKERS = (
    "<!--",
    "写作提示",
    "使用方式：",
    "完成前检查",
    "主题名称",
    "TODO",
    "{{",
)

TIP = "这一段是用于验证文档结构的示例内容。"


def render_template(name, title, tail=None):
    text = read_text(TEMPLATES / name).replace("\r\n", "\n")
    text = text.replace("title: 主题名称", f"title: {title}")
    text = text.replace("# 主题名称", f"# {title}")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = []
    for line in text.split("\n"):
        lines.append(line)
        if re.match(r"^#{1,6} \S", line):
            lines.extend(("", TIP))
    text = "\n".join(lines).rstrip("\n") + "\n"
    if tail:
        text += "\n" + tail + "\n"
    return text


def render_profile(source, preset, platform, link_style, attachment_style):
    return (
        "schema_version: 1\n\n"
        "kb:\n"
        '  name: "冒烟测试知识库"\n'
        f"  language: {source['kb.language']}\n\n"
        "format:\n"
        f"  platform: {platform}\n"
        f"  link_style: {link_style}\n"
        f"  frontmatter: {source['format.frontmatter']}\n"
        f"  attachment_style: {attachment_style}\n\n"
        "structure:\n"
        f"  preset: {preset}\n"
        f"  notes_dir: {source['structure.notes_dir']}\n"
        f"  attachment_dir: {source['structure.attachment_dir']}\n\n"
        "review:\n"
        f"  default_volatility: {source['review.default_volatility']}\n"
    )


def expected_tree(preset):
    entries = {
        "attachments",
        "attachments/sample.png",
        "notes",
        "START-HERE.md",
        "kb-profile.yaml",
    }
    entries.update(PRESET_EXTRA_DIRS[preset])
    docs = "notes/生活" if preset == "domain" else "notes"
    entries.add(f"{docs}/认知失调.md")
    entries.add(f"{docs}/番茄工作法.md")
    return sorted(entries)


def build_kb(case, preset, platform="obsidian", link_style="wikilink",
             attachment_style="wikilink"):
    root = make_tmp(case)
    case.assertEqual(kb_tree(root), [])

    for extra in PRESET_EXTRA_DIRS[preset]:
        (root / extra).mkdir(parents=True, exist_ok=True)
    (root / "notes").mkdir(parents=True, exist_ok=True)
    (root / "attachments").mkdir(parents=True, exist_ok=True)

    write_text(root / "START-HERE.md",
               read_text(START_HERE).replace("\r\n", "\n"))
    source = read_profile(PROFILE)
    write_text(
        root / "kb-profile.yaml",
        render_profile(source, preset, platform, link_style, attachment_style),
    )

    docs = root / "notes" / "生活" if preset == "domain" else root / "notes"
    docs.mkdir(parents=True, exist_ok=True)

    if platform == "obsidian":
        concept_tail = "[[番茄工作法]]\n\n![[sample.png]]"
        tutorial_tail = "[[认知失调]]"
    else:
        concept_tail = "[番茄工作法](番茄工作法.md)\n\n![示意图](../attachments/sample.png)"
        tutorial_tail = "[认知失调](认知失调.md)"

    write_text(docs / "认知失调.md",
               render_template("concept-template.md", "认知失调", concept_tail))
    write_text(docs / "番茄工作法.md",
               render_template("tutorial-template.md", "番茄工作法", tutorial_tail))
    write_bytes(root / "attachments" / "sample.png", b"\x89PNG\r\n\x1a\n")
    return root, docs


class SmokeCase(unittest.TestCase):
    def tearDown(self):
        reset_heading_cache()

    def run_json(self, main, root, strict=False):
        argv = [str(root), "--json"]
        if strict:
            argv.append("--strict")
        code, out, err = run_main(main, argv)
        payload = parse_json(out) if out.strip() else {}
        return code, payload

    def json_codes(self, payload):
        return sorted(item["code"] for item in payload.get("findings", []))

    def assert_profile(self, root, preset, platform, link_style,
                       attachment_style):
        profile = read_profile(root / "kb-profile.yaml")
        self.assertEqual(profile["schema_version"], "1")
        self.assertTrue(profile["kb.name"])
        self.assertTrue(profile["kb.language"])
        self.assertEqual(profile["format.platform"], platform)
        self.assertEqual(profile["format.link_style"], link_style)
        self.assertEqual(profile["format.attachment_style"], attachment_style)
        self.assertEqual(profile["structure.preset"], preset)
        self.assertEqual(profile["structure.notes_dir"], "notes")
        self.assertEqual(profile["structure.attachment_dir"], "attachments")
        for key in ("structure.notes_dir", "structure.attachment_dir"):
            self.assertNotIn("..", profile[key])

    def assert_no_residue(self, root, docs):
        checked = [root / "START-HERE.md", docs / "认知失调.md",
                   docs / "番茄工作法.md"]
        for path in checked:
            text = read_text(path)
            for marker in RESIDUE_MARKERS:
                with self.subTest(path=path.name, marker=marker):
                    self.assertNotIn(marker, text)
        for path in checked:
            h1 = [line for line in read_text(path).splitlines()
                  if re.match(r"^# \S", line)]
            self.assertEqual(len(h1), 1, f"{path.name} 应恰好一个 H1")
        profile_text = read_text(root / "kb-profile.yaml")
        self.assertNotIn("我的知识库", profile_text)
        self.assertNotIn("示例", profile_text)


class SetupToCreatorSmokeTests(SmokeCase):
    def test_happy_path_presets(self):
        for preset in ("minimal", "standard", "domain"):
            with self.subTest(preset=preset):
                root, docs = build_kb(self, preset)
                self.assertEqual(kb_tree(root), expected_tree(preset))
                for rel in kb_tree(root):
                    assert_windows_safe_path(self, rel)
                self.assert_profile(root, preset, "obsidian", "wikilink",
                                    "wikilink")
                self.assert_no_residue(root, docs)

                code, payload = self.run_json(validate().main, root, strict=True)
                self.assertEqual(code, 0, payload)
                self.assertEqual(self.json_codes(payload), [])
                code, payload = self.run_json(links().main, root, strict=True)
                self.assertEqual(code, 0, payload)
                self.assertEqual(self.json_codes(payload), [])

    def test_plain_markdown_variant(self):
        root, docs = build_kb(
            self, "standard", platform="plain",
            link_style="markdown", attachment_style="relative",
        )
        self.assert_profile(root, "standard", "plain", "markdown", "relative")
        self.assert_no_residue(root, docs)
        code, payload = self.run_json(validate().main, root, strict=True)
        self.assertEqual(code, 0, payload)
        code, payload = self.run_json(links().main, root, strict=True)
        self.assertEqual(code, 0, payload)

    def test_root_numbered_two_level_asset_fixture(self):
        # 只验证已确认方案的资产和脚本，不执行真实Agent或自动分类。
        root = make_tmp(self)
        docs = root / "1-实用技能" / "1.1-IT与软件工程"
        sibling = root / "6-日常经验"
        write_text(docs / "文件管理.md", "# 文件管理\n\n[复盘](../../6-日常经验/复盘.md)\n")
        write_text(sibling / "复盘.md", "# 复盘\n\n[文件管理](../1-实用技能/1.1-IT与软件工程/文件管理.md)\n")
        source = dict(read_profile(PROFILE))
        source["structure.notes_dir"] = "."
        write_text(root / "kb-profile.yaml",
                   render_profile(source, "domain", "plain", "markdown", "relative"))
        self.assertEqual(read_profile(root / "kb-profile.yaml")["structure.notes_dir"], ".")
        self.assertFalse((root / "notes").exists())
        for main in (validate().main, links().main):
            code, payload = self.run_json(main, root, strict=True)
            self.assertEqual(code, 0, payload)
        for rel in kb_tree(root):
            assert_windows_safe_path(self, rel)

    def test_fixture_is_deterministic(self):
        first, _ = build_kb(self, "domain")
        second, _ = build_kb(self, "domain")
        self.assertEqual(kb_tree(first), kb_tree(second))


class NegativeVariantTests(SmokeCase):
    def test_leftover_template_comment_is_reported(self):
        root, docs = build_kb(self, "standard")
        path = docs / "认知失调.md"
        write_text(path, read_text(path).rstrip("\n")
                   + "\n\n<!-- 完成前检查：仍残留 -->\n")

        code, payload = self.run_json(validate().main, root)
        self.assertEqual(code, 0)
        self.assertIn("TEMPLATE_COMMENT", self.json_codes(payload))
        code, _ = self.run_json(validate().main, root, strict=True)
        self.assertEqual(code, 1)

    def test_dangling_wikilink_warns(self):
        root, docs = build_kb(self, "standard")
        path = docs / "认知失调.md"
        write_text(path, read_text(path).rstrip("\n")
                   + "\n\n[[不存在的笔记]]\n")

        code, payload = self.run_json(links().main, root)
        self.assertEqual(code, 0)
        self.assertIn("NOTE_NOT_FOUND", self.json_codes(payload))
        code, _ = self.run_json(links().main, root, strict=True)
        self.assertEqual(code, 1)

    def test_broken_relative_link_is_error(self):
        root, docs = build_kb(self, "standard")
        path = docs / "认知失调.md"
        write_text(path, read_text(path).rstrip("\n")
                   + "\n\n[x](missing.md)\n")

        code, payload = self.run_json(links().main, root)
        self.assertEqual(code, 1)
        self.assertIn("MD_LINK_MISSING", self.json_codes(payload))

    def test_empty_document_is_error(self):
        root, docs = build_kb(self, "standard")
        write_text(docs / "空白.md", "")

        code, payload = self.run_json(validate().main, root)
        self.assertEqual(code, 1)
        self.assertIn("EMPTY_FILE", self.json_codes(payload))


if __name__ == "__main__":
    unittest.main()
