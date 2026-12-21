"""按迁移分别冻结算法快照；新版本另建定义，不能改写已有绑定。"""

from __future__ import annotations

from typing import Any


def _int(low, high, default, description):
    return {"type": "integer", "minimum": low, "maximum": high,
            "default": default, "description": description}


def _choice(options, default, description):
    return {"type": "string", "enum": options, "default": default, "description": description}


def _spec(algorithm_id, name, entry, params, expected, *, weight=None, timeout=30) -> dict[str, Any]:
    kind = "classical_cv" if not weight else "pipeline" if "station" in params else "deep_learning"
    return {
        "algorithm_id": algorithm_id,
        "algorithm_version": "1",
        "name": name,
        "entry": entry,
        "kind": kind,
        "timeout_s": timeout,
        "input_schema": {
            "type": "object",
            "required": ["input_file_id", "params"],
            "properties": {
                "input_file_id": {"type": "string", "description": "获准读取的 PNG 或 JPEG 文件编号"},
                "params": {"type": "object", "additionalProperties": False, "properties": params},
            },
        },
        "output_schema": {
            "type": "array",
            "items": {
                "type": "object", "required": ["file_id", "label"],
                "properties": {"file_id": {"type": "string"}, "label": {"type": "string"}},
            },
        },
        "command": "python -m mvstudy.domains.experiments.worker",
        "dependencies": ["Pillow", "numpy", "opencv-python-headless"] + (["torch", "ultralytics"] if weight else []),
        "weights": weight,
        "input": "F1 单张 PNG/JPEG，边长不超过 4096 像素",
        "expected_output": expected,
        "measured_result": "待部署环境实测" if weight else "本机实测：合成图片，见课程算法验收记录",
    }


_INVERT = {"type": "boolean", "default": False, "description": "反转前景与背景"}
_CONFIDENCE = {"type": "number", "minimum": 0, "maximum": 1, "default": 0.25,
               "description": "最低置信度"}
_DETECTION = {
    "confidence": _CONFIDENCE,
    "iou": {"type": "number", "minimum": 0.1, "maximum": 1, "default": 0.5,
            "description": "非极大值抑制 IoU 阈值"},
}

