#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 Markdown 文档执行机械性结构检查。

只检查可以被规则稳定判断的问题：空文件、标题层级、YAML 基本语法、
未完成占位符、代码块闭合、表格列数、空章节、代码块缺语言与模板注释
残留等。不判断知识是否正确、证据是否充分，也不替代
quality-review-workflow.md 的质量审查。

检查项说明：
    EMPTY_SECTION     叶章节没有任何可见内容（空行与 HTML 注释不算内容，
                      有子标题的章节不按叶章节判断）
    CODE_NO_LANG      开围栏没有 info string；只检查开围栏，不检查闭围栏
    TEMPLATE_COMMENT  HTML 注释（含跨行）残留“写作提示”“模板提示”
                      “使用方式：”“完成前检查”“交付前删除本注释”等标记
    文件名为 *-template.md 的模板跳过 EMPTY_SECTION 与 TEMPLATE_COMMENT；
    注释内的标题、表格、围栏与占位符仍不参与结构检查，未闭合注释仍报
    COMMENT_UNCLOSED。

用法：
    python scripts/validate_markdown.py <文件或目录> [更多路径...]
    python scripts/validate_markdown.py notes/ --strict
    python scripts/validate_markdown.py note.md --json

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

MD_SUFFIXES = {".md", ".markdown"}
SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules", "__pycache__"}

FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
EMPTY_HEADING = re.compile(r"^#{1,6}[ \t]*$")
PLACEHOLDER = re.compile(
    r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b|待补充|待填写|此处填写|\{\{[^{}\n]+\}\}"
)
YAML_KEY = re.compile(r"^([A-Za-z0-9_\-\u4e00-\u9fff]+)[ \t]*:(.*)$")
URL_LIKE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*://|^data:", re.IGNORECASE)
TEMPLATE_COMMENT_MARKERS = (
    "写作提示", "模板提示", "使用方式：", "完成前检查", "交付前删除本注释",
)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    level: str
    code: str
    message: str


def collect_files(raw_paths: list[str]) -> tuple[list[Path], list[str]]:
    """展开文件与目录，返回 (markdown 文件, 错误信息)。"""
    files: set[Path] = set()
    errors: list[str] = []

    for raw in raw_paths:
        path = Path(raw)
        if not path.exists():
            errors.append(f"路径不存在：{raw}")
            continue
        if path.is_file():
            if path.suffix.lower() in MD_SUFFIXES:
                files.add(path.resolve())
            else:
                errors.append(f"不是 Markdown 文件：{raw}")
            continue
        if path.is_dir():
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

    return sorted(files), errors


def add(findings: list[Finding], path: Path, line: int, level: str, code: str, message: str) -> None:
    findings.append(Finding(str(path), line, level, code, message))


def has_top_level_yaml_key(lines: list[str], stop_early: bool = True) -> bool:
    """判断给定行内是否存在顶层 YAML 键行。

    stop_early=True 时只看到第一个空行或标题，用于首行 --- 无闭合分隔符的启发式；
    闭合分隔符场景传 False，检查两个分隔符之间的整个块。
    缩进行、标题行与 URL 形态的行（如 https://、data:）不算顶层键。
    """
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if stop_early:
                break
            continue
        if HEADING.match(line) or EMPTY_HEADING.match(line):
            if stop_early:
                break
            continue
        if line.startswith((" ", "\t")):
            continue
        if URL_LIKE.match(line):
            continue
        if YAML_KEY.match(line):
            return True
    return False


