# 任务七 · 评审联调与复测

正式入口使用平台登录态。登录后在「代码评审」粘贴代码，点击「开始评审」和「复制编号」，再用「按编号找回评审」查询。浏览器不允许自动复制时可手动选中编号。粘贴评审仅创建者可查。独立演示沿用[演示说明](../../../../modules/task-07/README.md)，不接作业数据。

## 选定作业文件

[接口契约](../../../../docs/interfaces.md)和[字段字典](../../../../docs/database.md)维护公共字段。作业模式的调用顺序如下。

1. 教师在授权范围内选中一个提交版本。调用方从 S2 的附件清单取得该版本的文件编号。压缩包内的源码有独立编号，不能拿压缩包编号代替。
2. 调用方把这两个编号交给 R1。服务端从登录态取得教师身份，用 S3 在本地读取对应文本、语言和文件名。浏览器不能指定另一份源码或链接。
3. 例如第二行是 `print(threshold)`，且文件中没有定义 `threshold`，静态检查会给出文件名、第 2 行、原因和建议。评审表只保存来源、规则版本和结构化结果，不保存源码。代码不执行、不外发、不自动评分。
4. 保存响应里的评审编号。即使学生又交了一版，R2 仍通过 S2 复核原提交和文件的当前读取权限。撤销任课权限后，旧编号会返回 404。有权查看的教师可以按编号找回原评审，行号对应当时的文件。

上线前由部署流程执行 Alembic 迁移。作业评审的两个编号必须同时存在并对应同一个附件，旧粘贴记录的两个编号都为空。已有作业评审时，直接回退到仅支持粘贴的约束会失败，以免丢失记录。

## 本地复测

在仓库根目录使用 Python 3.12 和后端依赖。先把 `TEST_DATABASE_URL` 指向可丢弃的 PostgreSQL 16 测试库。不要使用业务库。数据库用例覆盖登录、提交、重交、跨班访问、文件混配、撤权和历史查询。

```powershell
$env:PYTHONPATH = "backend"
python -m pytest backend/mvstudy/domains/review tests/test_private_review.py tests/test_review_integration.py tests/test_submission_review.py -q -rs
python tools/check_layout.py
```

前端宿主尚未登记通用测试依赖。按当前仓库的锁文件安装后，临时安装以下测试工具，不改共享依赖清单。

```powershell
Push-Location frontend
npm.cmd ci
npm.cmd install --no-save vitest@3 @vue/test-utils@2 jsdom@26
.\node_modules\.bin\vitest.cmd run src/features/review
npm.cmd run build
npm.cmd run build -- --mode review-demo --outDir dist/review-demo
Pop-Location
```
