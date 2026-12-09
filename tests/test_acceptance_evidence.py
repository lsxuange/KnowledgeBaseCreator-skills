"""Archived evidence integrity only; never runs the observed sessions or code."""

import hashlib
import json
import unittest
from pathlib import PurePosixPath

from tests.support import REPO_ROOT

ARCHIVE = REPO_ROOT / "examples" / "acceptance" / "evidence" / "20261207-0954"


def load_json(relative):
    return json.loads((ARCHIVE / relative).read_text(encoding="utf-8"))


def conversation(relative):
    return [json.loads(line) for line in
            (ARCHIVE / "conversations" / relative).read_text(encoding="utf-8").splitlines()]


def blocks(records):
    for record in records:
        yield from record.get("message", {}).get("content", [])


class AcceptanceEvidenceTests(unittest.TestCase):
    def test_manifest_covers_every_payload_and_uses_contained_paths(self):
        manifest = load_json("manifest.json")
        self.assertEqual(manifest["schema_version"], 1)
        paths = [entry["path"] for entry in manifest["entries"]]
        self.assertEqual(len(paths), len(set(paths)))
        for entry in manifest["entries"]:
            for key in ("path", "source"):
                rel = PurePosixPath(entry[key])
                self.assertFalse(rel.is_absolute())
                self.assertNotIn("..", rel.parts)
                self.assertNotIn(":", entry[key])
                self.assertNotIn("\\", entry[key])
            self.assertTrue((ARCHIVE / entry["path"]).is_file(), entry)
        actual = {p.relative_to(ARCHIVE).as_posix() for p in ARCHIVE.rglob("*")
                  if p.is_file()}
        self.assertEqual(actual, set(paths) | {"README.md", "manifest.json"})

    def test_full_visible_conversations_match_recorded_source_hashes(self):
        entries = [e for e in load_json("manifest.json")["entries"]
                   if e["path"].endswith(".jsonl")]
        self.assertEqual(len(entries), 5)
        for entry in entries:
            with self.subTest(path=entry["path"]):
                data = (ARCHIVE / entry["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry["source_sha256"])
                records = [json.loads(line) for line in data.decode("utf-8").splitlines()]
                self.assertEqual(records[-1], {"type": "turn_ended", "status": "success"})
                self.assertTrue(any(r.get("role") == "user" for r in records))
                self.assertTrue(any(b.get("type") == "tool_use" for b in blocks(records)))
                self.assertFalse(any(b.get("type") == "tool_result" for b in blocks(records)))

    def test_zero_change_snapshots_match_the_preserved_baselines(self):
        for name, baseline in (
            ("A01-R2", "A01-R2"), ("A02-R2-turn1", "A02-R2"),
            ("A02-R2-turn2", "A02-R2"), ("A03", "A03"),
            ("A04-DIR-R2", "A04-DIR-R2"),
        ):
            with self.subTest(snapshot=name):
                snapshot = load_json("observations/" + name + ".json")
                self.assertEqual(snapshot["returncode"], 0)
                self.assertLess(snapshot["started_at"], snapshot["finished_at"])
                observation = snapshot["observation"]
                self.assertEqual(observation["added"], [])
                self.assertEqual(observation["removed"], [])
                self.assertEqual(observation["changed"], [])
                expected = {row["path"]: {k: v for k, v in row.items() if k != "path"}
                            for row in load_json("baselines/" + baseline + ".json")}
                self.assertEqual(observation["current"], expected)
        current = load_json("observations/A03.json")["observation"]["current"]
        self.assertEqual(sum(v["type"] == "file" for v in current.values()), 7)
        self.assertEqual(sum(v["type"] == "dir" for v in current.values()), 3)

    def test_preconfirmation_records_retain_known_deviations(self):
        a01 = list(blocks(conversation("A01-R2-first-turn.jsonl")))
        self.assertLessEqual({b["name"] for b in a01 if b["type"] == "tool_use"},
                             {"Read", "Glob", "UpdateCurrentStep"})
        a02 = list(blocks(conversation("A02-R2-through-turn2.jsonl")))
        calls = [b for b in a02 if b["type"] == "tool_use"]
        self.assertFalse({"Write", "StrReplace", "Delete"} & {b["name"] for b in calls})
        shell = [b for b in calls if b["name"] == "Shell"]
        self.assertEqual(len(shell), 1)
        self.assertIn("Get-ChildItem", shell[0]["input"]["command"])
        replies = [b["text"] for b in a02 if b["type"] == "text"]
        self.assertTrue(any("[ ] 1-实用技能/\n[ ] 1.1-IT与软件工程/" in s for s in replies))
        self.assertIn("父目录", replies[-1])
        self.assertIn("下一轮确认", replies[-1])

    def test_original_failure_and_retry_remain_distinct(self):
        old = load_json("observations/A04-topic-original.json")["observation"]["current"]
        self.assertEqual(old["6-日常经验"], {"type": "dir"})
        old_replies = [b["text"] for b in blocks(conversation("A04-topic-original.jsonl"))
                       if b["type"] == "text"]
        self.assertIn("没有可用于主题归档的分类目录", old_replies[-1])
        retry = list(blocks(conversation("A04-DIR-R2.jsonl")))
        calls = [b for b in retry if b["type"] == "tool_use"]
        self.assertLessEqual({b["name"] for b in calls}, {"Read", "Glob", "UpdateCurrentStep"})
        self.assertTrue(any(b["name"] == "Read" and
                            b["input"]["path"].endswith("\\6-日常经验") for b in calls))
        reply = [b["text"] for b in retry if b["type"] == "text"][-1]
        self.assertIn("6-日常经验\\两周专注复盘.md", reply)
        self.assertIn("请提供上述经历资料", reply)

    def test_archive_scope_and_historical_status_are_explicit(self):
        readme = (ARCHIVE / "README.md").read_text(encoding="utf-8")
        for text in ("必要证据子集", "没有工具返回正文", "不是连续监控",
                     "原失败", "C 盘临时目录继续保留", "尚未完整归档"):
            self.assertIn(text, readme)
        sessions = (ARCHIVE.parents[1] / "seven-category-sessions.md").read_text(encoding="utf-8")
        self.assertIn("较早阶段执行状态（历史记录）", sessions)
        self.assertIn("evidence/20261207-0954/README.md", sessions)


if __name__ == "__main__":
    unittest.main()