def check_frontmatter(lines: list[str], path: Path, findings: list[Finding]) -> int:
    """检查 YAML Frontmatter，返回正文起始行下标。"""
    if not lines or lines[0].strip() != "---":
        if lines and not lines[0].strip() and any(line.strip() for line in lines):
            add(findings, path, 1, "WARNING", "LEADING_BLANK", "文件以空行开头")
        return 0

    closing = None
    for index in range(1, len(lines)):
        if lines[index].strip() in {"---", "..."}:
            closing = index
            break

    # 首行 --- 也可能是正文中的水平线。启发式：
    # - 无闭合分隔符时，只有紧随其后的连续块（第一个标题或空行之前）出现
    #   顶层 YAML 键行，才视为未闭合 Frontmatter；
    # - 有闭合分隔符时，只有分隔符之间的块内出现顶层 YAML 键行，才按
    #   Frontmatter 解析；否则把首行 --- 当正文水平线，从第 0 行按正文检查。
    # 顶层键行排除缩进行、标题行与 URL 形态的行（如 https://、data:）。
    if closing is None:
        if has_top_level_yaml_key(lines[1:]):
            add(findings, path, 1, "ERROR", "FM_UNCLOSED", "YAML Frontmatter 缺少结束分隔符 ---")
        return 0

    if not has_top_level_yaml_key(lines[1:closing], stop_early=False):
        return 0

    seen: dict[str, int] = {}
    for index in range(1, closing):
        line = lines[index]
        line_no = index + 1
        stripped = line.strip()

        if "\t" in line:
            add(findings, path, line_no, "ERROR", "FM_TAB", "Frontmatter 中不允许使用制表符缩进")
            continue

        if not stripped or stripped.startswith("#"):
            continue

        # 列表项或缩进的续行由上层键负责，不单独校验
        if stripped.startswith("-") or line.startswith((" ", "\t")):
            continue

        match = YAML_KEY.match(line)
        if not match:
            add(findings, path, line_no, "ERROR", "FM_INVALID_LINE",
                "Frontmatter 行不符合 key: value 形式")
            continue

        key, value = match.group(1), match.group(2).strip()
        if key in seen:
            add(findings, path, line_no, "ERROR", "FM_DUPLICATE_KEY",
                f"Frontmatter 字段重复：{key}（首次出现在第 {seen[key]} 行）")
        else:
            seen[key] = line_no

        if value[:1] in {"'", '"'} and not (len(value) >= 2 and value.endswith(value[0])):
            add(findings, path, line_no, "WARNING", "FM_QUOTE",
                "Frontmatter 字符串引号可能未闭合")

    return closing + 1


def cell_count(line: str) -> int:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return len(re.split(r"(?<!\\)\|", stripped))


def mask_html_comments(
    line: str, in_comment: bool, comment_parts: list[str]
) -> tuple[str, bool, bool]:
    """移除 HTML 注释内容，返回 (可见文本, 是否仍在注释中, 本行是否新开注释)。

    comment_parts 累积当前注释的正文，供模板注释标记检查使用；
    注释内容不参与结构检查。
    """
    output: list[str] = []
    index = 0
    started = False
    while index < len(line):
        if in_comment:
            end = line.find("-->", index)
            if end == -1:
                comment_parts.append(line[index:])
                return "".join(output), True, started
            comment_parts.append(line[index:end])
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
            started = True
    return "".join(output), in_comment, started


def mask_inline_code(line: str) -> str:
    """把成对反引号包裹的行内代码替换为等长空格，保持行号与列偏移。"""
    return re.sub(r"`+[^`\n]*`+", lambda match: " " * len(match.group(0)), line)


