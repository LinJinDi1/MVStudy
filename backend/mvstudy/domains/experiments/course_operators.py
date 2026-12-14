"""课程 v1 算子。仅计算子进程导入图像库；模型必须由部署方提供本地权重。"""

from __future__ import annotations

import os
from functools import partial
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .course_catalog import COURSE_ALGORITHMS
from .jobs import MAX_SIDE

cv.setNumThreads(1)


def _load(source, mode="L"):
    with Image.open(source, formats=("PNG", "JPEG")) as image:
        if max(image.size) > MAX_SIDE:
            raise ValueError("图片边长超限。")
        return image.convert(mode)


def _save(array, output):
    Image.fromarray(array).save(output, format="PNG")


def _draw_text(image, position, text):
    font = None
    if not text.isascii():
        name = "msyh.ttc" if os.name == "nt" else "NotoSansCJK-Regular.ttc"
        font = ImageFont.truetype(name, 14)
    ImageDraw.Draw(image).multiline_text(position, text, font=font, fill="white",
                                         stroke_width=1, stroke_fill="black")


def local_preprocess(source, params, output):
    k = params["filter_size"]
    blurred = cv.GaussianBlur(np.asarray(_load(source)), (k, k), 0)
    mask = (blurred >= params["threshold"]).astype(np.uint8) * 255
    _save(mask, output)
    return {"bright_pixels": cv.countNonZero(mask), "total_pixels": mask.size}


def local_camera_calib(source, params, output):
    shape = (params["board_width"], params["board_height"])
    pixels = np.asarray(_load(source))
    # 紧贴边缘的棋盘也需要白边才能检测第一排黑格，绘制时还原原图坐标。
    padded = cv.copyMakeBorder(pixels, 8, 8, 8, 8, cv.BORDER_CONSTANT, value=255)
    found, corners = cv.findChessboardCorners(padded, shape)
    if not found:
        raise ValueError("未找到指定行列的棋盘格内角点。")
    overlay = cv.cvtColor(pixels, cv.COLOR_GRAY2BGR)
    cv.drawChessboardCorners(overlay, shape, corners - 8, found)
    _save(cv.cvtColor(overlay, cv.COLOR_BGR2RGB), output)
    return {"corners_found": len(corners)}


def local_annotate(source, params, output):
    image = _load(source, "RGB")
    width, height = min(params["box_w"], image.width), min(params["box_h"], image.height)
    x, y = (image.width - width) // 2, (image.height - height) // 2
    box = [x, y, x + width - 1, y + height - 1]
    draw = ImageDraw.Draw(image)
    draw.rectangle(box, outline="#ff4422", width=2)
    _draw_text(image, (x, max(0, y - 18)), params["label"])
    image.save(output, format="PNG")
    return {"label": params["label"], "box": box}


def local_binary_segment(source, params, output):
    foreground = np.asarray(_load(source)) >= params["threshold"]
    mask = (foreground != params["invert"]).astype(np.uint8) * 255
    _save(mask, output)
    return {"foreground_pixels": cv.countNonZero(mask), "total_pixels": mask.size}


def local_template_ocr(source, params, output):
    pixels = np.asarray(_load(source))
    mode = cv.THRESH_BINARY_INV if params["invert"] else cv.THRESH_BINARY
    _, mask = cv.threshold(pixels, 0, 255, mode | cv.THRESH_OTSU)
    _, _, stats, _ = cv.connectedComponentsWithStats(mask, connectivity=8)
    overlay = cv.cvtColor(pixels, cv.COLOR_GRAY2RGB)
    regions = stats[1:]
    candidates = regions[regions[:, cv.CC_STAT_AREA] >= params["min_area"]]
    for x, y, width, height, _ in candidates:
        cv.rectangle(overlay, (x, y), (x + width - 1, y + height - 1), (255, 70, 0), 1)
    _save(overlay, output)
    return {"candidate_count": len(candidates)}


