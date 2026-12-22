# 30 — 从十五个案例运行配套教学算法

**Parent:** [3 号 Spec](../../../docs/task-03-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 通过正式实验队列执行 29 号自制课程的 15 个本地算法，逐项交付可重复的输入、参数和实测记录。

**Blocked by:** [20 — 把实验变成可追踪的运行记录](20-jobs.md)；[29 — 交付十五项实际课程案例](29-course-catalog.md)

**Status:** done

- [x] [15 项 v1 的输入、参数范围、预期与实测结果](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md)逐项核对；全部 CPU 运行，不需要权重。
- [x] 从[每个自制案例](../../../backend/mvstudy/domains/cases/course_v1/README.md)进入并运行指定版本。部署说明包含迁移、导入、授权、启动、输入及资源限制、队列与故障处理。

## 验收（2026-12-21）

实现 `3faf520`；前置 20 号已在开工基线，29 号由 `1224465` 实现、`d11790c` 关闭。采用原有 8 个无权重算子、Pillow 水平差分 edge/1 和新增 6 个 OpenCV 算子。保留 7 个可选模型登记和旧案例绑定。

- `python -m pytest -q tests/test_course_pack.py backend/mvstudy/domains/experiments/test_course_algorithms.py`：正式 Flask、隔离 PostgreSQL 16 和真实计算子进程。15 组 C1 样图经 F1 上传、A1 核对版本、A2 提交、A3 查询、F1 下载；结果与仓库独立脚本逐像素一致，其他学生读取产物均为 404。覆盖非法阈值、无直线、无候选轮廓等情况。
- `npm run build --prefix frontend` 后用无头 Edge 从学生端逐课点击「启动实验」「运行算法」「下载结果」。15/15 成功，逐一核对输入、参数、结果及事件。另测刷新找回、调整面积阈值复用原图、手动换图和 390 像素宽布局。19 次实际运行均有一份产物和一个终态事件。
- `python tools/check_layout.py`、改动业务文件 mypy 和 pyflakes 通过。部署时在实际数据库导入课程并启动 worker，不复制验收库。

## 历史记录（2026-12-14，旧候选范围，已由上方清单替代）

[逐项记录、资源上限和启动命令](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md)：15 个 v1 均经 C2 发布到测试案例；8 个本地算子以合成输入跑通到下载。其余 7 项仅验证模型适配器和未部署提示，未做真实推理。

当时仅有测试案例，未写入正式库。原候选中需要权重的 7 项作为扩展保留，不是本次 15 项的前置。
