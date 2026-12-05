"""两个脚本的命令行契约：退出码、--strict、--json 与参数错误。"""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tests.support import (
    links,
    make_tmp,
    parse_json,
    reset_heading_cache,
    run_main,
    validate,
    write_text,
)


def call_without_args(testcase, main):
    out, err = io.StringIO(), io.StringIO()
    with testcase.assertRaises(SystemExit) as raised:
        with redirect_stdout(out), redirect_stderr(err):
            main([])
    testcase.assertEqual(raised.exception.code, 2)


class ValidateCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = make_tmp(self)

    def path(self, name, text):
        target = self.tmp / name
        write_text(target, text)
        return target

    def test_clean_document_exits_0(self):
        target = self.path("a.md", "# 标题\n\n正文\n")
        code, out, err = run_main(validate().main, [str(target)])
        self.assertEqual(code, 0, err)
        self.assertIn("检查 1 个文件：0 个 ERROR，0 个 WARNING", out)

    def test_error_exits_1(self):
        target = self.path("empty.md", "")
        code, out, err = run_main(validate().main, [str(target)])
        self.assertEqual(code, 1)
        self.assertIn("EMPTY_FILE", out)

    def test_no_arguments_exits_2(self):
        call_without_args(self, validate().main)

    def test_missing_path_exits_2(self):
        code, out, err = run_main(
            validate().main, [str(self.tmp / "nope")]
        )
        self.assertEqual(code, 2)
        self.assertIn("路径不存在", out)
        self.assertIn("[ERROR] PATH", out)

    def test_empty_directory_exits_2_with_stderr(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        code, out, err = run_main(validate().main, [str(empty)])
        self.assertEqual(code, 2)
        self.assertIn("未找到任何 Markdown 文件", err)

    def test_non_markdown_file_exits_2(self):
        target = self.path("notes.txt", "x")
        code, out, err = run_main(validate().main, [str(target)])
        self.assertEqual(code, 2)
        self.assertIn("不是 Markdown 文件", out)

    def test_valid_and_bad_path_exits_1_with_path_finding(self):
        target = self.path("a.md", "# 标题\n\n正文\n")
        code, out, err = run_main(
            validate().main, [str(target), str(self.tmp / "nope")]
        )
        self.assertEqual(code, 1)
        self.assertIn("PATH", out)

    def test_warning_is_0_unless_strict(self):
        target = self.path("warn.md", "## 小节\n\n正文\n")
        code, out, err = run_main(validate().main, [str(target)])
        self.assertEqual(code, 0)
        self.assertIn("NO_H1", out)
        strict_code, _, _ = run_main(
            validate().main, [str(target), "--strict"]
        )
        self.assertEqual(strict_code, 1)

    def test_json_shape_and_unescaped_cjk(self):
        target = self.path("warn.md", "## 小节\n\n正文\n")
        code, out, err = run_main(
            validate().main, [str(target), "--json"]
        )
        self.assertEqual(code, 0)
        payload = parse_json(out)
        self.assertEqual(
            sorted(payload), ["checked_files", "findings", "summary"]
        )
        self.assertEqual(payload["summary"]["files"], 1)
        self.assertEqual(payload["summary"]["errors"], 0)
        self.assertEqual(payload["summary"]["warnings"], 1)
        finding = payload["findings"][0]
        self.assertEqual(
            sorted(finding),
            ["code", "level", "line", "message", "path"],
        )
        self.assertEqual(finding["code"], "NO_H1")
        self.assertIn("未找到一级标题", out)


class LinksCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = make_tmp(self)
        reset_heading_cache()

    def tearDown(self):
        reset_heading_cache()

    def test_clean_exits_0(self):
        write_text(self.tmp / "a.md", "# A\n\n[[b]]\n")
        write_text(self.tmp / "b.md", "# B\n\n正文\n")
        code, out, err = run_main(links().main, [str(self.tmp)])
        self.assertEqual(code, 0, err)
        self.assertIn("检查 2 个文件", out)

    def test_error_exits_1(self):
        write_text(self.tmp / "a.md", "# A\n\n[x](missing.md)\n")
        code, out, err = run_main(links().main, [str(self.tmp)])
        self.assertEqual(code, 1)
        self.assertIn("MD_LINK_MISSING", out)

    def test_empty_directory_exits_2(self):
        code, out, err = run_main(links().main, [str(self.tmp)])
        self.assertEqual(code, 2)
        self.assertIn("未找到任何 Markdown 文件", err)

    def test_no_arguments_exits_2(self):
        call_without_args(self, links().main)

    def test_warning_is_0_unless_strict(self):
        write_text(self.tmp / "a.md", "# A\n\n[[不存在]]\n")
        code, _, _ = run_main(links().main, [str(self.tmp)])
        self.assertEqual(code, 0)
        strict_code, _, _ = run_main(
            links().main, [str(self.tmp), "--strict"]
        )
        self.assertEqual(strict_code, 1)

    def test_json_finding_has_link_field(self):
        write_text(self.tmp / "a.md", "# A\n\n[[不存在]]\n")
        code, out, err = run_main(
            links().main, [str(self.tmp), "--json"]
        )
        self.assertEqual(code, 0)
        finding = parse_json(out)["findings"][0]
        self.assertEqual(
            sorted(finding),
            ["code", "level", "line", "link", "message", "path"],
        )
        self.assertEqual(finding["link"], "[[不存在]]")
        self.assertEqual(finding["code"], "NOTE_NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
