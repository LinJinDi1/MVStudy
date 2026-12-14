# 在线实验：部署与验收

正式链路是 **C2 发布版本 → A1 选算法 → F1 上传 → A2 入队 → worker 执行 → A3 查结果 → F1 下载**。Web 不装 OpenCV 或模型也能提供页面和 API。数据库中保留 2 号已有的绑定，另登记 15 个课程版本；登记不会自动创建或修改任何课程案例。

## 启动

从仓库根执行。按[平台说明](../platform/README.md)配置 PostgreSQL 16 和 `.env`。Web 与 worker 须指向同一数据库、同一私有文件卷，使用相同的 `MAX_CONTENT_LENGTH`。升级现有库前备份数据库和文件卷，先在恢复副本演练。

```powershell
py -3.12 -m venv .venv-web
py -3.12 -m venv .venv-worker
.\.venv-web\Scripts\python -m pip install -r backend/requirements.txt
.\.venv-worker\Scripts\python -m pip install -r backend/mvstudy/domains/experiments/requirements-worker.txt
.\.venv-web\Scripts\python -m alembic upgrade head
.\.venv-web\Scripts\python -m alembic check
```

`0010_merge_runs_reviews` 合并 `0009_experiments_runs` 和 `0009_submission_reviews`。从任一分支执行 `alembic upgrade head` 会补齐另一条迁移，无需先降级。已存在的同编号同版本算法定义如不一致，升级会回滚，需核对登记版本而非覆盖。

已有作业评审时，回退到 0008 会被评审约束拒绝。成功降回 0008 会删除运行记录、产物关联和学习事件；保留算法登记、案例绑定与 F1 文件。恢复历史运行需用备份。

