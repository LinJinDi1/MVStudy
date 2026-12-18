# 28 — 从自然语言请求取得课程、评审和班级结果

**Parent:** [6 号 Spec](../../../docs/task-06-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 接通其余三个工具，并以选定供应方验证五种意图；保存可复查的 Prompt 和输入输出规范。

**Blocked by:** [22 — 从助教运行实验并查看真实进度](22-agent-run.md)；[24 — 从指定作业版本生成静态评审](24-submission-review.md)；[26 — 教师读取真实班级统计和周报](26-analytics.md)

**Status:** done

| 外部前置 | 解锁条件 |
|---|---|
| 真实接入 | 本轮已获准：本机隔离验收，最多 6 次，仅自拟短句、路由提示和工具定义（额度已用完）。 |

- [x] 原理问题仅走 Q1；审核作业只传文件编号，班级查询先验授权；各工具返回原有证据。
- [x] 无可用模型时展示服务失败；测试用确定性模型与获准真实模型的调用结果分别记录。
- [x] 在交付环境用获准模型分别验证一次追问、一次运行和一次有引用回答。

## 验收记录（2026-12-18）

集成分支 `integrate/task-06-assistant`，实现 `52cf7cc`。开工时的 `69d420b` 已含 22、24、26 号实现；按用户指定的 `7f50b78` 审查包含其间合入的完整差异。[实际 Prompt 与工具定义](../../../backend/mvstudy/domains/assistant/turns.py) · [输入输出、授权与复测](../../../backend/mvstudy/domains/assistant/README.md) · [六回合用例](../../../tests/test_assistant_tools.py)。

### 固定模型与离线回归

- 真实 Agents SDK Runner 配固定模型，另用本机回环 Chat Completions 固定响应走正式 Flask 入口。上游 503 只请求一次，缺配置时返回 `service_unavailable`；显式操作不调用模型。伪造身份、源码、脚本、冲突工具批次均不产生业务副作用。
- 同一版本的 G1 答案与 Q1 一致，引用落到《边缘检测入门 / 双阈值怎么选 / 第1段》。换版后旧引用可读；学生不能检索教师答案；notebook 引用对应 C1 的实际单元格，排除输出。一次班级问答产生一条 `question.answered` 和一条 `tool.finished`，高频问题只计一次。
- 作业评审与按编号重开的 R1 报告一致；学生、跨班教师不可读。班级统计与同区间 E2 的业务指标一致；拒绝伪造 `X-Actor`、学生与跨班访问，撤销教师 `analytics.read` 后原令牌的下一次查询返回 403。
- Python 3.12、独立 PostgreSQL 16.15 和临时文件卷。按[实验复测说明](../../../backend/mvstudy/domains/experiments/COURSE_ALGORITHMS.md#复测)配置 `PYTHONPATH`、`TEST_DATABASE_URL` 和独立的 `TASK09_TEST_DATABASE_URL`。全程移除测试进程的真实模型配置，`python -m pytest -q tests backend/mvstudy --tb=short -ra`：438 passed。相关文件 mypy、pyflakes 和 `python tools/check_layout.py` 通过。

### 获准真实模型：6 次请求，全部 HTTP 200

在用户确认的本机交付环境，正式 `create_app()`、隔离 PostgreSQL 16 与私有文件卷、实际 worker，通过 `POST /api/assistant/turns` 发送以下六个无显式 intent 的请求。使用环境中的 `ASSISTANT_API_ENDPOINT`、`ASSISTANT_API_KEY` 和 `ASSISTANT_MODEL`，不保存取值。发送前逐次核对目的地址、消息、工具定义和 6 次上限；无重试、重定向或二次生成。供应方返回的用量合计为输入 4,571、输出 415 token。

| 自拟短句 | 模型选择 | 核对结果 |
|---|---|---|
| 高阈值负责什么？ | `ask_course` | 返回 `answered`，首条引用指向自制案例 v1 讲义 `demo-edge-m1` |
| 请对这张图片运行边缘检测算法。 | `run_algorithm` | 未传图片，追问 `input_file_id`；运行记录仍为 0 |
| 同一句，在 G1 请求中补齐图片编号 | `run_algorithm` | 返回 `submitted` 与运行编号，只入队一次 |
| 查一下刚才提交的实验的运行进度和结果。 | `get_run` | 与该编号 A3 响应一致，状态 `succeeded`；F1 可下载 8×8 黑白边缘图 |
| 请静态评审我选中的作业文件。 | `review_submission` | 与 R1 重开报告一致，定位 `python/undefined-name`，未执行作业 |
| 请统计这个班的作业完成率和高频问题。 | `class_summary` | 4 人应交、1 人提交，完成率 0.25，运行成功率 1，提问计 1 次 |

模型只做路由。课件、图片、作业、账号、业务编号与工具结果均留在本机；Q1 沿用本地文本检索。额度已用完，重做真实调用需另行授权。语义检索质量、图像讲解和目标机部署分别由 31、33 号验收。

### 集成审查与修复

按 `git diff 7f50b78...0d5d346` 独立审查全部 43 个文件，包含其间合入的 22、26 号变更。以下修复只在本地回归，未再调用真实模型。

- **Standards：2 项中等。** `4d5eedd` 让 E2 通过提供方公开用例在数据库中限定班级、任务和提交范围，不再先取其他班级的名单、提交及成绩。原 SQLite 手建表测试改为[正式宿主与迁移后的 PostgreSQL](../../../tests/test_analytics_snapshot.py)。
- **Spec：3 项中等。** `4d5eedd` 排除普通作业，统一汇总、周趋势与重交版本的截止时间。混入普通作业、恰好截止和逾期的提交时，原先汇总为 4/5，修复后 G1、E2、E3 均为 2/4。`381f164` 让 C1 与 Q1 按真实格式识别 notebook，损坏时不引用原文或输出。文件卷缺件时 Q1、G1 返回 503，不写虚假的无依据事件。
- **离线复测：** `python -m pytest -q backend/mvstudy/domains/knowledge backend/mvstudy/domains/cases tests/test_cases_catalog.py` 通过 100 项；`python -m pytest -q tests/test_assistant_tools.py tests/test_analytics_snapshot.py backend/mvstudy/domains/analytics backend/mvstudy/domains/teaching tests/test_task09_submissions.py` 通过 53 项，含同一六回合固定响应场景。相关 29 个文件的 mypy、pyflakes 及仓库目录检查通过。
