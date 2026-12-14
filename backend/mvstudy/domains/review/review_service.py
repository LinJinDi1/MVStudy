"""Static source checks shared by the review domain and its standalone launcher."""
from __future__ import annotations

import ast
import uuid
from typing import Any

from pyflakes.checker import Checker
from pyflakes.messages import UndefinedName

from .c_java_syntax import syntax_findings

RULE_VERSION = "1.0"
_MAX_SYNTAX_DIAGNOSTICS = 20
_SYNTAX_FILENAMES = {"c": "submission.c", "java": "Submission.java"}


def rule_version_for(language: str) -> str:
    return "1.1" if language in _SYNTAX_FILENAMES else RULE_VERSION


def _finding(
    line: int, severity: str, title: str, detail: str, rule: str, suggestion: str,
    *, category: str = "potential_correctness", filename: str = "submission.py",
    line_end: int | None = None,
) -> dict[str, Any]:
    return {"id": str(uuid.uuid4()), "rule": rule, "category": category, "severity": severity, "file": filename,
            "line_start": line, "line_end": line if line_end is None else line_end, "title": title, "description": detail,
            "suggestion": suggestion, "confidence": 0.65}


def _syntax_hint(message: str) -> tuple[str, str]:
    if message == "expected ':'":
        return ("这一行末尾需要一个英文冒号，表示接下来是它所控制的代码。",
                "例如把 if ready 改为 if ready:，下一行的代码要缩进。")
    if message.startswith("expected an indented block"):
        return ("冒号后的代码需要缩进，让 Python 知道哪些行属于这个代码块。",
                "找到冒号后第一行要执行的代码，通常比冒号所在行多缩进 4 个空格。")
    if message.startswith("unterminated string literal"):
        return ("这段文字缺少配对的结束引号。",
                "检查文字两端的引号是否一致。例如 print('hello') 中的 hello 两边都有单引号。")
    return ("Python 无法读懂这里的写法。原始提示为 " + message,
            "先检查这一行和上一行的标点、缩进和拼写，修正后再评审。")


def _check_python(source: str) -> list[dict[str, Any]]:
    try:
        tree = ast.parse(source, filename="submission.py")
    except SyntaxError as error:
        message = error.msg
        if "was never closed" in message:
            title = "括号未闭合"
            detail = "这一行有一个左括号，后面找不到与它配对的右括号。"
            suggestion = "从标出的左括号往后找，补上对应的右括号后再评审。"
        elif message.startswith("unmatched ") or "does not match opening parenthesis" in message:
            title = "括号不匹配"
            detail = "这里的右括号找不到同类型且位置正确的左括号。"
            suggestion = "按从内到外的顺序核对 ()、[] 或 {} 是否正确闭合。"
        else:
            detail, suggestion = _syntax_hint(message)
            return [_finding(error.lineno or 1, "warning", "Python 语法错误", detail,
                             "python/syntax-error", suggestion)]
        return [_finding(error.lineno or 1, "warning", title, detail, "python/bracket-mismatch", suggestion)]
    except ValueError:
        return [_finding(
            1, "warning", "无法解析代码文本", "源码包含 Python 解析器无法处理的字符。",
            "python/syntax-error", "请重新复制或保存为纯文本后再评审。",
        )]

    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(_finding(
                node.lineno, "warning", "捕获范围过宽",
                "裸 except 会捕获所有异常，可能掩盖真正的错误。",
                "python/bare-except", "根据预期错误指定异常类型，例如 except ValueError:。",
            ))

    for message in Checker(tree, filename="submission.py").messages:
        if isinstance(message, UndefinedName):
            name = message.message_args[0]
            findings.append(_finding(
                message.lineno, "warning", "使用了未定义的名称",
                f"此处使用了 「{name}」，但在提交代码的可见范围内找不到它的定义。",
                "python/undefined-name",
                "先检查拼写，再确认是否需要声明变量、补充函数参数或导入对应名称。",
            ))
    return findings


def review_source(source: str, language: str) -> list[dict[str, Any]]:
    """Analyze source text without importing or executing the submitted code."""
    filename = _SYNTAX_FILENAMES.get(language, "submission.py" if language == "python" else "submission")
    if language == "python":
        # Match Python's handling of a UTF-8 signature on a source file.
        source = source.removeprefix("\ufeff")
        findings = _check_python(source)
    elif language in _SYNTAX_FILENAMES:
        findings = []
        for issue in syntax_findings(source, language):
            if len(findings) == _MAX_SYNTAX_DIAGNOSTICS:
                # Store the actual cutoff with the report so a lookup needs no source text.
                findings[0]["_syntax_limit"] = len(findings)
                break
            findings.append(_finding(
                issue.line, "warning", issue.title, issue.description,
                f"{language}/{issue.rule}", issue.suggestion,
                filename=filename, line_end=issue.line_end,
            ))
    else:
        findings = []

    for number, line in enumerate(source.splitlines(), start=1):
        if len(line) > 120:
            findings.append(_finding(
                number, "info", "行长度较长", "该行超过120个字符。",
                "style/line-length", "可考虑拆分这行以提升可读性。",
                category="style", filename=filename,
            ))
    return findings


def review_payload(review_id, submission_id, language, rule_version, findings, created_at):
    summary = f"静态检查完成，发现 {len(findings)} 项可供参考的建议。"
    if findings and "_syntax_limit" in findings[0]:
        # Keep storage metadata out of the API and leave the saved findings intact.
        first = findings[0].copy()
        limit = first.pop("_syntax_limit")
        findings = [first, *findings[1:]]
        summary = f"仅显示前 {limit} 条语法建议，行长提示另计。请先修改第一处，再重新评审。"
    return {
        "review_id": review_id,
        "submission_id": submission_id,
        "status": "completed",
        "language": language,
        "rule_version": rule_version,
        "dimensions": ["static_correctness_hints", "style"],
        "findings": findings,
        "summary": summary,
        "is_ai_assisted": False,
        "execution_performed": False,
        "created_at": created_at.isoformat(),
    }
