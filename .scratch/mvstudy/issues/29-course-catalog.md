# 29 — 交付十五项实际课程案例

**Parent:** [2 号 Spec](../../../docs/task-02-spec.md) · [共享契约与关闭规则](../../../docs/development.md)

**What to build:** 按项目确认的自制课程清单发布 15 个版本化案例，交付原理、可运行代码、样图、习题、教师参考答案和算法绑定。

**Blocked by:** [12 — 发布新版本并重开旧版](12-publish.md)

**Status:** done

- [x] [课程台账及导入说明](../../../backend/mvstudy/domains/cases/course_v1/README.md)逐项链接 15 个 v1 目录；共 75 份实物，无缺件。案例与算法一一绑定。
- [x] 逐课核对师生可见范围，验证重复导入、冲突回滚、v2 发布及 v1 旧地址。

## 验收（2026-12-21）

项目方确认没有可取得的原始实验室课程，改用本项目自编课程与合成样图。实现 `1224465`，前置 12 号已在基线。新增的 6 个算法版本由迁移 0012 登记，仅供绑定，实际执行验收见[30 号](30-course-algorithms.md)。

- PostgreSQL 16 隔离库运行 `python -m alembic upgrade head`、`python -m alembic check` 及 `python -m mvstudy.domains.cases.course_pack --owner u-t01`，新增 15 个案例、75 份 F1 文件。重复导入不新增、不回退；第 15 个编号冲突时整批撤销。
- `python -m pytest -q backend/mvstudy/domains/cases tests/test_cases_catalog.py tests/test_course_pack.py backend/mvstudy/domains/experiments/test_single_run.py` 通过 98 项；迁移往返与域内测试 44 项通过。两条旧迁移分支升级后保留旧材料、绑定和自定义算法，重升后新增算子等待 worker 自检。
- `npm run build --prefix frontend`、`python tools/check_layout.py` 通过。无头 Edge 对正式 Flask 应用实测学生筛选 Canny、查看 4 项并下载样图和代码，文件与课程包一致；教师在 390 像素宽页面查看 HSV 的 5 项。学生猜测答案材料号、文件号均返回 404。

## 历史记录（2026-12-09，以下候选台账和后续安排已被自制课程替代）

2 号交付包 `MVStudy-task02-cases-29-catalog-20261209.zip` 的 `deliverables/` 包含十五个案例的说明、案例登记 CSV 和材料台账 CSV。原包由交付双方留存；本仓库只收工单记录，不发布材料正文或生成脚本。

核对两份 CSV：15 个不同的案例编号，各有一份第 1 版登记；99 条材料记录全部能按案例编号和版本对回登记表。其中 58 条填写了来源链接（台账标记「可直连」53、「文献互证」4、「需申请」1）；其余 41 条为缺件 39、部分 1、待确认 1。15 组习题和答案均缺件。台账预设 84 条课程可见、15 条答案仅教职工可见；目前没有已入库的文件编号，不能据此勾选权限验收。

| 下一步 | 负责人 |
|---|---|
| 逐项选定或替换候选，确认可使用的材料版本、教学使用及分发范围，补齐习题和教师答案。公开链接不能代替授权。 | 课程持有人，与 2 号核对 |
| 对最终清单锁定版本，保留出处及许可凭据，把获准文件经 F1 入库，再从学生和教师账号分别检查入口、文件可见范围和旧链接。 | 2 号 |
| 获准后使用案例登记中的算法、输入、输出和超时建议对接 30 号；当前清单不是十五项可运行算法。 | 2、3 号 |
