# 20 — 把实验变成可追踪的运行记录

**Parent:** [3 号 Spec](../../../docs/task-03-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** A2 入队并固定所有输入；有容量的独立进程执行，A3 供刷新和查询，F1 返回可下载产物。

**Blocked by:** [14 — 从指定案例版本启动匹配的实验](14-launch.md)；[15 — 幂等接收班级学习事件](15-events.md)

**Status:** ready-for-agent

- [ ] 两人同时提交各得 run_id 和各自结果；越界参数在入队前返回 400，产物与 succeeded 同事务登记。
- [ ] 超时、启动失败、worker 重启后失去进程均进入 failed，资源释放，产生唯一终态事件。

## 本地集成验证（2026-12-14，待提交合入）

- 基于合入 #30、#31 的 `main`（`c2542cb`），使用 Python 3.12、隔离 PostgreSQL 16 和独立 F1 文件卷。按[实验部署说明](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md#复测)准备环境；另设本机专用 `TASK09_TEST_DATABASE_URL`（库名以 `_task09_demo` 结尾），`python -m pytest -q tests backend/mvstudy`：394 项通过。
- 用上述基线在 0008 建立测试数据，升级至 0009 后，案例绑定、任务、提交源码、0 分和评语均保留，`alembic check` 通过。学生把实验结果图作为作业提交后，教师能从该提交读取结果图，不能直接读取学生的私有文件或运行记录；同学不能读取该附件。
- [跨域测试](../../../tests/test_experiment_runs.py)覆盖两人同时提交、不可交叉读取、权限与班级、越界不入队、超时终止、启动失败、调度器异常退出后恢复、文件与数据库回滚、E1 补发与去重。
- 无头 Edge 连接真实登录、C2、A1–A3、F1 和独立 worker。排队中和完成后刷新均保留同一编号，下载图像的边缘只在 x=3、4。棋盘格识别失败可换图重试。Web 环境未安装 OpenCV。
