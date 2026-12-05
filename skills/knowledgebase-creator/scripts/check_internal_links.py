#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查 Obsidian 知识库中的内部链接与相对路径链接。

支持：
    [[笔记名称]]
    [[笔记名称|显示文本]]
    [[笔记名称#标题]]
    [[笔记名称#标题|显示文本]]
    [[目录/笔记名称]]
    以及 Markdown 相对路径链接 [文本](相对路径.md)
    和 Markdown 图片引用 ![说明](相对路径.png)（可带 title）

判断边界：
    - Wikilink 基于名称解析，目标笔记可能尚未创建，无法解析时记为 WARNING。
    - Markdown 相对路径可以确定目标位置，文件缺失记为 ERROR。
    - Markdown 图片引用的相对路径缺失记为 ERROR（IMAGE_MISSING）；空目标、
      # 锚点、// 开头与带 scheme（http/https/data 等）的目标跳过。
    - 行内代码、代码块与 HTML 注释内的链接和图片不检查。
    - 扫描范围由传入路径决定：传入子目录时索引范围缩小，指向目录外笔记或
      附件的链接可能被报为缺失；需要完整解析时传入知识库根目录。
    - 不判断链接内容是否在语义上相关，也不修改任何文件。

用法：
    python scripts/check_internal_links.py <知识库根目录>
    python scripts/check_internal_links.py <知识库根目录> [--strict]
    python scripts/check_internal_links.py <知识库根目录> [--json]

退出码：
    0  没有 ERROR（使用 --strict 时还要求没有 WARNING）
    1  存在 ERROR，或 --strict 下存在 WARNING
    2  参数或路径错误，未检查任何文件
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from urllib.parse import unquote

MD_SUFFIXES = {".md", ".markdown"}
SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules", "__pycache__"}

WIKILINK = re.compile(r"(!?)\[\[([^\[\]\n]+?)\]\]")
MARKDOWN_LINK = re.compile(
    r"(?<!!)\[([^\]\n]*)\]\(([^)\s]+)(?:\s+[\"'][^\"'\n]*[\"'])?\)"
)
IMAGE = re.compile(
    r"!\[([^\]\n]*)\]\(([^)\s]+)(?:\s+[\"'][^\"'\n]*[\"'])?\)"
)
FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    level: str
    code: str
    link: str
    message: str


def collect_paths(raw_paths: list[str]) -> tuple[list[Path], list[Path], list[str]]:
    """返回 (Markdown 文件, 扫描根目录, 错误信息)。"""
    files: set[Path] = set()
    roots: list[Path] = []
    errors: list[str] = []

    for raw in raw_paths:
        path = Path(raw)
        if not path.exists():
            errors.append(f"路径不存在：{raw}")
            continue
        if path.is_file():
            if path.suffix.lower() in MD_SUFFIXES:
                files.add(path.resolve())
                roots.append(path.resolve().parent)
            else:
                errors.append(f"不是 Markdown 文件：{raw}")
            continue
        if path.is_dir():
            roots.append(path.resolve())
            for item in path.rglob("*"):
                if not item.is_file() or item.suffix.lower() not in MD_SUFFIXES:
                    continue
                try:
                    rel_parts = item.relative_to(path).parts
                except ValueError:
                    rel_parts = item.parts
                if any(part in SKIP_DIRS for part in rel_parts):
                    continue
                files.add(item.resolve())

    unique_roots: list[Path] = []
    for root in roots:
        if root not in unique_roots:
            unique_roots.append(root)
    return sorted(files), unique_roots, errors


def markdown_under_roots(roots: list[Path]) -> list[Path]:
    """收集扫描范围内的全部 Markdown 文件，用于按名称解析链接。

    单文件检查时，目标笔记可能不在待检查列表中；索引必须覆盖整个扫描根目录。
    """
    result: set[Path] = set()
    for root in roots:
        if not root.is_dir():
            continue
        for item in root.rglob("*"):
            if not item.is_file() or item.suffix.lower() not in MD_SUFFIXES:
                continue
            try:
                rel_parts = item.relative_to(root).parts
            except ValueError:
                rel_parts = item.parts
            if any(part in SKIP_DIRS for part in rel_parts):
                continue
            result.add(item.resolve())
    return sorted(result)


def build_indexes(files: list[Path], roots: list[Path]) -> tuple[dict[str, list[Path]], dict[str, list[Path]]]:
    by_stem: dict[str, list[Path]] = {}
    for path in files:
        by_stem.setdefault(path.stem.casefold(), []).append(path)

    all_files: dict[str, list[Path]] = {}
    for root in roots:
        if not root.is_dir():
            continue
        for item in root.rglob("*"):
            if not item.is_file():
                continue
            try:
                rel_parts = item.relative_to(root).parts
            except ValueError:
                rel_parts = item.parts
            if any(part in SKIP_DIRS for part in rel_parts):
                continue
            all_files.setdefault(item.name.casefold(), []).append(item.resolve())
    return by_stem, all_files


_HEADING_CACHE: dict[Path, set[str]] = {}


def headings_of(path: Path) -> set[str]:
    cached = _HEADING_CACHE.get(path)
    if cached is not None:
        return cached

    result: set[str] = set()
    try:
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    except OSError:
        _HEADING_CACHE[path] = result
        return result

    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in lines:
        fence_match = FENCE_OPEN.match(line)
        if in_fence:
            if (fence_match
                    and fence_match.group(1)[0] == fence_char
                    and len(fence_match.group(1)) >= fence_len
                    and not fence_match.group(2).strip()):
                in_fence = False
            continue
        if fence_match:
            in_fence = True
            fence_char = fence_match.group(1)[0]
            fence_len = len(fence_match.group(1))
            continue
        match = HEADING.match(line)
        if match:
            result.add(match.group(2).strip().casefold())

    _HEADING_CACHE[path] = result
    return result


def mask_html_comments(line: str, in_comment: bool) -> tuple[str, bool]:
    """移除 HTML 注释内容，保留注释之外的文本。"""
    output: list[str] = []
    index = 0
    while index < len(line):
        if in_comment:
            end = line.find("-->", index)
            if end == -1:
                return "".join(output), True
            index = end + 3
            in_comment = False
        else:
            start = line.find("<!--", index)
            if start == -1:
                output.append(line[index:])
                break
            output.append(line[index:start])
            index = start + 4
            in_comment = True
    return "".join(output), in_comment


def mask_inline_code(line: str) -> str:
    return re.sub(r"`+[^`\n]*`+", lambda match: " " * len(match.group(0)), line)


def mask_markdown_images(line: str) -> str:
    """把 Markdown 图片语法替换为等长空格，保持行号与列偏移。

    用于 Markdown 链接扫描，避免把可点击图片 [![alt](img.png)](target.md)
    的图片路径误当成外层链接目标；图片检查本身仍使用未遮蔽的行。
    """
    return IMAGE.sub(lambda match: " " * len(match.group(0)), line)


def resolve_note(note: str, current: Path, by_stem: dict[str, list[Path]],
                 files: list[Path]) -> tuple[list[Path], str]:
    """返回 (候选笔记, 说明)。说明为空表示正常。"""
    normalized = note.strip().replace("\\", "/")
    if normalized.lower().endswith(".md"):
        normalized = normalized[:-3]
    normalized = normalized.lstrip("./")
    if not normalized:
        return [], "链接目标为空"

    if "/" in normalized:
        direct = (current.parent / (normalized + ".md")).resolve()
        if direct in files or (direct.is_file() and direct.suffix.lower() in MD_SUFFIXES):
            return [direct], ""
        suffix = "/" + normalized.casefold() + ".md"
        matches = [path for path in files
                   if path.as_posix().casefold().endswith(suffix)]
        if not matches:
            return [], "未找到路径匹配的笔记"
        return matches, ""

    matches = by_stem.get(normalized.casefold(), [])
    if not matches:
        return [], "未找到同名笔记"
    return matches, ""


def check_note_heading(candidates: list[Path], heading: str,
                       findings: list[Finding], path: Path, line_no: int,
                       link_text: str) -> None:
    if not heading or heading.startswith("^"):
        return
    expected = heading.strip().casefold()
    for candidate in candidates:
        if expected in headings_of(candidate):
            return
    add(findings, path, line_no, "WARNING", "HEADING_NOT_FOUND",
        link_text, f"目标笔记中未找到标题：{heading}")


def add(findings: list[Finding], path: Path, line: int, level: str,
        code: str, link: str, message: str) -> None:
    findings.append(Finding(str(path), line, level, code, link, message))


def check_file(path: Path, by_stem: dict[str, list[Path]], files: list[Path],
               all_files: dict[str, list[Path]], roots: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError as exc:
        add(findings, path, 0, "ERROR", "IO_ERROR", "", f"无法读取文件：{exc}")
        return findings

    in_fence = False
    fence_char = ""
    fence_len = 0
    in_comment = False

    for index, raw_line in enumerate(text.splitlines(), start=1):
        fence_match = FENCE_OPEN.match(raw_line)
        if in_fence:
            if (fence_match
                    and fence_match.group(1)[0] == fence_char
                    and len(fence_match.group(1)) >= fence_len
                    and not fence_match.group(2).strip()):
                in_fence = False
            continue
        if fence_match:
            in_fence = True
            fence_char = fence_match.group(1)[0]
            fence_len = len(fence_match.group(1))
            continue

        line, in_comment = mask_html_comments(raw_line, in_comment)
        line = mask_inline_code(line)
        # 链接扫描看不到图片语法；图片扫描仍使用完整行。
        link_line = mask_markdown_images(line)

        for match in WIKILINK.finditer(line):
            is_embed = bool(match.group(1))
            inner = match.group(2)
            target_part = inner.split("|", 1)[0]
            note_part, _, heading = target_part.partition("#")
            note_part = note_part.strip()
            heading = heading.strip()
            link_text = match.group(0)

            if not note_part and not heading:
                add(findings, path, index, "ERROR", "WIKILINK_EMPTY", link_text,
                    "Wikilink 目标为空")
                continue

            suffix = Path(note_part).suffix.lower()
            is_attachment = bool(suffix) and suffix not in MD_SUFFIXES

            if is_attachment:
                direct = (path.parent / note_part).resolve()
                name = Path(note_part).name.casefold()
                if direct.is_file() or all_files.get(name):
                    continue
                add(findings, path, index, "WARNING", "ATTACHMENT_NOT_FOUND", link_text,
                    f"未在扫描范围内找到附件：{note_part}")
                continue

            if not note_part:
                candidates = [path]
                note_problem = ""
            else:
                candidates, note_problem = resolve_note(note_part, path, by_stem, files)

            if not candidates:
                add(findings, path, index, "WARNING", "NOTE_NOT_FOUND", link_text,
                    f"{note_problem}：{note_part}（可能尚未创建）")
                continue

            if len(candidates) > 1:
                names = "、".join(str(item) for item in candidates[:3])
                add(findings, path, index, "WARNING", "NOTE_AMBIGUOUS", link_text,
                    f"存在多个同名笔记，无法唯一确定：{names}")

            check_note_heading(candidates, heading, findings, path, index, link_text)

        for match in MARKDOWN_LINK.finditer(link_line):
            target = match.group(2).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            if not target or target.startswith("#") or target.startswith("//"):
                continue
            if SCHEME.match(target):
                continue

            path_part = unquote(target.split("#", 1)[0])
            if not path_part:
                continue

            if path_part.startswith("/"):
                base = roots[0] if roots else path.parent
                resolved = (base / path_part.lstrip("/")).resolve()
            else:
                resolved = (path.parent / path_part).resolve()

            if resolved.exists():
                continue
            if not resolved.suffix:
                if resolved.with_suffix(".md").exists():
                    continue

            add(findings, path, index, "ERROR", "MD_LINK_MISSING", target,
                f"相对链接目标不存在：{path_part}")

        for match in IMAGE.finditer(line):
            target = match.group(2).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            if not target or target.startswith("#") or target.startswith("//"):
                continue
            if SCHEME.match(target):
                continue

            path_part = unquote(target.split("#", 1)[0])
            if not path_part:
                continue

            if path_part.startswith("/"):
                base = roots[0] if roots else path.parent
                resolved = (base / path_part.lstrip("/")).resolve()
            else:
                resolved = (path.parent / path_part).resolve()

            if resolved.exists():
                continue

            add(findings, path, index, "ERROR", "IMAGE_MISSING", target,
                f"图片目标不存在：{path_part}")

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="检查 Obsidian 内部链接与 Markdown 相对路径链接（只读）。"
    )
    parser.add_argument("paths", nargs="+", help="知识库根目录或 Markdown 文件")
    parser.add_argument("--strict", action="store_true", help="WARNING 也视为失败")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except OSError:
            pass

    files, roots, path_errors = collect_paths(args.paths)
    findings: list[Finding] = []

    for message in path_errors:
        findings.append(Finding("", 0, "ERROR", "PATH", "", message))

    if not files and not path_errors:
        print("未找到任何 Markdown 文件。", file=sys.stderr)
        return 2

    index_files = markdown_under_roots(roots) or files
    by_stem, all_files = build_indexes(index_files, roots)
    for path in files:
        findings.extend(check_file(path, by_stem, index_files, all_files, roots))

    findings.sort(key=lambda item: (item.path, item.line, item.level))
    error_count = sum(1 for item in findings if item.level == "ERROR")
    warning_count = sum(1 for item in findings if item.level == "WARNING")

    if args.json:
        payload = {
            "checked_files": [str(path) for path in files],
            "findings": [asdict(item) for item in findings],
            "summary": {
                "files": len(files),
                "errors": error_count,
                "warnings": warning_count,
            },
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for item in findings:
            location = item.path or "-"
            if item.line:
                location = f"{location}:{item.line}"
            print(f"{location}: [{item.level}] {item.code} {item.link} -> {item.message}")
        print()
        print(f"检查 {len(files)} 个文件：{error_count} 个 ERROR，{warning_count} 个 WARNING")

    if path_errors and not files:
        return 2
    if error_count or (args.strict and warning_count):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
