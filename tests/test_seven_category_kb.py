"""根目录七类示例资产；不把静态契约测试视为真实Agent验收。"""

import contextlib
import csv
import io
import re
import shutil
import unittest
from collections import Counter
from pathlib import Path

from tests.support import (
    REPO_ROOT, assert_windows_safe_path, kb_tree, links,
    make_tmp, parse_json, read_profile, read_text, reset_heading_cache,
    run_main, validate,
)

KB = REPO_ROOT / "examples" / "seven-category-kb"
CATEGORIES = (
    "1-实用技能", "2-制度与规则", "3-科学与自然", "4-历史与社会",
    "5-价值与思辨", "6-日常经验", "7-审美与表达",
)
SUBCATEGORIES = (
    "1.1-IT与软件工程", "1.2-生活操作", "1.3-办公工具",
    "1.4-其他职业", "1.5-AI与大模型应用",
)
SCENARIOS = (
    "1-实用技能/1.1-IT与软件工程/Python文件资源管理.md",
    "1-实用技能/1.2-生活操作/教学型号洗衣机过滤器清理.md",
    "1-实用技能/1.3-办公工具/Excel月报合并核对.md",
    "1-实用技能/1.4-其他职业/培训师讲解库存与流量.md",
    "1-实用技能/1.5-AI与大模型应用/AI辅助会议纪要.md",
    "2-制度与规则/内部报销规则.md",
    "3-科学与自然/冰箱保鲜机制.md",
    "4-历史与社会/历史选拔制度比较.md",
    "5-价值与思辨/公平与效率论证.md",
    "6-日常经验/两周专注实践复盘.md",
    "7-审美与表达/电影片段表达分析.md",
    "7-审美与表达/AI公益文案表达比较.md",
)


