# 助教运行实验与服务状态（G1、H1）

## 从助教提交并查回实验

按[实验启动说明](../experiments/COURSE_ALGORITHMS.md#启动)升级到 Alembic head，启动正式 Web 和独立 worker。两者共用数据库和 F1 私有卷。用户需要 `case.read`，提交另需 `run.create`。开发种子的学生和教师默认没有提交权限，可由管理员在角色权限页授权。

1. 带登录后的 Bearer 凭证，向 `POST /api/assistant/turns` 发送下例。换成实际发布并绑定了 `edge/1` 的案例和版本。已选图片但没选算法时，助教从 A1 提示这个版本可用的算法，不代选。

   ```json
   {"message":"运行边缘检测","intent":"run","case_id":"edge-case","version":1,"algorithm_id":"edge","algorithm_version":"1","params":{"low":50,"high":150}}
   ```

2. 返回 `state:"needs_input"`、`missing:["input_file_id"]`，此时没有入队。用 `POST /api/files` 上传本人图片，将返回的 `file_id` 作为 `input_file_id` 加到**原请求**，再发送一次。收到 `state:"submitted"` 后保存 `result.run_id`。使用算法默认参数时传 `"params":{}`。
3. 仍向 G1 发送 `{"message":"进度如何？","intent":"run_status","run_id":"实际编号"}`。`state:"completed"` 代表查询完成；看 `result.status` 区分 `queued / running / succeeded / failed`。成功后用 `GET /api/files/{file_id}` 下载 `result.outputs` 中的产物。失败时直接显示 A3 的 `result.error.message`，重查不会再次入队。

显式入口不调用模型。正式宿主暂未接入自由文本分类及 Q1、R1、E2，未配置的调用返回 503。真实模型与获准数据范围在 28 号票单独验证。

## H1 服务状态

- `GET /api/health` 只返回 `{"status":"ok"}`，即使携带令牌也不查库。它不代表实验可执行。
- `GET /api/admin/health` 需要管理员角色和 `admin.health`。已有库升级后，在「角色权限 → 管理员」勾选并保存，迁移不自动提权。未登录 401，权限不足 403。
- 详情列出 `database`、`runner`。数据库与调度器正常时为 200 `ok`。若调度器没有持有本库的会话锁或探测异常，为 200 `degraded`，`runner` 为 `down`。检查 worker 是否连到同一数据库；持有锁不代表每个算法或权重就绪，具体版本查 A1。身份库或助教表不可用时返回 503 `down`，错误码 `service_unavailable`。

## 复测

在仓库根目录，以 Python 3.12 运行固定模型测试：

```powershell
py -3.12 -m venv .venv
.venv/Scripts/python -X utf8 -m pip install -r backend/requirements.txt
$env:PYTHONPATH = "backend"
.venv/Scripts/python -m pytest backend/mvstudy/domains/assistant -q
.venv/Scripts/python tools/check_layout.py
```

固定模型只替代 SDK 的 `Model` 边界。运行[跨域测试](../../../../tests/test_experiment_runs.py)时，将 `TEST_DATABASE_URL` 指向专用 PostgreSQL 16 测试库；测试会在独立 schema 和临时文件卷运行真实算法。全程不需要模型密钥。

```powershell
.venv/Scripts/python -m pytest -q tests/test_experiment_runs.py -k "assistant or health"
```

## 宿主装配边界

`mvstudy.domains.assistant.create_assistant_blueprint` 供正式宿主注册，不能挂到匿名的 review demo：

- `actor_provider`：每次请求从服务端当前登录态取得 actor；未登录返回 `None`。请求体不能设置身份。权限与资源归属由能力提供方逐次核对。
- `tools`：按接口清单提供 `async provider(actor, **params)`，返回原接口结果。正式宿主绑定 `RUN_TOOLS`（`run_algorithm`、`get_run`）和只用于补选的 `run_catalog`。同步数据库工作在线程内使用独立会话，按回合剩余时间限制 SQL 等待并在提交前检查截止时间。
- `model`：由获准环境构造的 Agents SDK Model；显式 intent 不需要模型。模型端点、模型名和凭证不写入源码。

## 运行与失败语义

- `timeout_s` 默认 30 秒，覆盖模型与工具的整个回合。提供方需遵守异步取消；超时为 503 `service_unavailable`，不会自动重试有副作用的调用。
- 提供方适配层可抛 `AssistantError(code, message, status)` 保留目标接口的 400/403/404 等错误；未知异常只返回通用 503，不暴露内部错误文本。
- G1 检查字段名、类型、必填与工具白名单。算法自己的 JSON Schema、版本绑定、阈值关系和资源授权由 A1/A2 提供方验证（22 号真实接入）；G1 不复制 Canny 业务规则。
- 模型只选择工具。对象标识、图片、算法版本和参数只取请求中的已有选择；问答内容只取用户原问题。模型补造的值不会进入提供方。未选图片返回 `needs_input` 和“请选择图片”；续答需带回已有选择。
- SDK 工具回调只收集选择；整批选择校验通过后才调用提供方。同批完全重复只调用一次，矛盾工具或参数整批拒绝，不会产生隐藏运行。跨 HTTP 重试不承诺幂等；超时后若提供方已受理，后续需按真实运行记录核对，不应盲目再次提交。
- 工具结果直接返回，不再经模型改写；模型自己生成的结果文本不会成为 G1 结果。SDK tracing 被关闭，避免隐式发送调用内容。
- 每次实际调用产生一条 `tool.finished`，追问不计。查到一次失败的运行仍是成功查询；算法终态只由 3 号写 `run.finished`。只有授权成功的结果才关联运行编号；入队成功时另带已验证的案例版本和可选班级。不写正文、源码、图片、模型输入或参数。
- A2 入队和 `pending_tool_events` 同事务提交。每次实际调用结束后，在回合剩余时间内尝试投递最多 100 条（补发预算上限 1 秒）。成功即移除待发项，超时或失败保留原编号和发生时间，下次调用自动补发。恢复后可查询一次本人运行触发补发，无需重新提交。退回 0010 前应先补发所有待发事件，再暂停新请求；有积压时迁移拒绝降级。
- H1 探测和 E1 补发异常在服务端记录异常类型、可用的 SQLSTATE 及相关事件编号，不记录异常正文、连接串或查询参数。

## 自由文本的披露边界

- 分类模型只收到通过本地边界检查的 `message`，不收到整个请求、结构化 `params`、对象编号或文件上下文；工具返回值不会再次送模型。Q1 收到同一个原问题与其契约允许的已选上下文，资源权限仍由 Q1 验证。
- 中英文教学问题、括号、引号、冒号、空行、多句及公式保持原样；例如 `Explain Canny (edge detection)`、`What is a shell command?`、`y = x + 1`。提及函数、代码或脚本的原理讨论不会仅因术语被拒绝。句子整体交模型，未压缩成关键词。
- `source/before/after` 源材料通道始终在模型及 Q1 之前拒绝。对误粘贴到 message 的材料，逐行识别围栏、差异头、Python 语句/调用、残缺声明及典型 JavaScript 声明；带说明前缀的材料也提示本地评审。明确要求执行脚本或命令的请求返回 `unsupported_intent`，不因模型选择白名单运行而放行。显式 intent 遵守同一检查。
- 本地识别用于减少误粘贴，不是任意语言/伪装文本 DLP，也不是外发授权：公式与程序表达式存在重叠。28 号接入须先取得模型服务及输入数据的外发许可，正式宿主只装配获准模型与提供方；不能用“通过识别”替代授权。源码与差异仍应由本地评审入口收取。

固定模型回归通过 G1 和真实 SDK Runner，覆盖矛盾批次零调用、重复选择只提交一次、模型捏造对象、源码/脚本零外发、普通教学问题、超时取消和逐请求身份。
