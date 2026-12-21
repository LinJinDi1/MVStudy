"""31 号票：基于 2 号交付的真实案例正文构造的评测集。

题目来源（务必如实理解）：
  - 出处是真实的：每题的 expected 指向 course_data.py 从 cases.md 解析出的
    真实讲义片段（material_id = <case_id>-lecture，locator = 七段段名）。
  - 题目是本项目围绕真实正文构造的，不是课程方/学生标注的 gold set。
    真正的"真实标注题"在 29 号交付里全部缺件（习题/答案 15 项皆缺），
    因此本集只能验证"在真实材料上检索能否定位到真实出处"，
    不能冒充课程方的标注评测结果。

为何用"换说法"提问：
  - 若题目照抄原文，关键词方案就能满分，体现不出语义检索的价值。
  - 这里刻意用同义/改写表述，让关键词与字面哈希吃亏、语义模型有机会，
    从而真正检验"语义相近"而不是"字面重复"。

分类：沿用 05 Spec 的讲义口径，按案例七段的知识点类别分 7 类，每类 5 题；
另加无依据类 5 题。类别标签写进 kind，便于 evaluate 按类统计命中数/分母。
"""
from __future__ import annotations

# 七个讲义知识点类别 + 一个无依据类，每类 5 题
SCENE = "应用场景"
BACKGROUND = "问题背景"
DATA = "数据来源"
MODEL = "所用模型或网络"
TRAIN = "训练与评估方式"
METRIC = "关键结果指标"
VALUE = "实际应用价值"
NONE = "none"

KINDS = (SCENE, BACKGROUND, DATA, MODEL, TRAIN, METRIC, VALUE, NONE)


def _q(question: str, kind: str, case_id: str, section: str) -> dict:
    """一条有出处的讲义题：出处 = 真实讲义材料 + 七段段名。"""
    return {
        "question": question,
        "kind": kind,
        "case_id": case_id,
        "version": 1,
        "expected": {"material_id": f"{case_id}-lecture", "locator": section},
    }