COURSE_ALGORITHMS = [
    _spec("preprocess", "图像预处理 · 高斯滤波与二值化", "local_preprocess", {
        "filter_size": _int(1, 31, 3, "高斯滤波核（奇数）"),
        "threshold": _int(0, 255, 128, "二值化阈值"),
    }, "高斯滤波后按阈值分出亮区"),
    _spec("camera-calib", "相机标定 · 棋盘格角点检测", "local_camera_calib", {
        "board_width": _int(3, 20, 7, "棋盘格内角点列数"),
        "board_height": _int(3, 20, 7, "棋盘格内角点行数"),
    }, "按指定行列标出棋盘格内角点"),
    _spec("image-annotate", "图像标注 · 居中边框", "local_annotate", {
        "label": {"type": "string", "minLength": 1, "maxLength": 40,
                  "default": "object", "description": "类别标签"},
        "box_w": _int(1, 1000, 40, "框宽（像素）"),
        "box_h": _int(1, 1000, 40, "框高（像素）"),
    }, "带类别与居中边框的标注图"),
    _spec("binary-segment", "二值化图像分割", "local_binary_segment", {
        "threshold": _int(0, 255, 127, "分割阈值"), "invert": _INVERT,
    }, "仅含黑白两色的分割图"),
    _spec("template-ocr", "OCR · 字符候选区提取", "local_template_ocr", {
        "min_area": _int(1, 10000, 20, "连通域最小面积"), "invert": _INVERT,
    }, "在连通域外围标出候选框，不识别字符"),
    _spec("deep-classify", "深度学习图像分类", "remote_deep_classify", {
        "top_k": _int(1, 10, 3, "显示前 k 类"), "confidence": _CONFIDENCE,
    }, "类别及置信度标注图", weight="WEIGHTS_DEEP_CLASSIFY", timeout=120),
    _spec("mamba-pcb", "PCB 缺陷检测", "remote_mamba_pcb", _DETECTION,
          "缺陷位置及类别", weight="WEIGHTS_MAMBA_PCB", timeout=120),
    _spec("yolo-board", "板材缺陷检测", "remote_yolo_board", _DETECTION,
          "板材缺陷框及类别", weight="WEIGHTS_YOLO_BOARD", timeout=120),
    _spec("transformer-picking", "果园采摘目标识别", "remote_transformer_picking", _DETECTION,
          "采摘目标框", weight="WEIGHTS_TRANSFORMER_PICKING", timeout=120),
    _spec("cnn-transformer-orchard", "果园场景感知 · 分割", "remote_cnn_transformer", _DETECTION,
          "果园目标分割掩膜", weight="WEIGHTS_CNN_TRANSFORMER", timeout=120),
    _spec("smart-line", "智能产线 · 工位检测", "remote_smart_line", {
        **_DETECTION, "station": _choice(["load", "inspect", "sort"], "inspect", "工位"),
    }, "所选工位的检测图及识别数量", weight="WEIGHTS_YOLO_BOARD", timeout=180),
    _spec("orchard-harvest", "果园采摘 · 工位识别", "remote_orchard_harvest", {
        **_DETECTION, "station": _choice(["detect", "locate", "harvest"], "detect", "工位"),
    }, "所选工位的目标定位图及识别数量", weight="WEIGHTS_TRANSFORMER_PICKING", timeout=180),
    _spec("sobel", "Sobel 边缘检测", "local_sobel", {
        "threshold": _int(1, 255, 80, "梯度幅值阈值"),
        "direction": _choice(["x", "y", "both"], "both", "梯度方向"),
    }, "达到阈值的边缘为白色"),
    _spec("orb", "ORB 特征点检测", "local_orb", {
        "max_features": _int(10, 2000, 300, "最大特征点数"),
    }, "ORB 特征点位置标记"),
    _spec("morphology", "形态学处理", "local_morphology", {
        "operation": _choice(["erode", "dilate", "open", "close"], "open", "形态学操作"),
        "kernel_size": _int(1, 31, 3, "结构元素尺寸（奇数）"),
    }, "经方形结构元素处理的二值图"),
]

# 0012：与原有八个本地算子、edge/1 组成十五个无权重实验。
ADDITIONAL_ALGORITHMS = [
    _spec("equalize", "直方图均衡化", "local_equalize", {
        "strength": _int(0, 100, 100, "均衡图混合比例（%）"),
    }, "灰度分布拉开的增强图"),
    _spec("canny", "Canny 边缘检测", "local_canny", {
        "low": _int(0, 255, 50, "低阈值"),
        "high": _int(0, 255, 150, "高阈值"),
    }, "黑底上的细白边缘"),
    _spec("hough-lines", "概率霍夫线段检测", "local_hough_lines", {
        "min_length": _int(1, 4096, 60, "最短线段（像素）"),
        "max_gap": _int(0, 256, 10, "允许的断点间距（像素）"),
    }, "在原图上用橙色标记长线段"),
    _spec("harris", "Harris 角点检测", "local_harris", {
        "quality": _int(1, 99, 10, "相对最大响应的阈值（%）"),
    }, "用橙色标记强角点响应区"),
    _spec("hsv-segment", "HSV 颜色分割", "local_hsv_segment", {
        "hue_min": _int(0, 179, 35, "色相下限"),
        "hue_max": _int(0, 179, 85, "色相上限"),
        "min_saturation": _int(0, 255, 80, "最小饱和度"),
    }, "目标色域为白色，其余为黑色"),
    _spec("contours", "外轮廓检测", "local_contours", {
        "threshold": _int(0, 255, 127, "亮区阈值"),
        "min_area": _int(1, 16777216, 300, "最小轮廓面积（平方像素）"),
    }, "橙色外轮廓，忽略小区域和内孔"),
]

WORKER_ALGORITHMS = COURSE_ALGORITHMS + ADDITIONAL_ALGORITHMS
