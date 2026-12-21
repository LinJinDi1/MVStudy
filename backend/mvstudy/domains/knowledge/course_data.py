"""把 2 号交付的三份 29 号票材料解析成案例结构。

输入（data/ 目录，本地开发副本，不随 PR 发布）：
  - case_registry.csv  案例登记：15 行元信息
  - material_ledger.csv 材料台账：99 条材料记录
  - cases.md           案例正文：15 个案例 × 七段

输出：
  - CaseData        结构化案例（元信息 + 七段正文 + 台账）
  - Material        检索链路能直接吃的讲义材料（15 份）

设计约定：
  - 台账记录的是"材料清单"（标题/来源/状态），正文大多在外部站点或缺件，
    因此不作为可检索正文；真正可索引的正文是 md 里的七段。
  - 七段来自公开文献整理（2 号声明不含授权材料），统一 visibility=course。
  - 答案类材料 15 条全缺件，故不产出任何 staff 正文材料。
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

from .models import Material

# 七段的固定顺序（解析时用于校验，输出时用于排序）
SECTION_ORDER = (
    "应用场景", "问题背景", "数据来源", "所用模型或网络",
    "训练与评估方式", "关键结果指标", "实际应用价值",
)

# md 中的行：| **段名** | 正文 |
_SECTION_RE = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$")
# 案例标题行：### 案例 01｜xxx
_CASE_HEADING_RE = re.compile(r"^###\s+案例\s+\d+\｜")
# 案例编号行：> `mv-01-lenet-mnist` · v1 · ...
_CASE_ID_RE = re.compile(r"^>\s*`([^`]+)`")


@dataclass
class CaseData:
    """一个结构化案例：登记元信息 + 七段正文 + 材料台账。"""
    case_id: str
    version: int
    title: str
    category: str
    level: str
    description: str
    source_paper: str
    source_url: str
    locator: str
    dataset: str
    license: str
    key_metric: str
    algorithm_id: str
    sections: dict[str, str] = field(default_factory=dict)
    ledger: list[dict[str, str]] = field(default_factory=list)


def _read_csv(path: Path) -> list[dict[str, str]]:
    """读 CSV；utf-8-sig 吃掉文件头的 BOM。"""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _parse_sections(md_text: str) -> dict[str, dict[str, str]]:
    """从案例正文 md 中抽出每个案例的七段。返回 case_id -> {段名: 正文}。"""
    result: dict[str, dict[str, str]] = {}
    current_id: str | None = None
    for raw in md_text.splitlines():
        line = raw.strip()
        if _CASE_HEADING_RE.match(line):
            current_id = None  # 等下一行的编号行确认
            continue
        id_match = _CASE_ID_RE.match(line)
        if id_match:
            current_id = id_match.group(1)
            result.setdefault(current_id, {})
            continue
        section_match = _SECTION_RE.match(line)
        if section_match and current_id:
            name, content = section_match.group(1), section_match.group(2)
            if name in SECTION_ORDER:
                result[current_id][name] = content
    return result


def parse_course_data(data_dir: Path) -> list[CaseData]:
    """对齐三份文件，产出 15 个结构化案例。"""
    registry = _read_csv(data_dir / "case_registry.csv")
    ledger_rows = _read_csv(data_dir / "material_ledger.csv")
    sections_by_case = _parse_sections((data_dir / "cases.md").read_text(encoding="utf-8"))

    # 台账按 case_id 分组
    ledger_by_case: dict[str, list[dict[str, str]]] = {}
    for row in ledger_rows:
        ledger_by_case.setdefault(row["case_id"], []).append(row)

    cases: list[CaseData] = []
    for row in registry:
        case_id = row["case_id"]
        cases.append(CaseData(
            case_id=case_id,
            version=int(row["version"]),
            title=row["title"],
            category=row["category"],
            level=row["level"],
            description=row["description"],
            source_paper=row["source_paper"],
            source_url=row["source_url"],
            locator=row["locator"],
            dataset=row["dataset"],
            license=row["license"],
            key_metric=row["key_metric"],
            algorithm_id=row["algorithm_id"],
            sections=sections_by_case.get(case_id, {}),
            ledger=ledger_by_case.get(case_id, []),
        ))
    return cases


def cases_to_materials(cases: list[CaseData]) -> list[Material]:
    """每个案例的七段拼成一份讲义，交给现有切分器按 ## 定位。

    不产出 staff 材料：台账里答案全缺件，没有可索引的教师正文。
    """
    materials: list[Material] = []
    for case in cases:
        body = [f"# {case.title}"]
        for name in SECTION_ORDER:
            text = case.sections.get(name, "").strip()
            if text:
                body.append(f"\n## {name}\n{text}")
        materials.append(Material(
            material_id=f"{case.case_id}-lecture",
            case_id=case.case_id,
            version=case.version,
            kind="lecture",
            title=case.title,
            visibility="course",
            content="\n".join(body),
        ))
    return materials


if __name__ == "__main__":
    data_path = Path(__file__).parent / "data"
    parsed = parse_course_data(data_path)
    mats = cases_to_materials(parsed)
    print(f"解析案例 {len(parsed)} 个，讲义材料 {len(mats)} 份，"
          f"台账 {sum(len(c.ledger) for c in parsed)} 条")