QUESTIONS = [
    # 1) 应用场景 5 题
    _q("支票金额录入和信件分拣最早用哪种网络实现自动化", SCENE, "mv-01-lenet-mnist", "应用场景"),
    _q("车载摄像头在逆光雨雾下辨认限速和禁行标志属于哪个案例", SCENE, "mv-04-gtsrb-sign", "应用场景"),
    _q("流水线上识别划痕凹陷和脏污用的是什么质检思路", SCENE, "mv-14-patchcore-mvtec", "应用场景"),
    _q("通过眼底彩照判断糖尿病人是否需要转诊眼科", SCENE, "mv-15-dr-eyepacs", "应用场景"),
    _q("在电镜切片里勾出细胞膜以重建神经连接要用什么方法", SCENE, "mv-08-unet-isbi", "应用场景"),

    # 2) 问题背景 5 题
    _q("手写体只挪动一个位置，逐像素方法就认不出，如何克服", BACKGROUND, "mv-01-lenet-mnist", "问题背景"),
    _q("网络更深却在训练集上误差更大，这被称为什么现象", BACKGROUND, "mv-02-resnet-imagenet", "问题背景"),
    _q("去掉卷积的局部先验只用Transformer，数据不够时会怎样", BACKGROUND, "mv-03-vit-imagenet", "问题背景"),
    _q("人脸当作分类来训，新员工入职就得重训，怎么规避", BACKGROUND, "mv-09-facenet-lfw", "问题背景"),
    _q("一张低分辨率图对应无数高分辨率图，这类问题叫什么", BACKGROUND, "mv-13-srcnn-sr", "问题背景"),

    # 3) 数据来源 5 题
    _q("MNIST训练和测试各多少张，图像尺寸是多少", DATA, "mv-01-lenet-mnist", "数据来源"),
    _q("COCO 2017实例分割用了多少训练图和验证图", DATA, "mv-06-maskrcnn-coco", "数据来源"),
    _q("人脸验证标准协议用了多少对图像做交叉验证", DATA, "mv-09-facenet-lfw", "数据来源"),
    _q("工业异常检测数据集包含多少个类别和多少张图", DATA, "mv-14-patchcore-mvtec", "数据来源"),
    _q("ISBI电镜分割挑战赛只提供了多少张训练切片", DATA, "mv-08-unet-isbi", "数据来源"),

    # 4) 所用模型或网络 5 题
    _q("LeNet-5由几个卷积层和全连接层组成，参数量约多少", MODEL, "mv-01-lenet-mnist", "所用模型或网络"),
    _q("把图像切成小块当成词序列送进标准Transformer的是谁", MODEL, "mv-03-vit-imagenet", "所用模型或网络"),
    _q("收缩路径加扩张路径再拼接同层特征，用少量样本做医学分割", MODEL, "mv-08-unet-isbi", "所用模型或网络"),
    _q("把人脸压成128维向量并用三元组损失训练的模型", MODEL, "mv-09-facenet-lfw", "所用模型或网络"),
    _q("用预训练特征建记忆库、最近邻打分且无需训练做异常检测", MODEL, "mv-14-patchcore-mvtec", "所用模型或网络"),

    # 5) 训练与评估方式 5 题
    _q("LeNet-5训练时批大小设为多少，用了什么优化方式", TRAIN, "mv-01-lenet-mnist", "训练与评估方式"),
    _q("YOLO在VOC上训练约多少轮，批大小是多少", TRAIN, "mv-05-yolo-voc", "训练与评估方式"),
    _q("医学分割网络用弹性形变增广并在收缩末端加dropout", TRAIN, "mv-08-unet-isbi", "训练与评估方式"),
    _q("光流模型先在哪个合成数据集训，再在哪个数据集训", TRAIN, "mv-12-raft-flow", "训练与评估方式"),
    _q("糖网筛查为何在验证集上固定评估而不在测试集调阈值", TRAIN, "mv-15-dr-eyepacs", "训练与评估方式"),

    # 6) 关键结果指标 5 题
    _q("LeNet-5在没有畸变时报告的错误率是多少", METRIC, "mv-01-lenet-mnist", "关键结果指标"),
    _q("ViT-H/14在ImageNet上的top-1准确率是多少", METRIC, "mv-03-vit-imagenet", "关键结果指标"),
    _q("YOLO在VOC2007上的mAP和帧率分别是多少", METRIC, "mv-05-yolo-voc", "关键结果指标"),
    _q("U-Net在ISBI电镜挑战赛上的warping error是多少", METRIC, "mv-08-unet-isbi", "关键结果指标"),
    _q("糖网筛查在EyePACS-1验证集上的AUC是多少", METRIC, "mv-15-dr-eyepacs", "关键结果指标"),

    # 7) 实际应用价值 5 题
    _q("局部连接加权值共享再加池化确立了哪种网络范式", VALUE, "mv-01-lenet-mnist", "实际应用价值"),
    _q("把目标检测从离线搬到在线、强调速度精度权衡的工作", VALUE, "mv-05-yolo-voc", "实际应用价值"),
    _q("一个框架同时输出框掩码和关键点、一个对齐细节值一个点", VALUE, "mv-06-maskrcnn-coco", "实际应用价值"),
    _q("证明小数据加强增广也能打赢当时大模型流水线的案例", VALUE, "mv-08-unet-isbi", "实际应用价值"),
    _q("说明峰值信噪比高不等于看起来好的超分边界", VALUE, "mv-13-srcnn-sr", "实际应用价值"),

    # 8) 无依据 5 题（课程材料中查不到，正确行为是拒绝回答）
    {"question": "量子纠缠的哲学意义是什么", "kind": NONE, "expected": None},
    {"question": "今年高考作文题目是什么", "kind": NONE, "expected": None},
    {"question": "学校食堂明天供应什么菜", "kind": NONE, "expected": None},
    {"question": "相对论里的时空弯曲如何直观解释", "kind": NONE, "expected": None},
    {"question": "论文作者毕业于哪所大学", "kind": NONE, "expected": None},
]


def by_kind() -> dict[str, list[dict]]:
    """按类别分组，便于核对'每类至少 5 题'。"""
    grouped: dict[str, list[dict]] = {kind: [] for kind in KINDS}
    for item in QUESTIONS:
        grouped[item["kind"]].append(item)
    return grouped
