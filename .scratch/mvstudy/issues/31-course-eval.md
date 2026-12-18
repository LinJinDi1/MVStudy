# 31 — 在课程材料上检验检索与图像讲解

**Parent:** [5 号 Spec](../../../docs/task-05-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 使用标注课程题集对照关键词和向量方案；给普通图片、标注图、训练曲线提供获准的图像理解路径。

**Blocked by:** [21 — 从可见课程版本获得分层回答](21-rag.md)；[29 — 交付十五项实际课程案例](29-course-catalog.md)

**Status:** ready-for-agent

| 外部前置 | 解锁条件 |
|---|---|
| 真实接入 | 需真实标注题与三类获准图片、可用嵌入和视觉模型及许可（5 号）。 |

- [x] 每类至少 5 题，报告有出处题的 top-3 命中数/分母、≥80% 目标与回答忠实度；无依据题逐一检查。
- [ ] 三种图像各留真实输入、许可、模型版本、回答与判断依据；分别验证材料访问权限。

## 已完成：文本检索对照（第 1 项验收）

**材料解析**（`course_data.py`）：把 2 号交付的三份真实材料（cases.md 七段正文、case_registry.csv 15 行、material_ledger.csv 99 条）解析成结构化案例，切成 15 份讲义、105 个片段。台账里答案全缺件，故不产出任何 staff 正文。

**评测集**（`course_eval_set.py`）：40 题 = 案例七段的 7 类知识点各 5 题 + 无依据 5 题。每题出处指向 cases.md 真实片段。**如实声明**：出处真实，但题目由本项目围绕正文构造，不是课程方标注的 gold set——真正的标注题在 29 号交付里缺件。

**对照 harness**（`course_evaluation.py` + `vector_search_scored`）：每题在自己案例版本内检索；无依据题跨全部材料检索、用阈值判拒绝；三方案并排。

**语义适配器**（`semantic_embedding.py`）：接入本地开源 `BAAI/bge-small-zh-v1.5`（0 元、材料不外发、可离线复现），符合 `model_id + embed(text)` 接口。相关/无关句余弦 0.64 / 0.21，证明模型确能区分语义。

**评测结果**（`data/eval_report.md`，可复算命令见下）：

| 方案 | 有出处 top-3 命中 | 命中率 | 无依据正确拒绝 |
|---|---|---|---|
| 关键词检索 | 31/35 | 89% | 4/5 |
| 字面哈希向量（21 号替身） | 28/35 | 80% | 0/5 |
| 语义向量模型 | 35/35 | 100% | 4/5 |

- 语义方案达到并超过 ≥80% 目标，且在 7/7 个知识类别上均满分；这正是 21 号票"哈希替身无法证明语义优势"的补验。
- 无依据题：语义正确拒绝 4/5（"相对论时空弯曲"一题因与课程"卷积/形变"共享字而被弱命中 0.49，逐题列在报告第 39 行）；字面哈希 0/5 全部误命中，印证它不懂语义。
- 复算命令：`HF_ENDPOINT=https://hf-mirror.com PYTHONPATH=backend .venv/Scripts/python.exe -m mvstudy.domains.knowledge.run_eval --min-score 0.45`

## 已完成：三类图像的理解路径骨架（第 2 项验收的一部分）

`image_understanding.py` + `test_image_understanding.py`：
- 登记三类图的真实台账条目：普通图片（MNIST）、标注图（COCO 实例掩码 / COCO 关键点）、训练曲线（ResNet 官方 Caffe 曲线），含来源、许可、可见范围、缺件状态。
- `understand()` 按身份过滤可见材料后交给视觉适配器，产出含输入/许可/模型版本/回答/判断依据/缺件的留痕记录；预留获准适配器注入点。
- 权限验证：学生只见 course，教师/admin 见全部；反事实测试确认 staff 条目不泄露给学生。
- **当前默认适配器对三类图一律返回 `insufficient_evidence`**，缺件原因写明 `local_image_file` / `authorized_vision_model` / `model_license`。

## 未决项（真实外部前置未满足，故第 2 项不勾选、票不关闭）

1. **无真实图片文件本体**：台账登记的是来源链接（cases.md 第七节明确"材料落库与 file_id 绑定"缺件），本地没有可送模型的图片。
2. **无获准视觉模型及许可**：没有视觉理解模型，也没有其使用许可；不向未获准服务外发课程材料。
3. **无课程方标注题集**：本次评测题是自构造，非 gold set；回答表述忠实度未由人工核对，命中率只反映"能否定位出处"。
4. 上述三项属 5 号对接的外部前置，补齐后需：注入获准视觉适配器重跑三类图留痕、用标注题复核忠实度，届时再勾选第 2 项并关票。

测试证据（Python 3.13、`.venv`、`PYTHONPATH=backend`）：
- `python -m pytest backend/mvstudy/domains/ -q`：238 passed，知识域 35 passed，无回归。
- 新增测试：`test_course_data.py`(6) `test_course_evaluation.py`(5) `test_image_understanding.py`(5)。
