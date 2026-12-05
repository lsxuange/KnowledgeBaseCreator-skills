"""validate_markdown.py 的契约测试。"""

import unittest

from tests.support import codes, make_tmp, validate, write_bytes, write_text


class ValidateCase(unittest.TestCase):
    def setUp(self):
        self.tmp = make_tmp(self)

    def check(self, text=None, name="note.md", raw=None):
        path = self.tmp / name
        if raw is not None:
            write_bytes(path, raw)
        else:
            write_text(path, text)
        return validate().check_file(path)

    def assertCodes(self, findings, expected):
        self.assertEqual(sorted(codes(findings)), sorted(expected))


class FrontmatterTests(ValidateCase):
    def test_empty_file(self):
        self.assertCodes(self.check(raw=b""), ["EMPTY_FILE"])

    def test_whitespace_only_file(self):
        self.assertCodes(self.check(raw=b" \n \n"), ["EMPTY_FILE"])

    def test_invalid_utf8(self):
        self.assertCodes(self.check(raw=b"\xff\xfe\x00a"), ["ENCODING"])

    def test_utf8_bom_is_accepted(self):
        raw = b"\xef\xbb\xbf" + "# 标题\n\n正文\n".encode("utf-8")
        self.assertCodes(self.check(raw=raw), [])

    def test_leading_blank_warns(self):
        self.assertCodes(self.check("\n# 标题\n\n正文\n"), ["LEADING_BLANK"])

    def test_first_line_horizontal_rule_is_body(self):
        text = "---\n正文第一段\n---\n\n# 标题\n\n正文\n"
        self.assertCodes(self.check(text), [])

    def test_unclosed_frontmatter(self):
        text = "---\ntitle: 示例\n# 标题\n\n正文\n"
        self.assertCodes(self.check(text), ["FM_UNCLOSED"])

    def test_frontmatter_tab(self):
        text = "---\ntitle: 示例\n\taliases: x\n---\n\n# 标题\n\n正文\n"
        self.assertCodes(self.check(text), ["FM_TAB"])

    def test_frontmatter_invalid_line(self):
        text = "---\ntitle: 示例\n这不是键值\n---\n\n# 标题\n\n正文\n"
        self.assertCodes(self.check(text), ["FM_INVALID_LINE"])

    def test_duplicate_frontmatter_key(self):
        text = "---\ntitle: 甲\ntitle: 乙\n---\n\n# 标题\n\n正文\n"
        findings = self.check(text)
        self.assertCodes(findings, ["FM_DUPLICATE_KEY"])
        self.assertIn("第 2 行", findings[0].message)

    def test_unclosed_quote_warns(self):
        text = '---\ntitle: "未闭合\n---\n\n# 标题\n\n正文\n'
        self.assertCodes(self.check(text), ["FM_QUOTE"])

    def test_crlf_file_is_accepted(self):
        self.assertCodes(self.check("# 标题\r\n\r\n正文\r\n"), [])


class HeadingAndSectionTests(ValidateCase):
    def test_empty_heading(self):
        self.assertCodes(self.check("# 标题\n\n###\n\n正文\n"), ["EMPTY_HEADING"])

    def test_missing_h1(self):
        self.assertCodes(self.check("## 小节\n\n正文\n"), ["NO_H1"])

    def test_multiple_h1_reports_second(self):
        findings = self.check("# 甲\n\n正文\n\n# 乙\n\n正文\n")
        multi = [item for item in findings if item.code == "MULTI_H1"]
        self.assertEqual(len(multi), 1)
        self.assertEqual(multi[0].line, 5)

    def test_heading_jump(self):
        self.assertCodes(self.check("# 标题\n\n正文\n\n### 小节\n\n正文\n"),
                         ["HEADING_JUMP"])

    def test_empty_leaf_section(self):
        text = "# 标题\n\n## 空章节\n\n## 有内容\n\n正文\n"
        self.assertCodes(self.check(text), ["EMPTY_SECTION"])

    def test_comment_only_section_is_empty(self):
        text = "# 标题\n\n## 小节\n\n<!-- 只有注释 -->\n"
        self.assertCodes(self.check(text), ["EMPTY_SECTION"])

    def test_parent_section_with_child_is_not_empty(self):
        text = "# 标题\n\n正文\n\n## 小节\n\n正文\n"
        self.assertCodes(self.check(text), [])

    def test_template_skips_section_and_comment_checks(self):
        text = "# 标题\n\n## 引用\n\n<!-- 写作提示：示例 -->\n"
        self.assertCodes(self.check(text, name="x-template.md"), [])

    def test_template_still_reports_unclosed_comment(self):
        text = "# 标题\n\n正文\n\n<!-- 未闭合\n"
        self.assertCodes(self.check(text, name="x-template.md"),
                         ["COMMENT_UNCLOSED"])


