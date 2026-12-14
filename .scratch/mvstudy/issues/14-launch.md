# 14 — 从指定案例版本启动匹配的实验

**Parent:** [2 号 Spec](../../../docs/task-02-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 在 C2 中绑定 A1 已登记版本，学生点击案例的启动实验按钮时带上明确的案例和算法版本。

**Blocked by:** [12 — 发布新版本并重开旧版](12-publish.md)；[13 — 按版本查找登记算法](13-registry.md)

**Status:** done

- [x] 未知算法版发布失败；升级案例的算法后从旧案例进入仍带原版。
- [x] 阅读版没有算法时显示材料；已绑定版在实验页显示相应输入项。

## 主线验收（2026-12-14）

实现 `184377a` 经 PR #28 合入 `main`，[12 号](12-publish.md)和[13 号](13-registry.md)均已关闭。在 `27efa5e` 使用 PostgreSQL 16 运行 `python -m pytest -q tests backend/mvstudy`：401 项通过。Edge 实测从阅读版返回旧版仍启动 edge/1，参数与下载结果正确。结构检查和前端构建通过。

## 分支验收（2026-12-09）

交付包 `MVStudy-task02-cases-14-launch-20261208.zip` 集成到 `feat/task-02`，基线 `c10631b`。

- **版本与权限。** C2 拒绝未知算法版本，不产生半个新版本。案例的新旧版本各读自己的绑定；正式宿主不接受演示身份头。只读账号可阅读案例，上传实验图片和提交运行还需 `run.create`；下载只返回本人指定运行实际产生的文件。
- **浏览器实测。** 在隔离库通过平台角色管理给测试学生授予运行权限。无头 Edge 登录后在两个版本之间前进、后退：阅读版有讲义、无启动入口；旧版启动 `edge/1` 后正确加载参数，提交对应案例版本，下载并显示实际生成的 8×8 边缘图。生产前端类型检查与构建通过。
- **迁移。** PostgreSQL 18.3 隔离库从 `0007_algorithms` 升至当时的唯一 head `0008_case_algorithms`、降回再升级，原有案例、材料和算法记录均保留。两个新增表的模型与库表一致。后续持久队列和迁移合流见 [20 号](20-jobs.md)。
- **后端复测。** 仅在可清空的独立库设置 `TEST_DATABASE_URL` 和 `PYTHONPATH=backend`；运行 `python -m pytest -q backend/mvstudy/domains/cases backend/mvstudy/domains/experiments tests/test_cases_catalog.py tests/test_platform_integration.py tests/test_platform_files.py tests/test_private_review.py tests/test_layout.py`，129 项通过。
- **当时的失败。** 分支检查发现 knowledge 2 条、teaching 4 条跨域导入；9 号演示套件有 3 项因旧种子的 assignments 列顺序报错。上述问题在本次主线复测中均未复现。
