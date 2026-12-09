"""check_internal_links.py 的契约测试。"""

import unittest

from tests.support import (
    links,
    make_tmp,
    parse_json,
    reset_heading_cache,
    run_main,
    write_bytes,
    write_text,
)


class LinkCase(unittest.TestCase):
    def setUp(self):
        self.tmp = make_tmp(self)
        reset_heading_cache()

    def tearDown(self):
        reset_heading_cache()

    def write(self, rel, text):
        path = self.tmp / rel
        write_text(path, text)
        return path

    def check(self, *paths):
        argv = [str(item) for item in paths] + ["--json"]
        code, out, err = run_main(links().main, argv)
        payload = parse_json(out) if out.strip() else None
        return code, payload

    def codes_of(self, payload):
        return sorted(item["code"] for item in payload["findings"])


class NumberedChinesePathTests(LinkCase):
    def test_two_level_cross_category_and_attachment_targets(self):
        self.write("1-实用技能/1.3-办公工具/月报.md",
                   "# 月报\n\n[规则](../../2-制度与规则/规则.md#金额)\n\n"
                   "[原始数据](../../attachments/一月.csv)\n")
        self.write("2-制度与规则/规则.md", "# 规则\n\n## 金额\n\n说明\n")
        write_text(self.tmp / "attachments" / "一月.csv", "金额\n100\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0, payload)
        self.assertEqual(payload["findings"], [])

    def test_numbered_chinese_missing_target_is_still_an_error(self):
        self.write("6-日常经验/复盘.md", "# 复盘\n\n[x](../7-审美与表达/未建立.md)\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("MD_LINK_MISSING", self.codes_of(payload))


class WikilinkTests(LinkCase):
    def test_resolves_by_stem(self):
        self.write("a.md", "# A\n\n[[b]]\n")
        self.write("b.md", "# B\n\n正文\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0)
        self.assertEqual(payload["findings"], [])

    def test_case_insensitive_stem(self):
        self.write("a.md", "# A\n\n[[B]]\n")
        self.write("b.md", "# B\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_backslash_wikilink(self):
        self.write("a.md", "# A\n\n[[dir\\b]]\n")
        self.write("dir/b.md", "# B\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_alias_and_heading(self):
        self.write("a.md", "# A\n\n[[b#小节|别名]]\n")
        self.write("b.md", "# B\n\n## 小节\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_missing_heading_warns(self):
        self.write("a.md", "# A\n\n[[b#不存在]]\n")
        self.write("b.md", "# B\n\n正文\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0)
        self.assertEqual(self.codes_of(payload), ["HEADING_NOT_FOUND"])

    def test_empty_target_is_error(self):
        self.write("a.md", "# A\n\n[[|别名]]\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 1)
        self.assertEqual(self.codes_of(payload), ["WIKILINK_EMPTY"])

    def test_missing_note_warns(self):
        self.write("a.md", "# A\n\n[[不存在的笔记]]\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0)
        self.assertEqual(self.codes_of(payload), ["NOTE_NOT_FOUND"])

    def test_ambiguous_stem_warns(self):
        self.write("a.md", "# A\n\n[[x]]\n")
        self.write("x.md", "# X\n\n正文\n")
        self.write("sub/x.md", "# X2\n\n正文\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0)
        self.assertEqual(self.codes_of(payload), ["NOTE_AMBIGUOUS"])

    def test_outside_scan_scope_warns(self):
        self.write("notes/a.md", "# A\n\n[[b]]\n")
        self.write("other/b.md", "# B\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp / "notes")[1]),
                         ["NOTE_NOT_FOUND"])
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_chinese_filename(self):
        self.write("a.md", "# A\n\n[[笔记]]\n")
        self.write("笔记.md", "# 笔记\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_drive_letter_wikilink_does_not_crash(self):
        self.write("a.md", "# A\n\n[[C:foo]]\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0)
        self.assertEqual(self.codes_of(payload), ["NOTE_NOT_FOUND"])


class AttachmentTests(LinkCase):
    def test_existing_attachment(self):
        self.write("a.md", "# A\n\n![[pic.png]]\n")
        write_bytes(self.tmp / "attachments" / "pic.png", b"\x89PNG\r\n\x1a\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_missing_attachment_warns(self):
        self.write("a.md", "# A\n\n![[none.png]]\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 0)
        self.assertEqual(self.codes_of(payload), ["ATTACHMENT_NOT_FOUND"])


class MarkdownLinkTests(LinkCase):
    def test_missing_relative_link_is_error(self):
        self.write("a.md", "# A\n\n[x](missing.md)\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 1)
        self.assertEqual(self.codes_of(payload), ["MD_LINK_MISSING"])

    def test_no_suffix_falls_back_to_md(self):
        self.write("a.md", "# A\n\n[x](b)\n")
        self.write("b.md", "# B\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_absolute_link_resolves_against_root(self):
        self.write("notes/a.md", "# A\n\n[x](/notes/a.md)\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_percent_encoded_link(self):
        self.write("a.md", "# A\n\n[x](%E7%A9%BA%20%E6%A0%BC.md)\n")
        self.write("空 格.md", "# 空 格\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_drive_letter_link_is_skipped(self):
        self.write("a.md", "# A\n\n[x](C:/tmp/a.md)\n")
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_missing_image_is_error(self):
        self.write("a.md", "# A\n\n![x](missing.png)\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 1)
        self.assertEqual(self.codes_of(payload), ["IMAGE_MISSING"])

    def test_clickable_image_not_double_counted(self):
        self.write("a.md", "# A\n\n[![x](missing.png)](missing.md)\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(code, 1)
        self.assertEqual(self.codes_of(payload), ["IMAGE_MISSING", "MD_LINK_MISSING"])

    def test_ignored_contexts_and_targets(self):
        text = (
            "# A\n\n```text\n[[不存在]]\n```\n\n"
            "`[[不存在]]`\n\n<!-- [[不存在]] -->\n\n"
            "[外部](https://example.com/a.md)\n"
            "[邮件](mailto:a@example.com)\n"
            "[锚点](#小节)\n"
            "[协议](//example.com/a.md)\n"
            "[数据](data:text/plain,x)\n"
        )
        self.write("a.md", text)
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])

    def test_single_file_argument_indexes_parent(self):
        write_text(self.tmp / "notes" / "a.md", "# A\n\n[[b]]\n")
        self.write("notes/b.md", "# B\n\n正文\n")
        self.assertEqual(self.codes_of(self.check(self.tmp / "notes" / "a.md")[1]), [])


class CacheTests(LinkCase):
    def test_heading_cache_refreshes_after_reset(self):
        self.write("a.md", "# A\n\n[[b#目标]]\n")
        target = self.write("b.md", "# B\n\n正文\n")
        code, payload = self.check(self.tmp)
        self.assertEqual(self.codes_of(payload), ["HEADING_NOT_FOUND"])

        write_text(target, "# B\n\n## 目标\n\n正文\n")
        reset_heading_cache()
        self.assertEqual(self.codes_of(self.check(self.tmp)[1]), [])


if __name__ == "__main__":
    unittest.main()
