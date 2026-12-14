# 25 — 从批改页比较参考与学生版本

**Parent:** [7 号 Spec](../../../docs/task-07-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 教师由选中的提交进入评审区；R3 支持两段文本或获准的同版参考文件，并把差异状态显示给教师。

**Blocked by:** [18 — 批改教师实际选定的提交](18-grade.md)；[24 — 从指定作业版本生成静态评审](24-submission-review.md)

**Status:** done

- [x] 替换一行得一增一删；超过 1000 行时计数仍是全文结果，详情最多 1000 项。
- [x] 缺参考走 no_reference；显式错误参考得 404；已有 before/after 客户端仍能读 summary 和 diff。

**验收记录（2026-12-14）** 实现提交 `e3421d7` 和迁移提交 `9b460a7` 已进入任务七集成分支，基线为 `3738f20`。本票随 PR 合入团队主线后在主线生效。

- 教师从「代码评审」里的批改名单选择作业、学生、提交版本和源码。使用 T2、T3、S2、S3 和案例可见材料校验参考文件，差异由 R3 本地计算，不写成绩。团队主线尚无独立批改页，后续可按[对接说明](../../../backend/mvstudy/domains/review/README.md)携带两个编号跳转同一入口。
- 在隔离 PostgreSQL 16 和 Python 3.12 环境，按复测说明运行评审相关 pytest，22 项通过。覆盖全文计数和 1000 行详情边界、旧文本客户端、无参考、错版、跨班、撤权及混配文件。安装 worker 测试依赖并设置两个独立测试库后，`python -m pytest backend/mvstudy/domains tests -q -rs` 全量 406 项通过。
- `vitest run src/features/review` 18 项通过。正式与演示构建、根目录 `python tools/check_layout.py` 通过。Edge 实测从教师登录、选择源码、创建静态评审到参考对比，`x=1` 改为 `x=2` 显示一增一删。
- `alembic heads` 仅有 `0010_merge_runs_reviews`。从空库及两条 0009 迁移分别升级到同一终点，`alembic check` 通过。