class CodeAndContentTests(ValidateCase):
    def test_code_fence_without_language(self):
        self.assertCodes(self.check("# 标题\n\n```\ncode\n```\n"),
                         ["CODE_NO_LANG"])

    def test_code_fence_with_language(self):
        self.assertCodes(self.check("# 标题\n\n```text\ncode\n```\n"), [])

    def test_unclosed_fence(self):
        findings = self.check("# 标题\n\n```text\ncode\n")
        self.assertCodes(findings, ["FENCE_UNCLOSED"])
        self.assertEqual(findings[0].line, 3)

    def test_shorter_closing_fence_does_not_close(self):
        self.assertCodes(self.check("# 标题\n\n````text\ncode\n```\n"),
                         ["FENCE_UNCLOSED"])

    def test_closing_fence_with_info_string_does_not_close(self):
        self.assertCodes(self.check("# 标题\n\n```text\ncode\n```py\n"),
                         ["FENCE_UNCLOSED"])

    def test_tilde_fence_closes(self):
        self.assertCodes(self.check("# 标题\n\n~~~text\ncode\n~~~\n"), [])

    def test_comment_hides_fence(self):
        self.assertCodes(self.check("# 标题\n\n<!--\n```\n-->\n\n正文\n"), [])

    def test_template_comment_marker(self):
        text = "# 标题\n\n<!--\n写作提示：删除我\n-->\n\n正文\n"
        findings = self.check(text)
        self.assertCodes(findings, ["TEMPLATE_COMMENT"])
        self.assertEqual(findings[0].line, 3)

    def test_placeholder_variants(self):
        findings = self.check("# 标题\n\nTODO 待补充 {{名称}}\n")
        self.assertCodes(findings, ["PLACEHOLDER", "PLACEHOLDER", "PLACEHOLDER"])

    def test_placeholder_in_inline_code_ignored(self):
        self.assertCodes(self.check("# 标题\n\n`TODO` 与 `{{x}}` 不是占位\n"), [])

    def test_table_column_mismatch(self):
        text = "# 标题\n\n| 列1 | 列2 |\n| --- | --- |\n| 只有一列 |\n"
        self.assertCodes(self.check(text), ["TABLE_COLUMNS"])

    def test_escaped_pipe_counts_as_one_cell(self):
        text = "# 标题\n\n| a \\| b | c |\n| --- | --- |\n| 1 | 2 |\n"
        self.assertCodes(self.check(text), [])


class CollectFilesTests(ValidateCase):
    def test_skips_reserved_dirs_and_dedupes(self):
        write_text(self.tmp / "notes" / "a.md", "# A\n")
        write_text(self.tmp / ".obsidian" / "b.md", "# B\n")
        write_text(self.tmp / "node_modules" / "c.md", "# C\n")
        write_text(self.tmp / "stray.txt", "x")
        files, errors = validate().collect_files([str(self.tmp)])
        self.assertEqual([item.name for item in files], ["a.md"])
        self.assertEqual(errors, [])

    def test_missing_path_and_non_markdown_file(self):
        write_text(self.tmp / "stray.txt", "x")
        files, errors = validate().collect_files(
            [str(self.tmp / "missing"), str(self.tmp / "stray.txt")]
        )
        self.assertEqual(files, [])
        self.assertEqual(len(errors), 2)
        self.assertIn("路径不存在", errors[0])
        self.assertIn("不是 Markdown 文件", errors[1])


if __name__ == "__main__":
    unittest.main()
