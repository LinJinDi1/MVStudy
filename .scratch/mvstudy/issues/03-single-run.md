# 03 — 运行一个预登记的本地教学样例

**Parent:** [3 号 Spec](../../../docs/task-03-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 为实验页接通本地样例执行器，用可再分发的小型图像算子贯通选图、输入参数、独立进程和产物。正式目录沿用这份执行契约。

**Blocked by:** None — can start immediately

**Status:** done

- [x] 用一张已知像素的小图断言输出特征；只接受登记算子并按 A1 定义渲染参数。
- [x] 输入越界时不启动进程；运行失败显示原因并可重试，界面可区分排队和完成。

## 交付记录

- 实现提交：`385ffc9`，经 PR #16 合入 `main`；正式宿主接入见 `9ba2528`（PR #34）。
- PR #16 的样例测试：`cd backend && PYTHONPATH=. python -m pytest mvstudy/domains/experiments -q`，当时 11 项通过。已知 8×8 小图（左黑右白）的边缘落在 x=3、4；越界与未知参数返回 400 且不产生运行记录；两人独立 run_id 且不可交叉读；失败带原因并可重试；queued/running 与 succeeded 可区分。
- 结构：`python tools/check_layout.py` 通过；`cd frontend && npm run build` 通过。
- 2026-12-14 在主线复测：Edge 按 A1 显示参数，越界不入队，排队和完成可区分，失败后换图重试成功。原样例的 publisher 仅用于无库演示；正式宿主的独立进程、终态事件与补发见 [20 号验收](20-jobs.md)。
