# 在线实验：部署与验收

从「课程案例」打开[自制课程](../cases/course_v1/README.md)，点「启动实验」即可带入该版样图。点「运行算法」后，浏览器把样图或替换的图片上传为本人的 F1 输入，A2 入队，独立 worker 计算，A3 返回结果和下载入口。15 项都使用 CPU，不需要模型、权重、GPU 或联网推理。Web 端不需要安装 OpenCV。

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

迁移 0012 追加 6 个算子，保留原始登记、案例版本与绑定。迁移本身不导入课程；在仓库根用 Web 环境执行以下命令。只在空的开发库初始化[平台种子](../platform/README.md#开发种子)，已有库请换成现有教师的用户编号。

```powershell
$env:PYTHONPATH = (Resolve-Path backend).Path
# 仅空开发库：.\.venv-web\Scripts\python -m mvstudy.domains.platform.seed
.\.venv-web\Scripts\python -m mvstudy.domains.cases.course_pack --owner u-t01
```

在两个终端分别运行以下两组命令。升级后要重启 worker，完成依赖自检后 A1 才会列出新增的可运行版本。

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

## 课程 v1：15 组样图与实际结果

2026-12-21，本机 PostgreSQL 16、正式 Flask 应用、编译后的 Vue 页面和独立 worker。管理员保留原权限并为学生开启 `run.create`，学生在 Edge 逐项启动、运行、下载。下表各行均为案例 v1、算法版本 `1`；案例编号是 `cv-序号-算法编号`，如 `cv-11-canny`。每个链接指向实际输入（384×240 PNG），同目录有 `example.py`。15 个下载结果均与独立执行示例所得 PNG 逐像素一致。

统一启动命令见上方；依赖为 [worker 环境](requirements-worker.txt)，本次 Python 3.12.9、Pillow 11.3.0、NumPy 2.5.5、OpenCV 4.14.0。每项使用默认值。表中耗时是这次 A3 的 `elapsed_ms`，不包含排队等待。不同 OpenCV 版本的特征点和线段可能略有差异。

| 序号 · 算法 / 样图 | 默认参数与范围 | 应看到的特征及本次实测 | 毫秒 |
|---|---|---|---:|
| [01 preprocess](../cases/course_v1/preprocess/sample.png) | filter_size=3（1–31 奇数），threshold=128（0–255） | 平滑后保留三个亮斑，白像素 14332 | 1099 |
| [02 camera-calib](../cases/course_v1/camera-calib/sample.png) | board_width=7，board_height=7（均为 3–20） | 标记 49 个内角点，不估算相机内参 | 1090 |
| [03 image-annotate](../cases/course_v1/image-annotate/sample.png) | label=object（1–40 字符），box_w=40，box_h=40（均为 1–1000） | 标注中心零件，框 (172,100) 至 (211,139) | 1054 |
| [04 binary-segment](../cases/course_v1/binary-segment/sample.png) | threshold=127（0–255），invert=false（布尔） | 保留中、右两枚圆片，白像素 13538 | 1157 |
| [05 template-ocr](../cases/course_v1/template-ocr/sample.png) | min_area=20（1–10000），invert=false（布尔） | 4 个字符候选框，无碎点框，不识别文字 | 1128 |
| [06 sobel](../cases/course_v1/sobel/sample.png) | threshold=80（1–255），direction=both（x / y / both） | 窗格横竖边均有响应，8380 个边缘像素 | 1087 |
| [07 orb](../cases/course_v1/orb/sample.png) | max_features=300（10–2000） | 在图案、焊盘周围标出特征点，示例保留 300 个 | 1438 |
| [08 morphology](../cases/course_v1/morphology/sample.png) | operation=open（erode / dilate / open / close），kernel_size=3（1–31 奇数） | 去掉孤点与细线，前景 13717 → 13659 像素 | 1118 |
| [09 edge](../cases/course_v1/edge/sample.png) | low=50，high=150（0–255，low < high） | 水平差分，中条灰边、右条白边各 608 像素 | 942 |
| [10 equalize](../cases/course_v1/equalize/sample.png) | strength=100（0–100%） | 表盘灰度 100–128 拉伸至 0–255 | 1075 |
| [11 canny](../cases/course_v1/canny/sample.png) | low=50，high=150（0–255，low < high） | 左侧 559 个白边像素，右半幅全黑 | 1090 |
| [12 hough-lines](../cases/course_v1/hough-lines/sample.png) | min_length=60（1–4096），max_gap=10（0–256） | 橙线覆盖两侧斜线和地平线，共标出 16 条线段 | 1152 |
| [13 harris](../cases/course_v1/harris/sample.png) | quality=10（1–99%） | 前两组拐角标橙，248 个着色像素 | 1137 |
| [14 hsv-segment](../cases/course_v1/hsv-segment/sample.png) | hue_min=35，hue_max=85（0–179，下限 ≤ 上限），min_saturation=80（0–255） | 上中、左下两枚绿色圆片，白像素 10802 | 1145 |
| [15 contours](../cases/course_v1/contours/sample.png) | threshold=127（0–255），min_area=300（1–16777216） | 3 条外轮廓，内孔无标记；面积下限改 5000 后剩 2 条 | 1199 |

输入约束以 A1 的 `input_schema` 为准，见 [edge 登记](registry.py)和[其余快照](course_catalog.py)。C2 发布后旧案例始终绑定原算法版本；新增封装另建版本及迁移。

## 另存的 7 个模型扩展（不计入上述课程）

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
.\.venv-worker\Scripts\python -m pytest -q backend/mvstudy/domains/experiments backend/mvstudy/domains/analytics/test_events.py tests/test_experiment_runs.py tests/test_cases_catalog.py tests/test_course_pack.py
python tools/check_layout.py
npm run build --prefix frontend
```