在两个终端分别运行以下两组命令。只在空的开发库初始化[平台种子](../platform/README.md#开发种子)。

```powershell
# 终端一：正式 Web 入口
$env:PYTHONPATH = (Resolve-Path backend).Path
.\.venv-web\Scripts\python -m flask --app mvstudy.app:create_app run --port 8000

# 终端二：每个数据库一个调度器
$env:PYTHONPATH = (Resolve-Path backend).Path
.\.venv-worker\Scripts\python -m mvstudy.domains.experiments.worker
```

前端按项目惯例运行 `npm ci --prefix frontend` 和 `npm run dev --prefix frontend`。本地代理将 `/api` 转发到 8000。正式应用用平台登录凭证；`X-Actor` 仅供无库演示宿主使用。

## 用自己的图片检查一次

1. 教师或案例维护者用 [C2](../../../../docs/interfaces.md) 发布一份自有材料和绑定，例如 `"algorithms":[{"algorithm_id":"edge","algorithm_version":"1"}]`。已有阅读版请发布新版本，原链接仍打开原版。未绑定版本没有启动按钮。
2. 运行者需有 `case.read` 和 `run.create`；开发种子的学生和教师默认不含后者。需要时由管理员为测试角色授权，保留原权限。只查本人记录需要 `case.read`。
3. 从案例详情点「启动实验」。用 8×8 左半黑、右半白的 PNG，保留阈值 50 和 150。排队时刷新，运行编号应相同。完成后下载，按从 0 开始的横坐标，第 3、4 列为白，其余为黑。每次点击运行产生新编号，换参数不必重传原图。
4. API 或助教调用者可用 `GET /api/runs?case_id=...&version=1` 找回本人的记录。域内调用从 `mvstudy.domains.experiments` 导入 `catalog`、`submit_run`、`get_run`、`list_runs`；传入数据库会话和平台解析的 actor。不能在正文指定 owner。

**排队不动**：先确认调度器连接的是同一数据库。单调度器按入队顺序领取未锁定行，一次一个计算子进程，空闲时每 0.5 秒检查一次。启动时先取得 PostgreSQL 会话锁，再把上次遗留的 running 标成 `worker_lost`，未领取的 queued 继续执行。算法超时会终止子进程。F1 产物与成功状态同事务登记；失败的输出为空。E1 按 `run.finished:<run_id>` 和固定终态时间重试，确认失败不会改写运行结果。

**输入和资源**：每次一张 PNG/JPEG，单帧、两边均不超过 4096 像素。F1 输入和输出各受单文件上限约束，默认 512 KiB；压缩的 JPEG 转成 PNG 后可能更大。CPU 算子和 edge 超时 30 秒，模型 120 秒，工位示例 180 秒。OpenCV 计算使用一个线程。中文标注需 Windows 微软雅黑或 Linux 的 Noto Sans CJK 字体。

## 课程版本 1 的实测范围

参数、默认值、入口及预期产物见 [v1 登记快照](course_catalog.py)。新封装另建版本及迁移，不改既有快照。下表使用 64×64 的 8×8 自制棋盘格（左上白）和默认参数；8 项均通过测试案例发布、独立子进程、受控下载。统计值来自同一输入的算子实测，不是正式教学素材的验收结果。

| algorithm_id | 本机结果 |
|---|---|
| preprocess | 高斯滤波后二值化，4096 像素中 2048 个亮点 |
| camera-calib | 标出 7×7 共 49 个内角点；只做角点检测，不估算相机内参 |
| image-annotate | 居中标注 object，边框从 (12,12) 到 (51,51) |
| binary-segment | 2048 个前景像素；勾选反转后逐像素互补 |
| template-ocr | 8 邻域下得到 1 个相连候选区；不做字符识别 |
| sobel | 双方向、阈值 80，1596 个边缘像素 |
| orb | OpenCV ORB 检出 132 个特征点；数量可能随 OpenCV 版本变化 |
| morphology | 3×3 开运算前后均为 2048 个前景像素；另验 4096×4096 全白图用 31×31 腐蚀，剩余 4066×4066 |

### 尚需模型和实际课程的 7 项

仅验证适配器的参数传递、输出解析和缺权重行为。由算法持有人提供可信的本地权重、相符的 Ultralytics 任务类型和类别、设备、样例和预期结果。在独立 worker 环境安装匹配的 torch 和 ultralytics；通过以下环境变量指向本地文件，`EXPERIMENT_DEVICE` 默认 `cpu`。变更后重启 worker，重新核对 A1 和实际输出。

| algorithm_id | 权重变量 | 待核对产物 |
|---|---|---|
| deep-classify | WEIGHTS_DEEP_CLASSIFY | classify：经置信度过滤的前 k 类 |
| mamba-pcb | WEIGHTS_MAMBA_PCB | detect：PCB 缺陷类别及位置 |
| yolo-board | WEIGHTS_YOLO_BOARD | detect：板材缺陷框及类别 |
| transformer-picking | WEIGHTS_TRANSFORMER_PICKING | detect：果实目标框 |
| cnn-transformer-orchard | WEIGHTS_CNN_TRANSFORMER | segment：果园目标掩膜 |
| smart-line | WEIGHTS_YOLO_BOARD | 产线工位名、检测图和数量 |
| orchard-harvest | WEIGHTS_TRANSFORMER_PICKING | 采摘工位名、定位图和数量 |

A1 区分“已登记”和“已部署”：worker 启动时检查包和文件，缺件项在对应案例标为暂未部署，A2 返回 503。部署标记不是模型精度或在线心跳。以上入口要求与实际算法相符的权重；工位示例只做单帧检测标注。编号不代表已经取得论文模型。正式案例编号和材料授权以 [29 号台账](../../../../.scratch/mvstudy/issues/29-course-catalog.md) 及 C2 发布结果为准。

## 复测

在 worker 虚拟环境、仓库根执行，先将 `TEST_DATABASE_URL` 指向**专用、可清空**的 PostgreSQL 测试库，不使用业务库。新运行测试自建临时 schema；仓库其他集成测试可能重建 public。

```powershell
$env:PYTHONPATH = (Resolve-Path backend).Path
.\.venv-worker\Scripts\python -m pytest -q backend/mvstudy/domains/experiments backend/mvstudy/domains/analytics/test_events.py tests/test_experiment_runs.py tests/test_cases_catalog.py
python tools/check_layout.py
npm run build --prefix frontend
```
