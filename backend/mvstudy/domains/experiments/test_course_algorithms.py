"""课程 v1：真实图像回归。模型测试只验证调用和结果解析，使用受控返回值。"""

from types import SimpleNamespace
from pathlib import Path

import pytest
from PIL import Image

from . import registry
from .course_catalog import COURSE_ALGORITHMS, WORKER_ALGORITHMS

np = pytest.importorskip("numpy")
pytest.importorskip("cv2")
from . import course_operators as ops


@pytest.fixture
def sample_image(tmp_path: Path) -> str:
    """合成 8x8 棋盘格图，64x64 像素，明暗交替。"""
    a = np.zeros((64, 64), dtype=np.uint8)
    for y in range(8):
        for x in range(8):
            if (x + y) % 2 == 0:
                a[y * 8:(y + 1) * 8, x * 8:(x + 1) * 8] = 255
    p = tmp_path / "in.png"
    Image.fromarray(a).save(p)
    return str(p)


def test_registry_preserves_0009_and_registers_0012():
    assert len(COURSE_ALGORITHMS) == 15
    assert len({a["algorithm_id"] for a in WORKER_ALGORITHMS}) == 21
    for item in WORKER_ALGORITHMS:
        spec = registry.get_algorithm(item["algorithm_id"], "1")
        assert spec is not None, f"{item['algorithm_id']} 未登记"
        assert spec["entry"] in ops.ENTRYPOINTS


def test_every_algorithm_has_required_registration_fields():
    for item in WORKER_ALGORITHMS:
        for field in ("algorithm_version", "name", "command", "dependencies",
                      "weights", "input", "input_schema", "output_schema",
                      "expected_output", "measured_result", "timeout_s", "entry"):
            assert field in item, f"{item['algorithm_id']} 缺字段 {field}"
        assert item["timeout_s"] > 0


def test_pending_items_are_honestly_marked():
    """深度学习项不得伪装成已实测。"""
    pending = [a for a in WORKER_ALGORITHMS if "待部署" in a["measured_result"]]
    assert len(pending) == 7, [a["algorithm_id"] for a in pending]
    for item in pending:
        assert item["kind"] in ("deep_learning", "pipeline")


def test_traditional_items_are_verified_local():
    verified = [a for a in WORKER_ALGORITHMS if "本机实测" in a["measured_result"]]
    assert len(verified) == 14  # edge/1 是单独登记的 Pillow 算子。
    for item in verified:
        assert item["kind"] == "classical_cv"


@pytest.mark.parametrize("algorithm_id,bad_params,keyword", [
    ("preprocess", {"filter_size": 4, "threshold": 128}, "奇数"),
    ("binary-segment", {"threshold": 300, "invert": False}, "不能大于"),
    ("binary-segment", {"invert": "false"}, "布尔"),
    ("smart-line", {"confidence": float("nan")}, "数字"),
    ("smart-line", {"iou": float("inf")}, "数字"),
    ("orb", {"entry": "custom"}, "未知参数"),
    ("image-annotate", {"label": "a" * 41}, "至多"),
    ("deep-classify", {"top_k": 0, "confidence": 0.5}, "不能小于"),
    ("sobel", {"threshold": 80, "direction": "z"}, "以下之一"),
    ("morphology", {"operation": "erode", "kernel_size": 2}, "奇数"),
    ("canny", {"low": 150}, "低阈值"),
    ("hsv-segment", {"hue_min": 86, "hue_max": 85}, "色相"),
    ("hough-lines", {"min_length": 0}, "不能小于"),
])
def test_invalid_params_rejected_before_queue(algorithm_id, bad_params, keyword):
    spec = registry.get_algorithm(algorithm_id, "1")
    assert spec is not None
    merged, err = registry.validate_params(spec, bad_params)
    assert err, f"{algorithm_id} 应拒绝非法参数"
    assert keyword in err, err


