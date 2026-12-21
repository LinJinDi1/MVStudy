"""解析项目组补齐的缺件材料（supplementary_materials.md）。

诚实边界：
  - 这是项目组联网核实公开来源后编写的补充材料，不是课程方标注的 gold set。
  - 每条保留 source（来源）与 caveat（与台账口径差异），供引用核对，不改原台账。
  - 讲义/习题 visibility=course 学生可见；答案 visibility=staff 仅教师可见。

md 约定（每个案例一段）：
  ## <case_id>
  **source**: ...
  **口径**: ...          （解析为 caveat）
  **lecture**: ...
  **exercise**: ...
  **answer**: ...
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .models import Material

_CASE_RE = re.compile(r"^##\s+(mv-\d+-[\w-]+)\s*$")
_FIELD_RE = re.compile(r"^\*\*(source|口径|lecture|exercise|answer)\*\*:\s*(.*)$")


@dataclass(frozen=True)
class SupplementaryCase:
    case_id: str
    source: str
    caveat: str
    lecture: str
    exercise: str
    answer: str


def parse_supplementary(data_dir: Path) -> list[SupplementaryCase]:
    """读补充材料 md，产出 15 个结构化案例。"""
    text = (data_dir / "supplementary_materials.md").read_text(encoding="utf-8")
    cases: list[SupplementaryCase] = []
    current: dict[str, str] | None = None

    def flush():
        if current is None:
            return
        cases.append(SupplementaryCase(
            case_id=current["case_id"],
            source=current.get("source", "").strip(),
            caveat=current.get("口径", "").strip(),
            lecture=current.get("lecture", "").strip(),
            exercise=current.get("exercise", "").strip(),
            answer=current.get("answer", "").strip(),
        ))

    for raw in text.splitlines():
        line = raw.strip()
        case_match = _CASE_RE.match(line)
        if case_match:
            flush()
            current = {"case_id": case_match.group(1)}
            continue
        if current is None:
            continue
        field_match = _FIELD_RE.match(line)
        if field_match:
            key, value = field_match.group(1), field_match.group(2)
            current[key] = value
    flush()
    return cases


def to_materials(cases: list[SupplementaryCase], version: int = 1) -> list[Material]:
    """转成检索链路能吃的 Material：每案例讲义/习题/答案三类。

    - 讲义、习题 course 可见；答案 staff 可见（防止学生检索到教师答案）。
    - content 带上来源与口径标注，回答时可追溯到补充材料的出处。
    """
    materials: list[Material] = []
    for item in cases:
        common = f"来源：{item.source}"
        if item.caveat:
            common += f"\n口径说明：{item.caveat}"
        common += "\n材料性质：项目组补充材料（非课程方标注题集）"

        materials.append(Material(
            material_id=f"{item.case_id}-supp-lecture",
            case_id=item.case_id, version=version, kind="lecture",
            title=f"{item.case_id} 补充讲义", visibility="course",
            content=f"# 补充讲义\n{common}\n\n## 讲解\n{item.lecture}",
        ))
        materials.append(Material(
            material_id=f"{item.case_id}-supp-exercise",
            case_id=item.case_id, version=version, kind="exercise",
            title=f"{item.case_id} 补充习题", visibility="course",
            content=f"# 补充习题\n{common}\n\n## 题目\n{item.exercise}",
        ))
        materials.append(Material(
            material_id=f"{item.case_id}-supp-answer",
            case_id=item.case_id, version=version, kind="answer",
            title=f"{item.case_id} 参考答案", visibility="staff",
            content=(
                f"# 参考答案\n{common}\n\n"
                f"## 题目\n{item.exercise}\n\n## 答案\n{item.answer}"
            ),
        ))
    return materials


if __name__ == "__main__":
    data_path = Path(__file__).parent / "data"
    parsed = parse_supplementary(data_path)
    mats = to_materials(parsed)
    print(f"解析补充案例 {len(parsed)} 个，材料 {len(mats)} 份"
          f"（staff 答案 {sum(1 for m in mats if m.visibility == 'staff')} 份）")
