# 22 — 从助教运行实验并查看真实进度

**Parent:** [6 号 Spec](../../../docs/task-06-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 将 G1 运行和状态工具接到 3 号 A1～A3，支持补充输入后的单次提交，并向 E1 写工具结果；提供 H1 公共探针与受权详情。

**Blocked by:** [06 — 从一次请求选对教学工具](06-route.md)；[20 — 把实验变成可追踪的运行记录](20-jobs.md)

**Status:** done

- [x] 显式运行从教学身份出发返回真实 run_id；后续查询显示相同产物，错误沿用 A3 的原因。
- [x] 同一失败不重复提交；无权访问他人的运行与结果；探针异常时管理员看到降级，公共探针无组件详情。

## 验收证据（2026-12-14）

集成分支 `integrate/task-06-assistant`，基线 `7f50b78` 已包含 06、20。实现 `5fa5773`；审查修复 `7d5b6df` 限制补发耗时并保留脱敏故障原因。[使用说明与升级步骤](../../../backend/mvstudy/domains/assistant/README.md) · [跨域测试](../../../tests/test_experiment_runs.py)。

- G1 通过真实登录身份查询 A1，缺图不入队，补齐只提交一次。A3 与助教查回同一编号的排队、运行中、成功状态；F1 下载的 8×8 样图仅第 3、4 列为白（从 0 计）。启动失败保留 A3 的 `start_failed`，反复查进度不重提。同学查运行或下载产物均为 404。
- 固定模型重复选择时，失败请求只有一条失败事件，补正后只生成一次运行。阻塞入队至超时不留下迟到任务；E1 拒收或锁等待不改变已受理结果，恢复后跨应用重启按原编号和时间补发。另实测教师获权提交，撤权后用原令牌再提交为 403，仍能查回本人运行。
- H1 公共探针仅返回存活；有权管理员可区分正常、调度器降级及数据库未就绪。无头 Edge 实测管理员撤销、恢复 `admin.health` 并刷新确认。已有库需显式授予此权限。
- Python 3.12、隔离 PostgreSQL 16.15、独立文件卷，按[实验复测说明](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md#复测)配置 `PYTHONPATH`、`TEST_DATABASE_URL` 及另一个本机 `*_task09_demo` 库的 `TASK09_TEST_DATABASE_URL`。`python -m pytest -q tests backend/mvstudy` 全量 417 项通过；审查修复后 `python -m pytest -q tests/test_experiment_runs.py` 26 项通过（含新增慢 E1 用例）。相关生产文件 mypy、`python tools/check_layout.py`、`npm run build --prefix frontend` 通过。
- `python -m alembic heads` 仅 `0011_pending_tool_events`，`python -m alembic check` 无差异。含数据的 0010 升级、降级再升级保留既有权限、运行、PNG 与已送达事件；仍有待发事件时拒绝降级。

本票只验收显式入口和固定模型；未调用外部模型，真实模型验收留给 28 号。单次提交以一次 G1 回合为界；网络断开后先查本人 `GET /api/runs`，不自动重发运行请求。