class SevenCategoryKbTests(unittest.TestCase):
    def tearDown(self):
        reset_heading_cache()

    def test_exact_category_tree_without_notes_or_extra_categories(self):
        self.assertEqual(
            {p.name for p in KB.iterdir() if p.is_dir()},
            set(CATEGORIES) | {"attachments"},
        )
        self.assertEqual(
            {p.name for p in (KB / CATEGORIES[0]).iterdir() if p.is_dir()},
            set(SUBCATEGORIES),
        )
        actual = {p.relative_to(KB).as_posix()
                  for name in CATEGORIES for p in (KB / name).rglob("*.md")}
        self.assertEqual(actual, set(SCENARIOS))
        self.assertFalse((KB / "notes").exists())

    def test_scenarios_have_input_product_rationale_and_limits(self):
        for index, rel in enumerate(SCENARIOS, 1):
            value = read_text(KB / rel)
            with self.subTest(path=rel):
                self.assertIn("S%02d" % index, value)
                for heading in ("## 用户请求", "## 可获得输入", "## 成品",
                                "## 归档理由与三维选择", "## 处理重点与局限"):
                    self.assertIn(heading, value)
                self.assertGreater(len(value), 650)

    def test_declared_article_shapes_use_the_existing_nine_names(self):
        shapes = ("概念认知型", "原理机制型", "规则制度型", "历史演进型",
                  "理论思想型", "方法实践型", "比较辨析型", "现象问题型", "综合专题型")
        for rel in SCENARIOS:
            value = read_text(KB / rel).split("## 归档理由与三维选择", 1)[1]
            with self.subTest(path=rel):
                self.assertTrue(any(shape in value for shape in shapes))
                self.assertNotIn("规则规范型", value)
                self.assertNotIn("机制原理型", value)

    def test_single_h1_no_template_or_placeholder_residue(self):
        for path in KB.rglob("*.md"):
            value = read_text(path)
            with self.subTest(path=path.name):
                self.assertEqual(len(re.findall(r"^# \S", value, re.M)), 1)
                for marker in ("<!--", "{{", "TODO", "待填写", "写作提示", "主题名称"):
                    self.assertNotIn(marker, value)
                self.assertNotIn("[[", value)

    def test_windows_safe_paths(self):
        for rel in kb_tree(KB):
            assert_windows_safe_path(self, rel)

    def test_markdown_strict_clean(self):
        code, out, _ = run_main(validate().main, [str(KB), "--strict", "--json"])
        self.assertEqual(code, 0, out)
        self.assertEqual(parse_json(out)["findings"], [])

    def test_cross_category_and_attachment_links_strict_clean(self):
        code, out, _ = run_main(links().main, [str(KB), "--strict", "--json"])
        self.assertEqual(code, 0, out)
        self.assertEqual(parse_json(out)["findings"], [])
        doc = read_text(KB / SCENARIOS[2])
        self.assertIn("../../2-制度与规则/内部报销规则.md", doc)
        self.assertIn("../../attachments/月报一月.csv", doc)

    def test_python_example_executes_normal_and_exceptional_close(self):
        value = read_text(KB / SCENARIOS[0])
        blocks = re.findall(r"```python\n(.*?)```", value, re.S)
        self.assertEqual(len(blocks), 1)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(compile(blocks[0], "S01-example", "exec"), {})
        self.assertEqual(output.getvalue().strip(), "normal and exceptional close: OK")

    def test_csv_rows_amounts_and_business_keys(self):
        rows = []
        for name in ("月报一月.csv", "月报二月.csv"):
            with (KB / "attachments" / name).open(encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                self.assertEqual(reader.fieldnames, ["月份", "单号", "金额"])
                rows.extend(reader)
        self.assertEqual(len(rows), 4)
        totals = Counter()
        for row in rows:
            totals[row["月份"]] += int(row["金额"])
        self.assertEqual(dict(totals), {"2026-01": 300, "2026-02": 400})
        self.assertEqual(sum(totals.values()), 700)
        keys = [(row["月份"], row["单号"]) for row in rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_log_totals_are_derived_from_full_input(self):
        value = read_text(KB / "attachments" / "教学输入.md")
        rows = re.findall(r"D\d+：完成(\d+)，主动切换(\d+)", value)
        self.assertEqual(len(rows), 10)
        for start, expected in ((0, (5, 12)), (5, (9, 4))):
            self.assertEqual(
                tuple(sum(int(row[i]) for row in rows[start:start + 5]) for i in (0, 1)),
                expected,
            )
        result = read_text(KB / SCENARIOS[9])
        for token in ("同时", "另一个解释", "没有对照", "合成", "不是"):
            self.assertIn(token, result)

    def test_synthetic_and_unverified_status_is_explicit(self):
        for index in (0, 1, 2, 3, 4, 5, 8, 9, 10, 11):
            with self.subTest(scenario=index + 1):
                self.assertIn("假设示例", read_text(KB / SCENARIOS[index]))
        for index in (4, 11):
            self.assertIn("没有调用" if index == 4 else "未调用",
                          read_text(KB / SCENARIOS[index]))
        self.assertIn("界面", read_text(KB / SCENARIOS[2]))
        self.assertIn("不存在于市场", read_text(KB / SCENARIOS[1]))
        self.assertIn("未取得原典或专业研究正文", read_text(KB / SCENARIOS[7]))

    def test_six_boundaries_and_negative_variants_exist(self):
        value = read_text(KB / "attachments" / "边界案例.md")
        self.assertEqual(re.findall(r"^## (B\d{2})", value, re.M),
                         ["B%02d" % i for i in range(1, 7)])
        for token in ("型号未知", "版本不明", "规则失效", "目录冲突", "不重复询问"):
            self.assertIn(token, value)

    def test_only_one_copy_of_cross_category_product(self):
        name = Path(SCENARIOS[-1]).name
        self.assertEqual(len(list(KB.rglob(name))), 1)
        self.assertIn("AI公益文案表达比较", read_text(KB / SCENARIOS[4]))

    def test_sources_have_actual_scope_and_failures(self):
        value = read_text(KB / "attachments" / "来源核验记录.md")
        for token in ("docs.python.org", "learn.microsoft.com", "fda.gov",
                      "获取失败", "PMC10880917", "已排除", "未取得全文"):
            self.assertIn(token, value)

    def test_eight_real_sessions_are_separate_and_unexecuted(self):
        value = read_text(REPO_ROOT / "examples" / "acceptance" / "seven-category-sessions.md")
        self.assertEqual(len(re.findall(r"^## A\d{2}.*未执行$", value, re.M)), 8)
        self.assertIn("未执行真实独立Agent会话", value)
        self.assertIn("fixture不是Agent执行证据", value)

    def test_runtime_examples_are_self_contained(self):
        root = REPO_ROOT / "skills" / "knowledgebase-creator"
        for name in ("reflection-example.md", "appreciation-example.md", "expression-example.md"):
            value = read_text(root / "references" / "examples" / name)
            self.assertIn(name, read_text(root / "SKILL.md"))
            self.assertNotIn("examples/seven-category-kb", value)
            self.assertNotIn("knowledgebase-setup/", value)
            self.assertIn("## 成品节选", value)
            self.assertIn("## 处理说明", value)

    def test_start_here_indexes_all_scenarios(self):
        value = read_text(KB / "START-HERE.md")
        for rel in SCENARIOS:
            self.assertIn(rel, value)

    def test_each_skill_assets_validate_when_copied_independently(self):
        for name in ("knowledgebase-setup", "knowledgebase-creator"):
            with self.subTest(skill=name):
                copied = make_tmp(self) / name
                shutil.copytree(REPO_ROOT / "skills" / name, copied,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                entry = read_text(copied / "SKILL.md")
                self.assertTrue(entry.startswith("---\n"))
                self.assertIn("name: " + name, entry)
                self.assertIn("description:", entry)
                for path in copied.rglob("*.md"):
                    value = read_text(path)
                    for target in re.findall(r"\]\(([^)]+)\)", value):
                        if "://" in target or target.startswith("#"):
                            continue
                        resolved = (path.parent / target.split("#", 1)[0]).resolve()
                        self.assertTrue(resolved.is_relative_to(copied.resolve()),
                                        "Skill链接越界: " + target)
                for main in (validate().main, links().main):
                    code, out, _ = run_main(main, [str(copied), "--strict", "--json"])
                    self.assertEqual(code, 0, out)

    def test_root_two_level_asset_smoke(self):
        # 复制已存在资产验证路径和契约；不是运行Setup/Creator会话。
        root = make_tmp(self) / "七类测试库"
        shutil.copytree(KB, root)
        self.assertTrue((root / SCENARIOS[0]).is_file())
        self.assertTrue((root / SCENARIOS[-1]).is_file())
        self.assertEqual(read_profile(root / "kb-profile.yaml")["structure.notes_dir"], ".")
        for check in (validate().main, links().main):
            code, out, _ = run_main(check, [str(root), "--strict", "--json"])
            self.assertEqual(code, 0, out)
        self.assertFalse((root / "notes").exists())


if __name__ == "__main__":
    unittest.main()
