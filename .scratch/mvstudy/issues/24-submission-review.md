# 24 — 从指定作业版本生成静态评审

**Parent:** [7 号 Spec](../../../docs/task-07-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** R1 的作业模式经 S3 取有限文本；R2 重查原提交权限。评审绑定不可变提交文件与规则版本。

**Blocked by:** [17 — 上传并重交不可变的作业版本](17-submit.md)；[23 — 登录后找回自己的粘贴评审](23-private-review.md)

**Status:** done

- [x] 学生重交后原 review_id 指向原文件；教师失去该班权限后按原编号读取返回 404。
- [x] 混传文本与作业模式、拼接其他提交的附件、提交任意 URL 均被拒；输出有实际文件名和行号。

**主线复测（2026-12-14）** 实现 `b034fba` 经 PR #33 合入 `main`。`27efa5e` 将两条 0009 迁移合流到 `0010_merge_runs_reviews`。从评审分支升级后，原作业评审、粘贴评审、附件和 0 分记录可读，学生仍不能查看教师评审。主线全量 401 项通过，`alembic check` 无差异，见 [20 号验收](20-jobs.md)。

**分支验收（基线 `c2542cb`）**

- Python 3.12、独立 PostgreSQL 16，设置 `PYTHONPATH=backend` 和 `TEST_DATABASE_URL`，运行 `python -m pytest backend/mvstudy/domains/review tests/test_private_review.py tests/test_review_integration.py tests/test_submission_review.py -q`，15 项通过。通过真实发布、上传、重交 ZIP 和撤权验证原版本定位、包内路径、跨班隔离、混配拒绝及复合外键。升级前的粘贴记录仍可按编号查回。
- 按[评审复测说明](../../../backend/mvstudy/domains/review/README.md)运行 `vitest run src/features/review`，7 项通过。正式和演示前端构建、根目录 `python tools/check_layout.py` 均通过。
- 全量后端测试 351 项通过，Windows 上 1 项 ZIP 反斜杠路径测试失败。该失败及 `alembic check` 中教学表和提交外键差异均在未修改的基线复现。该分支当时仅有 `0009_submission_reviews` 一个 head。
