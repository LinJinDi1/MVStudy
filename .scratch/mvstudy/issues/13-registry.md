# 13 — 按版本查找登记算法

**Parent:** [3 号 Spec](../../../docs/task-03-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 通过 A1 列出真实注册逻辑中的教学算法、参数范围、超时和产物类型；先用自有样例验证登记和执行绑定。

**Blocked by:** [03 — 运行一个预登记的本地教学样例](03-single-run.md)；[01 — 从空库登录并识别所属班级](01-login.md)

**Status:** ready-for-agent

- [ ] 服务重启后同一标识和版本能取回相同定义；目录只列可调用的教学算法。
- [ ] 请求不存在的算法版被拒；自制算子登记过程可由首个获准实验室算子复用。

## 本地集成验证（2026-12-14，待提交合入）

沿用 2 号的 `0007_algorithms` 和 `0008_case_algorithms`。0009 追加 15 个课程版本；原样例 edge/1、旧案例材料与新旧绑定均通过升级、降级、再升级检查。C2 可发布登记版本，A1 仅给出可执行项，A2 拒绝未知版本和未部署项。验证入口与环境见[实验部署说明](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md#复测)。