@pytest.mark.parametrize("algorithm_id,entry,params,check", [
    ("preprocess", "local_preprocess", {"filter_size": 3, "threshold": 128}, lambda d: d["total_pixels"] == 4096),
    ("camera-calib", "local_camera_calib", {"board_width": 7, "board_height": 7}, lambda d: d["corners_found"] == 49),
    ("image-annotate", "local_annotate", {"label": "obj", "box_w": 20, "box_h": 20}, lambda d: d["box"] == [22, 22, 41, 41]),
    ("binary-segment", "local_binary_segment", {"threshold": 127, "invert": False}, lambda d: d["foreground_pixels"] == 2048),
    ("template-ocr", "local_template_ocr", {"min_area": 10, "invert": False}, lambda d: d["candidate_count"] >= 1),
    ("sobel", "local_sobel", {"threshold": 80, "direction": "both"}, lambda d: d["edge_pixels"] > 0),
    ("orb", "local_orb", {"max_features": 50}, lambda d: d["method"] == "ORB" and 0 < d["keypoints"] <= 50),
    ("morphology", "local_morphology", {"operation": "open", "kernel_size": 3}, lambda d: d["foreground_after"] > 0),
    ("equalize", "local_equalize", {"strength": 0}, lambda d: (d["minimum"], d["maximum"]) == (0, 255)),
    ("canny", "local_canny", {"low": 50, "high": 150}, lambda d: 0 < d["edge_pixels"] < 4096),
    ("hough-lines", "local_hough_lines", {"min_length": 100, "max_gap": 0}, lambda d: d["line_count"] == 0),
    ("harris", "local_harris", {"quality": 10}, lambda d: 0 < d["marked_pixels"] < 4096),
    ("hsv-segment", "local_hsv_segment", {"hue_min": 0, "hue_max": 179, "min_saturation": 1},
     lambda d: d["foreground_pixels"] == 0),
    ("contours", "local_contours", {"threshold": 255, "min_area": 1}, lambda d: d["contour_count"] == 0),
])
def test_traditional_operator_produces_real_output(sample_image, tmp_path, algorithm_id, entry, params, check):
    spec = registry.get_algorithm(algorithm_id, "1")
    assert spec is not None and spec["entry"] == entry
    fn = ops.ENTRYPOINTS[entry]
    out = tmp_path / f"{entry}.png"
    detail = fn(sample_image, params, str(out))
    assert out.exists() and out.stat().st_size > 0, f"{entry} 未产出图片"
    assert check(detail), f"{entry} 输出异常: {detail}"
    with Image.open(out) as img:
        assert img.size == (64, 64)


def test_threshold_and_inversion_are_pixelwise_inverses(sample_image, tmp_path):
    images = []
    for invert in (True, False):
        out = tmp_path / f"mask-{invert}.png"
        ops.local_binary_segment(sample_image, {"threshold": 127, "invert": invert}, out)
        with Image.open(out) as image:
            images.append(np.array(image))
    assert np.all(images[0] == 255 - images[1])
    with Image.open(sample_image) as source:
        assert np.array_equal(images[1], np.asarray(source))


def test_max_kernel_erodes_only_the_border(tmp_path):
    source, out = tmp_path / "white.png", tmp_path / "eroded.png"
    Image.new("L", (64, 64), 255).save(source)
    result = ops.local_morphology(source, {"operation": "erode", "kernel_size": 31}, out)
    assert result["foreground_after"] == 34 ** 2
    with Image.open(out) as image:
        assert image.getbbox() == (15, 15, 49, 49)


@pytest.mark.parametrize("spec", [s for s in COURSE_ALGORITHMS if s["weights"]], ids=lambda s: s["algorithm_id"])
def test_model_contract_only(spec, sample_image, tmp_path, monkeypatch):
    run = ops.ENTRYPOINTS[spec["entry"]]
    params, error = registry.validate_params(spec, {})
    assert not error
    output = tmp_path / "model.png"
    monkeypatch.delenv(spec["weights"], raising=False)
    with pytest.raises(RuntimeError, match="权重"):
        run(sample_image, params, output)
    assert not output.exists()
    # 仅占位路径，测试替身不读取权重，禁止触发模型下载。
    monkeypatch.setenv(spec["weights"], sample_image)

    def predict(**kwargs):
        assert kwargs["source"].size == (64, 64)
        assert kwargs["conf"] == 0.25
        if "top_k" in params:
            assert "iou" not in kwargs
            probs = SimpleNamespace(cpu=lambda: SimpleNamespace(numpy=lambda: SimpleNamespace(
                data=np.array([0.05, 0.33, 0.62]))))
            return [SimpleNamespace(names=["a", "b", "c"], probs=probs)]
        assert kwargs["iou"] == 0.5
        return [SimpleNamespace(plot=lambda: np.full((64, 64, 3), [7, 2, 255], np.uint8), boxes=[1])]

    task = {"deep-classify": "classify", "cnn-transformer-orchard": "segment"}.get(spec["algorithm_id"], "detect")
    monkeypatch.setattr(ops, "_load_model", lambda _: SimpleNamespace(task=task, predict=predict))
    result = run(sample_image, params, output)
    if task == "classify":
        assert result["top_k"] == [("c", 0.62), ("b", 0.33)]
    else:
        assert result["detected_count"] == 1
        with Image.open(output) as image:
            assert image.getpixel((63, 63)) == (255, 2, 7)
