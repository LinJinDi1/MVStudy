# 26 — 教师读取真实班级统计和周报

**Parent:** [8 号 Spec](../../../docs/task-08-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 通过 E2/E3 读取授权课堂的发布快照、运行、提交、评分和提问事件；首页、教师页、独立入口可共享同一快照。

**Blocked by:** [18 — 批改教师实际选定的提交](18-grade.md)；[20 — 把实验变成可追踪的运行记录](20-jobs.md)；[21 — 从可见课程版本获得分层回答](21-rag.md)

**Status:** done

- [x] 4 个名额 2 人交，重交后仍是 0.5；运行成功率用已结束运行，提问仅按 5 号事件去重。
- [x] 切换班级或区间后重算，拒绝学生和跨班访问；无分母显示暂无数据，周报带 as_of 及可复算的指标。

**原验收证据：** 源分支 `feat/task-26-real-data`，实现提交 `60f89f0`，经 fork `W-Vera/MVStudy` 提交 PR #38 合入 `main`。测试命令 `PYTHONPATH=backend python -m pytest backend/mvstudy/domains/analytics -q`：27 passed（其中 test_real_snapshot.py 的 4 项使用手建 SQLite 表）。覆盖完成率 0.5、知识点去重、成绩分档、运行成功率 2/3、切班切区间、403/404、无分母 null 与周报可复算；全后端 271 passed 1 skipped，`python tools/check_layout.py` 通过。接口自检 E2 200 / completion_rate=0.5、E3 200、学生身份 403。

**28 号集成复测：** `4d5eedd` 将上述 4 项迁至[隔离 PostgreSQL 与正式 Flask 入口](../../../tests/test_analytics_snapshot.py)，补充普通作业、截止边界和逾期重交。配置 `PYTHONPATH=backend` 与专用 `TEST_DATABASE_URL` 后，运行 `python -m pytest -q tests/test_analytics_snapshot.py backend/mvstudy/domains/analytics`：28 passed。详见 [28 号审查记录](28-all-tools.md#集成审查与修复)。
