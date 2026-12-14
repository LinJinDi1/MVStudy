# 13 — 按版本查找登记算法

**Parent:** [3 号 Spec](../../../docs/task-03-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 通过 A1 列出真实注册逻辑中的教学算法、参数范围、超时和产物类型；先用自有样例验证登记和执行绑定。

**Blocked by:** [03 — 运行一个预登记的本地教学样例](03-single-run.md)；[01 — 从空库登录并识别所属班级](01-login.md)

**Status:** done

- [x] 服务重启后同一标识和版本能取回相同定义；目录只列可调用的教学算法。
- [x] 请求不存在的算法版被拒；自制算子登记过程可由首个获准实验室算子复用。

## 主线验收（2026-12-14）

- `385ffc9` 登记样例 edge/1；`184377a` 引入算法表及案例版本绑定；`9ba2528` 复用同一登记方式追加 15 个课程版本，并按 worker 部署状态过滤目录。真实课程的逐项运行验收另见 [30 号](30-course-algorithms.md)。
- 在 `27efa5e` 运行 `python -m pytest -q tests backend/mvstudy`：401 项通过。重建应用后同版定义一致，A1 仅列可执行项，A2 拒绝未知版本和未部署项；升级、降级、再升级均保留原有登记和绑定。环境见[实验部署说明](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md#复测)。
