"""测试公共工具：脚本加载、临时目录、YAML 子集解析与断言。

只使用 Python 标准库；保持 3.9 兼容。
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "skills" / "knowledgebase-creator" / "scripts"
SETUP_ASSETS = REPO_ROOT / "skills" / "knowledgebase-setup" / "assets"
CREATOR_ASSETS = REPO_ROOT / "skills" / "knowledgebase-creator" / "assets"
SPEC_DIR = REPO_ROOT / "spec"

_MODULES: dict[str, object] = {}


def _load(alias: str, path: Path):
    module = _MODULES.get(alias)
    if module is not None:
        return module
    spec = importlib.util.spec_from_file_location(alias, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载脚本：{path}")
    module = importlib.util.module_from_spec(spec)
    # dataclass 在创建类时需要 sys.modules 中存在该模块，必须先注册再执行。
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    _MODULES[alias] = module
    return module


def validate():
    return _load("kbc_validate_markdown", SCRIPTS / "validate_markdown.py")


def links():
    return _load("kbc_check_internal_links", SCRIPTS / "check_internal_links.py")


def reset_heading_cache() -> None:
    links()._HEADING_CACHE.clear()


def run_main(main, argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def parse_json(text: str) -> dict:
    return json.loads(text)


def codes(findings) -> list[str]:
    return sorted(item.code for item in findings)


def make_tmp(testcase) -> Path:
    directory = tempfile.mkdtemp(prefix="kbc-test-")
    testcase.addCleanup(shutil.rmtree, directory, ignore_errors=True)
    return Path(directory)


def write_text(path: Path, text: str, newline: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=newline) as handle:
        handle.write(text)


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def read_text(path: Path) -> str:
    with open(path, "r", encoding="utf-8", newline="") as handle:
        return handle.read()


def kb_tree(root: Path) -> list[str]:
    """返回排序后的 posix 相对路径（目录与文件都记录）。"""
    entries = set()
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        for name in dirnames:
            entries.add((rel_dir / name).as_posix())
        for name in filenames:
            entries.add((rel_dir / name).as_posix())
    return sorted(entries)


def read_profile(path: Path) -> dict[str, str]:
    """解析本仓库使用的 YAML 子集：顶层标量 + 最多两级 parent.child。"""
    result: dict[str, str] = {}
    parent = None
    with open(path, "r", encoding="utf-8") as handle:
        for raw in handle:
            line = raw.rstrip("\n")
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if line.startswith("\t"):
                raise AssertionError(f"{path} 含制表符缩进：{line!r}")
            indent = len(line) - len(line.lstrip(" "))
            key, sep, value = stripped.partition(":")
            if not sep:
                raise AssertionError(f"{path} 非法行：{line!r}")
            key = key.strip()
            value = value.strip()
            if value[:1] in {"'", '"'}:
                if len(value) < 2 or value[-1] != value[0]:
                    raise AssertionError(f"{path} 引号未闭合：{line!r}")
                value = value[1:-1]
            if indent == 0:
                if value:
                    result[key] = value
                    parent = None
                else:
                    parent = key
            elif indent == 2 and parent:
                result[f"{parent}.{key}"] = value
            else:
                raise AssertionError(f"{path} 不支持的缩进：{line!r}")
    return result


WINDOWS_UNSAFE = set('<>:"/\\|?*')


def assert_windows_safe_path(testcase, rel_path: str) -> None:
    for part in Path(rel_path).parts:
        bad = sorted(set(part) & WINDOWS_UNSAFE)
        testcase.assertFalse(bad, f"{rel_path} 含 Windows 非法字符：{bad}")
        testcase.assertFalse(
            part.endswith((" ", ".")), f"{rel_path} 的路径段以空格或点结尾"
        )
