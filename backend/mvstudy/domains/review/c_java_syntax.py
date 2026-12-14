"""Syntax-only checks for pasted C and Java source."""
from __future__ import annotations

from collections.abc import Iterator
from time import monotonic
from typing import NamedTuple

import tree_sitter_c
import tree_sitter_java
from tree_sitter import Language, Parser

_LANGUAGES = {
    "c": Language(tree_sitter_c.language()),
    "java": Language(tree_sitter_java.language()),
}
_MISSING_TOKENS = {
    ";": ("可能缺少分号", "检查标出的行和上一行。比如 int x = 1 应写成 int x = 1;，但不要在 if 条件后随意加分号。"),
    ")": ("可能缺少右圆括号", "从左圆括号 ( 开始检查，比如 if (x > 0) 中的条件需要用一对圆括号包住。"),
    "]": ("可能缺少右方括号", "检查数组名后的方括号，比如读取第一个元素时可写成 a[0]。"),
    "}": ("可能缺少右花括号", "从前面的 { 开始配对，确认每个代码块末尾都有对应的 }。"),
}


class SyntaxFinding(NamedTuple):
    line: int
    rule: str
    title: str
    description: str
    suggestion: str
    line_end: int | None = None


def syntax_findings(source: str, language: str) -> Iterator[SyntaxFinding]:
    """Read the source in memory and report the parser's recovery points."""
    parser = Parser(_LANGUAGES[language])
    normalized = source.replace("\r\n", "\n").replace("\r", "\n")
    data = normalized.encode("utf-8", errors="replace")
    deadline = monotonic() + 0.5
    try:
        tree = parser.parse(
            lambda offset, _point: data[offset:offset + 4096],
            progress_callback=lambda _offset, _has_error: monotonic() >= deadline,
        )
    except ValueError:
        yield SyntaxFinding(
            1, "syntax-incomplete", "语法检查未完成", "这段代码未能在限定时间内解析。",
            "请缩小检查范围后重试。",
        )
        return

    context_hint = {
        "c": "如果这一段依赖宏或头文件，请用课程提供的编译环境核对。",
        "java": "如果使用了较新的 Java 语法，请确认课程指定的 JDK 版本。",
    }[language]
    pending = [tree.root_node]
    while pending:
        node = pending.pop()
        if node.is_missing and node.type in _MISSING_TOKENS:
            title, suggestion = _MISSING_TOKENS[node.type]
            finding = SyntaxFinding(
                node.start_point.row + 1, "missing-token", title,
                f"读到这里时，检查工具还在等待一个 {node.type} 符号。", suggestion,
            )
        elif node.is_error or node.is_missing:
            start_line = node.start_point.row + 1
            end_row, end_column = node.end_point
            # Tree-sitter's end point is exclusive. Column zero excludes that row.
            end_line = max(start_line, end_row + int(end_column > 0))
            finding = SyntaxFinding(
                start_line, "syntax-error", "这段代码未能解析",
                "这里可能有语法问题，也可能用到了单文件检查无法识别的写法。",
                "先检查标记范围的起始行和上一行，看看分号、括号或声明是否完整。"
                + context_hint,
                line_end=end_line,
            )
        else:
            if node.has_error:
                pending.extend(child for child in reversed(node.children) if child.has_error or child.is_missing)
            continue
        yield finding
