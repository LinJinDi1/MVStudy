"""将随仓库交付的自制课程 v1 一次性发布到 F1/C2。"""

import argparse
from pathlib import Path

from mvstudy.db import build_engine, build_session_factory
from mvstudy.domains.platform import File, file_transaction, load_current_actor, read_bytes

from . import access
from .catalog import READ_PERMISSION, read_case
from .errors import CatalogError
from .models import Case
from .publish import stage_case

ROOT = Path(__file__).with_name("course_v1")
# 序号是不可变案例编号的一部分。修订已发布内容走 C2 新版本。
LESSONS = (
    ("preprocess", "高斯滤波与二值化", "图像增强", "入门", "从带噪图像中提取亮斑，辨别噪点和细节。"),
    ("camera-calib", "棋盘格内角点检测", "几何测量", "入门", "数清方格与交点，为相机标定提取观测点。"),
    ("image-annotate", "居中标注与像素坐标", "数据标注", "入门", "给中心零件加类别和边框，检查框的四条边。"),
    ("binary-segment", "灰度阈值分割", "图像分割", "入门", "用同一阈值筛选三档亮度的圆片。"),
    ("template-ocr", "OCR 前处理：字符候选区", "区域检测", "进阶", "用连通域框选亮字符，过滤小干扰。"),
    ("sobel", "Sobel 方向梯度", "边缘检测", "入门", "对比窗格横竖边缘在两个方向的响应。"),
    ("orb", "ORB 特征点检测", "局部特征", "进阶", "在定位标记上筛选有限数量的关键点。"),
    ("morphology", "形态学开闭运算", "图像分割", "入门", "比较去孤点、补缺口和保留细线的取舍。"),
    ("edge", "水平差分与双阈值", "边缘检测", "入门", "把左右亮度差分成无响应、弱边和强边。"),
    ("equalize", "直方图均衡化", "图像增强", "入门", "拉开窄灰度带，读出低对比度刻度。"),
    ("canny", "Canny 边缘检测", "边缘检测", "进阶", "比较强边、相连弱边和孤立弱边的保留情况。"),
    ("hough-lines", "概率霍夫线段检测", "几何测量", "进阶", "从路面标线中提取长线段，观察断点间距的作用。"),
    ("harris", "Harris 角点响应", "局部特征", "进阶", "对比不同对比度下的拐角、直边和均匀区。"),
    ("hsv-segment", "HSV 颜色分割", "图像分割", "入门", "按色相与饱和度挑出绿色样片。"),
    ("contours", "外轮廓与面积筛选", "区域检测", "进阶", "提取环形零件外边界，排除内孔和碎屑。"),
)
FILES = (
    ("lecture", "原理与操作", "lesson.md", "text/markdown"),
    ("code", "Python 示例", "example.py", "text/x-python"),
    ("dataset", "实验样图", "sample.png", "image/png"),
    ("exercise", "动手练习", "exercise.txt", "text/plain"),
    ("answer", "教师参考答案", "answer.txt", "text/plain"),
)


def _matches(session, actor, case, materials):
    saved = read_case(session, actor, case["case_id"], 1)
    if any(saved[key] != value for key, value in case.items()):
        return False
    if len(saved["materials"]) != len(materials):
        return False
    for item, (fields, file) in zip(saved["materials"], materials):
        if any(item[key] != value for key, value in fields.items()):
            return False
        meta = session.get(File, item["file_id"])
        if not meta or (meta.name, meta.media_type) != (file["name"], file["media_type"]):
            return False
        if read_bytes(session, meta.file_id) != file["data"]:
            return False
    return True


def install(session, owner: str) -> int:
    actor = access.require_case_manager(load_current_actor(session, owner))
    access.require(actor, READ_PERMISSION)
    created = 0
    with file_transaction(session) as stage:
        for number, (aid, title, category, level, description) in enumerate(LESSONS, 1):
            case_id = f"cv-{number:02}-{aid}"
            case = {
                "case_id": case_id, "title": title, "category": category, "level": level,
                "description": description,
                "algorithms": [{"algorithm_id": aid, "algorithm_version": "1"}],
            }
            materials = []
            for kind, label, name, media in FILES:
                path = ROOT / aid / name
                data = path.read_bytes() if kind == "dataset" else path.read_text(encoding="utf-8").encode()
                if not data.strip():
                    raise ValueError(f"材料为空：{aid}/{name}")
                fields = {"kind": kind, "title": label, "visibility": "staff" if kind == "answer" else "course"}
                materials.append((fields, {"name": name, "media_type": media, "data": data}))

            if session.get(Case, case_id):
                if not _matches(session, actor, case, materials):
                    raise ValueError(f"{case_id} v1 与课程包不符；未覆盖。请核对后通过 C2 发布新版。")
                continue
            stage_case(session, actor, {
                **case, "materials": [
                    {**fields, "file_id": stage(actor, **file).file_id} for fields, file in materials
                ],
            })
            created += 1
    return created


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True, help="已有的课程维护者用户编号（不是登录名）")
    args = parser.parse_args()
    with build_session_factory(build_engine())() as session:
        try:
            count = install(session, args.owner)
        except (CatalogError, OSError, ValueError) as error:
            raise SystemExit(f"课程导入失败：{error}") from error
    print(f"自制课程 v1：新增 {count} 项，已存在且一致 {len(LESSONS) - count} 项。")