def local_sobel(source, params, output):
    pixels = np.asarray(_load(source))
    direction = params["direction"]
    if direction == "both":
        dx = cv.Sobel(pixels, cv.CV_32F, 1, 0)
        dy = cv.Sobel(pixels, cv.CV_32F, 0, 1)
        magnitude = cv.magnitude(dx, dy)
    else:
        dx, dy = (1, 0) if direction == "x" else (0, 1)
        magnitude = np.abs(cv.Sobel(pixels, cv.CV_32F, dx, dy))
    mask = (magnitude >= params["threshold"]).astype(np.uint8) * 255
    _save(mask, output)
    return {"edge_pixels": cv.countNonZero(mask)}


def local_orb(source, params, output):
    pixels = np.asarray(_load(source))
    limit = params["max_features"]
    detector = cv.ORB_create(nfeatures=limit, edgeThreshold=5, patchSize=15, fastThreshold=5)
    points = detector.detectAndCompute(pixels, None)[0] if min(pixels.shape) > 1 else []
    points = sorted(points, key=lambda point: point.response, reverse=True)[:limit]
    overlay = cv.drawKeypoints(pixels, points, None, color=(0, 255, 0))
    _save(overlay, output)
    return {"method": "ORB", "keypoints": len(points)}


def local_morphology(source, params, output):
    _, mask = cv.threshold(np.asarray(_load(source)), 0, 255, cv.THRESH_BINARY)
    k = params["kernel_size"]
    operations = {"erode": cv.MORPH_ERODE, "dilate": cv.MORPH_DILATE,
                  "open": cv.MORPH_OPEN, "close": cv.MORPH_CLOSE}
    result = cv.morphologyEx(mask, operations[params["operation"]], np.ones((k, k), np.uint8),
                             borderType=cv.BORDER_CONSTANT, borderValue=0)
    _save(result, output)
    return {"foreground_before": cv.countNonZero(mask), "foreground_after": cv.countNonZero(result)}


def _load_model(path):
    os.environ["YOLO_OFFLINE"] = "true"
    os.environ["YOLO_AUTOINSTALL"] = "false"
    from ultralytics import YOLO

    return YOLO(str(path))


def _infer(source, params, output, *, spec):
    path = Path(os.getenv(spec["weights"], ""))
    if not path.is_file():
        raise RuntimeError("未配置本地模型权重。")
    model = _load_model(path)
    task = "classify" if "top_k" in params else "segment" if spec["entry"] == "remote_cnn_transformer" else "detect"
    if model.task != task:
        raise RuntimeError("权重的任务类型与登记算法不符。")
    image = _load(source, "RGB")
    options = {"iou": params["iou"]} if "iou" in params else {}
    result = model.predict(source=image, conf=params["confidence"], verbose=False, save=False, workers=0,
                           device=os.getenv("EXPERIMENT_DEVICE", "cpu"), **options)[0]
    if task == "classify":
        probabilities = result.probs.cpu().numpy().data
        indices = np.argsort(-probabilities)[:params["top_k"]]
        top = [(result.names[int(i)], float(probabilities[i])) for i in indices
               if probabilities[i] >= params["confidence"]]
        text = "\n".join(f"{name} {score:.1%}" for name, score in top) or "No match"
        detail = {"top_k": top}
    else:
        image = Image.fromarray(cv.cvtColor(result.plot(), cv.COLOR_BGR2RGB))
        count = len(result.boxes)
        text = f"{params['station']}: {count}" if "station" in params else ""
        detail = {"detected_count": count}
    if text:
        _draw_text(image, (4, 4), text)
    image.save(output, format="PNG")
    return detail


ENTRYPOINTS = {
    "local_preprocess": local_preprocess,
    "local_camera_calib": local_camera_calib,
    "local_annotate": local_annotate,
    "local_binary_segment": local_binary_segment,
    "local_template_ocr": local_template_ocr,
    "local_sobel": local_sobel,
    "local_orb": local_orb,
    "local_morphology": local_morphology,
    **{spec["entry"]: partial(_infer, spec=spec) for spec in COURSE_ALGORITHMS if spec["weights"]},
}
