"""目录探测不得把无匹配文件误判为空间不存在。"""

import unittest

from tests.support import REPO_ROOT, make_tmp, read_text


CREATOR_FORMAT = (
    REPO_ROOT / "skills" / "knowledgebase-creator" / "references" / "standards"
    / "format-standard.md"
)
SETUP_WORKFLOW = (
    REPO_ROOT / "skills" / "knowledgebase-setup" / "references" / "setup-workflow.md"
)


class DirectoryProbeTests(unittest.TestCase):
    def test_empty_category_exists_when_file_search_has_no_match(self):
        root = make_tmp(self)
        empty_category = root / "6-日常经验"
        empty_category.mkdir()

        self.assertFalse((root / "kb-profile.yaml").exists())
        self.assertEqual(list(root.glob("**/*.md")), [])
        self.assertTrue(empty_category.exists())
        self.assertTrue(empty_category.is_dir())
        self.assertIn(empty_category, list(root.iterdir()))

        # 与 A04 主题变体一样，根目录只有配置文件时仍有空分类目录。
        (root / "kb-profile.yaml").write_text("schema_version: 1\n", encoding="utf-8")
        file_matches = [path for path in root.rglob("*") if path.is_file()]
        self.assertEqual(file_matches, [root / "kb-profile.yaml"])
        self.assertIn(empty_category, list(root.iterdir()))
        self.assertTrue(empty_category.is_dir())

    def test_creator_routing_requires_independent_directory_verification(self):
        standard = read_text(CREATOR_FORMAT)
        self.assertIn("独立核验目录，不以文件搜索推断目录不存在", standard)
        self.assertIn("空分类目录仍然存在", standard)
        self.assertIn("缺少 `kb-profile.yaml` 也不等于没有分类", standard)
        self.assertIn("只有完成目录枚举或候选路径存在性核验后", standard)

    def test_setup_probe_requires_directory_enumeration(self):
        workflow = read_text(SETUP_WORKFLOW)
        self.assertIn("目录枚举应独立于文件搜索", workflow)
        self.assertIn("空目录仍须记录", workflow)
        self.assertIn("没有 `kb-profile.yaml` 也不能推断没有分类", workflow)


if __name__ == "__main__":
    unittest.main()