def check_body(
    lines: list[str], start: int, path: Path, findings: list[Finding],
    is_template: bool = False,
) -> None:
    headings: list[tuple[int, str, int]] = []
    content_lines: set[int] = set()
    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_start = 0
    in_comment = False
    comment_start = 0
    comment_parts: list[str] = []
    table_block: list[tuple[int, str]] = []

    def flush_table() -> None:
        if len(table_block) < 2:
            table_block.clear()
            return
        expected = cell_count(table_block[0][1])
        for line_no, text in table_block[1:]:
            if cell_count(text) != expected:
                add(findings, path, line_no, "WARNING", "TABLE_COLUMNS",
                    f"表格列数与首行不一致（首行 {expected} 列）")
        table_block.clear()

    def flush_comment() -> None:
        """结束一段 HTML 注释时检查模板提示标记。"""
        nonlocal comment_start
        text = "".join(comment_parts)
        comment_parts.clear()
        if text and not is_template:
            for marker in TEMPLATE_COMMENT_MARKERS:
                if marker in text:
                    add(findings, path, comment_start, "WARNING", "TEMPLATE_COMMENT",
                        f"HTML 注释残留模板提示：{marker}")
                    break
        comment_start = 0

    for index in range(start, len(lines)):
        raw_line = lines[index]
        line_no = index + 1

        # 代码围栏内的注释符号按代码处理，不参与注释状态
        if in_fence:
            fence_match = FENCE_OPEN.match(raw_line)
            if (fence_match
                    and fence_match.group(1)[0] == fence_char
                    and len(fence_match.group(1)) >= fence_len
                    and not fence_match.group(2).strip()):
                in_fence = False
            continue

        # 先剥离注释，注释内的 ``` 不得开启围栏；注释内容不参与结构检查
        was_in_comment = in_comment
        line, in_comment, started = mask_html_comments(raw_line, in_comment, comment_parts)
        if started and not comment_start:
            comment_start = line_no
        if (was_in_comment or started) and not in_comment:
            flush_comment()

        fence_match = FENCE_OPEN.match(line)
        if fence_match:
            flush_table()
            if not fence_match.group(2).strip():
                add(findings, path, line_no, "WARNING", "CODE_NO_LANG",
                    "代码块开围栏未标注语言")
            in_fence = True
            fence_char = fence_match.group(1)[0]
            fence_len = len(fence_match.group(1))
            fence_start = line_no
            content_lines.add(line_no)
            continue

        if EMPTY_HEADING.match(line):
            add(findings, path, line_no, "ERROR", "EMPTY_HEADING", "标题缺少标题文字")
            continue

        heading_match = HEADING.match(line)
        if heading_match:
            headings.append((len(heading_match.group(1)),
                             heading_match.group(2).strip(), line_no))
        elif line.strip():
            # 非标题的可见文本、列表或表格行，记为所属章节的内容
            content_lines.add(line_no)

        if line.strip().startswith("|"):
            table_block.append((line_no, line))
        else:
            flush_table()

        # 占位符扫描遮蔽行内代码，反引号内的 TODO/{{...}} 不算未完成内容；
        # 标题、表格与围栏仍基于未遮蔽的行判断。
        for match in PLACEHOLDER.finditer(mask_inline_code(line)):
            add(findings, path, line_no, "WARNING", "PLACEHOLDER",
                f"存在疑似未完成的占位内容：{match.group(0)}")

    flush_table()

    if in_fence:
        add(findings, path, fence_start, "ERROR", "FENCE_UNCLOSED", "代码块未闭合")

    if in_comment:
        add(findings, path, len(lines), "WARNING", "COMMENT_UNCLOSED",
            "HTML 注释可能存在未闭合的 <!--")
        flush_comment()

    h1 = [item for item in headings if item[0] == 1]
    if not h1:
        add(findings, path, 1, "WARNING", "NO_H1", "未找到一级标题")
    elif len(h1) > 1:
        lines_text = "、".join(str(item[2]) for item in h1)
        add(findings, path, h1[1][2], "ERROR", "MULTI_H1",
            f"存在多个一级标题（第 {lines_text} 行）")

    previous: tuple[int, int] | None = None
    for level, _title, line_no in headings:
        if previous is not None and level > previous[0] + 1:
            add(findings, path, line_no, "WARNING", "HEADING_JUMP",
                f"标题层级从 H{previous[0]} 跳到 H{level}")
        previous = (level, line_no)

    # 空章节：叶标题到下一个同级或更高级标题之间没有可见内容。
    # 空行与 HTML 注释不计入 content_lines；有子标题时按非叶章节跳过。
    if not is_template:
        for position, (level, title, line_no) in enumerate(headings):
            boundary = len(lines) + 1
            has_child = False
            for next_level, _next_title, next_line in headings[position + 1:]:
                if next_level <= level:
                    boundary = next_line
                    break
                has_child = True
            if has_child:
                continue
            if not any(line_no < content_no < boundary for content_no in content_lines):
                add(findings, path, line_no, "WARNING", "EMPTY_SECTION",
                    f"章节没有可见内容：{title}")


def check_file(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    try:
        raw = path.read_bytes()
    except OSError as exc:
        add(findings, path, 0, "ERROR", "IO_ERROR", f"无法读取文件：{exc}")
        return findings

    if not raw.strip():
        add(findings, path, 0, "ERROR", "EMPTY_FILE", "文件为空")
        return findings

    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        add(findings, path, 0, "ERROR", "ENCODING", f"文件不是有效的 UTF-8：{exc}")
        return findings

    lines = text.splitlines()
    body_start = check_frontmatter(lines, path, findings)
    is_template = path.name.endswith("-template.md")
    check_body(lines, body_start, path, findings, is_template=is_template)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="对 Markdown 文档执行机械性结构检查（不判断内容正确性）。"
    )
    parser.add_argument("paths", nargs="+", help="Markdown 文件或目录，可传多个")
    parser.add_argument("--strict", action="store_true", help="WARNING 也视为失败")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except OSError:
            pass

    files, path_errors = collect_files(args.paths)
    findings: list[Finding] = []

    for message in path_errors:
        findings.append(Finding("", 0, "ERROR", "PATH", message))

    for path in files:
        findings.extend(check_file(path))

    if not files and not path_errors:
        print("未找到任何 Markdown 文件。", file=sys.stderr)
        return 2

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
            print(f"{location}: [{item.level}] {item.code} {item.message}")
        print()
        print(f"检查 {len(files)} 个文件：{error_count} 个 ERROR，{warning_count} 个 WARNING")

    if path_errors and not files:
        return 2
    if error_count or (args.strict and warning_count):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
