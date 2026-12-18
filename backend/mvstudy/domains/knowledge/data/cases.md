# 任务二 · 29 号票：十五项机器视觉课程案例与材料台账

- **票号**：29 — 交付十五项实际课程案例
- **平台定位**：机器视觉智慧学习平台（`README.md` 首行），故案例范围限定机器视觉 / 计算机视觉
- **本文件性质**：交付底稿。含案例技术内容、来源、版本与材料台账；台账只登记公开来源，不含任何授权材料
- **取材原则**：
  1. 只写能追到出处的结论；指标一律为论文或官方页面**原文报告值**，不换算、不合并口径；
  2. 单模型与集成、验证集与测试集、有无词典等口径差异，逐条标注；
  3. 数据/代码不可得的，直接标「缺件」并写责任人，不用「据说」「通常」补空；
  4. 链接均于 2026-12-09 实测；本机不可直连的标「文献互证」，并在第五节逐条列出。
- **生成日期**：2026-12-09　**编写**：2 号成员（`cases` 域）

## 一、与票面要求的对应

| 票面要求 | 本文对应 | 完成度 |
|---|---|---|
| 每项有真实来源 | 每个案例给出论文出处（含表号/图号）+ DOI 或开放获取链接 | 15/15 |
| 每项有版本 | 代码给仓库与末次提交日期、许可；数据给发布年份；教材给在线版时间 | 15/15 |
| 每项有材料台账 | 台账 CSV 逐条登记 kind / visibility / 来源 / 版本 / 状态 / 责任人，共 99 条 | 15/15 |
| 打开入口可定位到各自资料 | 正文「可核查出处」给出定位（章节、表号），台账给出直链 | 15/15 |
| 缺件记录责任人 | 每条缺件标责任方（课程持有人 / 2 号 / 3 号 / 法务） | 15/15 |
| 抽查教师材料与学生显示范围 | 台账 visibility 列按 materials 口径给出；答案与参考实现默认 staff | 见第四节 |

材料状态合计：**99** 条，可直接定位 **58** 条、缺件 **39** 条、部分或待确认 **2** 条。

## 二、十五项总表

| # | 案例 | 类别 | 难度 | 方法族 | 数据 | 许可 | 关键指标（原文报告值） | 讲义/代码/数据/习题 | 缺件责任人 |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 手写数字识别：LeNet-5 与 MNIST | 图像分类 | 入门 | 卷积神经网络（CNN） | MNIST（公开） | 公开可下载，教学常用 | 测试错误率 0.95%（无畸变） | ✅ / ✅ / ✅ / ✗ | 课程持有人 |
| 02 | 大规模图像分类：ResNet 与 ImageNet | 图像分类 | 进阶 | 深层 CNN + 残差连接 | ImageNet ILSVRC2012（需注册） | 非商用，需同意条款 | top-5 4.49%（152 层单模型） | ✅ / ✅ / ✅ / ✗ | 课程持有人 |
| 03 | 视觉 Transformer：ViT 与 ImageNet | 图像分类 | 进阶 | Transformer（自注意力） | ImageNet-1k / 21k（JFT-300M 不公开） | ImageNet 非商用；JFT 不可得 | top-1 88.55%（ViT-H/14） | ✅ / ✅ / ✅ / ✗ | 课程持有人 |
| 04 | 交通标志识别：GTSRB 与多列 CNN | 图像分类 | 进阶 | CNN 集成（MCDNN） | GTSRB（43 类，>5 万张） | 研究用途，官方下载 | 识别率 99.46%（人类 98.84%） | ✗ / ✅ / ✅ / ✗ | 课程持有人 |
| 05 | 实时目标检测：YOLO 与 PASCAL VOC | 目标检测 | 进阶 | 单阶段检测（回归式） | PASCAL VOC 2007+2012（公开） | 研究用途，可自由下载 | 63.4 mAP @ 45 FPS（VOC 2007） | ✅ / ✅ / ✅ / ✗ | 课程持有人 |
| 06 | 实例分割：Mask R-CNN 与 COCO | 图像分割 | 综合 | 两阶段检测 + 掩码分支 | COCO 2017（118k/5k） | CC BY 4.0（图片版权归原主） | mask AP 35.7（R101-FPN） | ◐ / ✅ / ✅ / ✗ | 课程持有人 |
| 07 | 语义分割：FCN 与 PASCAL VOC | 图像分割 | 进阶 | 全卷积网络 + 跳连融合 | PASCAL VOC 2011/2012 | 研究用途，可自由下载 | mIoU 62.2（VOC2012 测试集） | ✅ / ✅ / ✅ / ✗ | 课程持有人 |
| 08 | 医学图像分割：U-Net 与 ISBI 电镜数据 | 图像分割 | 进阶 | 编码器-解码器 + 跳连 | ISBI 2012 EM（30 张训练） | 挑战赛公开，需遵守站点条款 | warping error 0.000353 | ✅ / ✅ / ✅ / ✗ | 课程持有人 |
| 09 | 人脸验证与聚类：FaceNet 与 LFW | 图像识别 | 进阶 | 深度度量学习（triplet loss） | LFW 评测 + 私有训练集 | LFW 学术可用；训练集私有 | LFW 99.63%（6,000 对） | ✗ / ✅ / ✅ / ✗ | 课程持有人 |
| 10 | 场景文字识别：CRNN 与 IIIT-5K | 图像识别 | 综合 | CNN + BiLSTM + CTC | IIIT-5K / SVT / IC03 | 学术使用；部分需申请 | IIIT-5K 78.2%（无词典） | ✗ / ✅ / ✅ / ✗ | 课程持有人 |
| 11 | 人体关键点检测：HRNet 与 COCO | 关键点检测 | 综合 | 高分辨率并行网络 | COCO Keypoints（17 点） | CC BY 4.0（图片版权归原主） | COCO test-dev AP 75.5 | ✗ / ✅ / ✅ / ✗ | 课程持有人 |
| 12 | 光流估计：RAFT 与 Sintel/KITTI | 运动估计 | 综合 | 相关体 + 循环迭代更新 | Sintel / KITTI-15（评测） | 学术使用，需注册 | Sintel final EPE 2.855 | ✗ / ✅ / ✅ / ✗ | 课程持有人 |
| 13 | 图像超分辨率：SRCNN 与 Set5 | 图像增强 | 进阶 | 三层卷积网络 | Set5 / Set14（评测） | 学术使用 | Set5 ×4 PSNR 30.48 dB | ✗ / ✅ / ? / ✗ | 课程持有人 |
| 14 | 工业缺陷检测：PatchCore 与 MVTec AD | 工业视觉 | 进阶 | 预训练特征 + 最近邻（无需训练） | MVTec AD（15 类，5354 张） | CC BY-NC-SA 4.0（非商用） | 图像级 AUROC 99.1% | ✗ / ✅ / ✅ / ✗ | 课程持有人 |
| 15 | 糖网筛查：Inception-v3 与眼底照片 | 医学影像 | 综合 | CNN 分类（迁移学习） | EyePACS / Messidor-2 | 竞赛条款，不可再分发 | AUC 0.991（EyePACS-1） | ✗ / ✗ / ✅ / ✗ | 课程持有人 |

> 覆盖符号：✅ 已具备且可定位｜◐ 部分覆盖（需补专章）｜? 待确认版本｜✗ 缺件。

**课程主线**：分类（01–04）→ 检测（05）→ 分割（06–08）→ 识别（09–10）→ 关键点（11）→ 运动（12）→ 增强（13）→ 工业与医疗落地（14–15）。

## 三、案例正文

> 每条统一七段：应用场景 / 问题背景 / 数据来源 / 所用模型或网络 / 训练与评估方式 / 关键结果指标 / 实际应用价值；
> 其后附可核查出处、许可与可得性、材料台账、缺件责任人、可封装算法。

### 案例 01｜手写数字识别：LeNet-5 与 MNIST

> `mv-01-lenet-mnist` · v1 · 图像分类 · 入门 · 卷积神经网络（CNN）

| 项 | 内容 |
|---|---|
| **应用场景** | 银行票据与邮政分拣。20 世纪 90 年代，支票金额主要靠人工录入，读不懂手写数字是自动化的第一道卡口。LeNet-5 是为这类“单色、小尺寸、字形千变万化”的字符识别设计的，1996 年起被部署到 NCR 的支票处理系统中。 |
| **问题背景** | 同一张图里，笔画的粗细、倾斜、连笔都在变，而像素位置又极敏感——手写体“7”往右移一格，对逐像素分类器就是全新输入。需要一种对平移不敏感、又能共享参数的模型：同一个 3×3 或 5×5 的滤波器扫过整张图，笔画走到哪里都用同一组权重。 |
| **数据来源** | MNIST：60,000 张训练 + 10,000 张测试，28×28 单通道灰度，10 类。由 NIST 的 SD-3（人口普查局员工书写）与 SD-1（高中生书写）混合构成，训练集各取 30,000 张，测试集各取 5,000 张，书写人不重叠；每张图先归一化到 20×20 再居中放进 28×28 视场。 |
| **所用模型或网络** | LeNet-5：2 个卷积层（C1 6@5×5、C3 16@5×5）+ 2 个下采样层（S2、S4）+ 3 个全连接层（C5 120、F6 84、输出 10），约 6 万可训练参数、34 万条连接。激活用缩放双曲正切 f(a)=1.7159·tanh(2a/3)，训练用随机对角 Levenberg-Marquardt 逐参数学习率。 |
| **训练与评估方式** | 在线 SGD（批大小 1）约 20 个 epoch；对照实验分三档：原始数据、仿射/弹性形变增强、以及 3 个 LeNet-4 的 boosting 集成。同一张 10,000 张测试集上并列比较线性分类器、K 近邻、MLP、SVM，错误率不确定度约 0.1%。 |
| **关键结果指标** | LeNet-5 测试错误率 **0.95%**（无畸变）；加畸变增强后 **0.80%**；3 个 LeNet-4 的 boosted 集成 **0.70%**（该论文最好）。同表对照：线性分类器 12.0%、欧氏 K 近邻 5.0%、300 隐单元 MLP 4.7%、9 次多项式 virtual SVM 0.8%。论文强调要连算力一起看：SVM 识别一张约 1,400 万次乘加，LeNet-5 约 40 万次。 |
| **实际应用价值** | 它确立了“局部连接 + 权值共享 + 池化”的现代 CNN 范式，也给出了教学上最有说服力的一条曲线：从 12.0% 到 0.95%，提升不来自换分类器，而来自让网络自己学特征。参数量与错误率的对照，是讲“归纳偏置”最省力的例子。 |

**可核查出处**：LeCun, Bottou, Bengio, Haffner. Gradient-Based Learning Applied to Document Recognition. Proceedings of the IEEE, 86(11):2278–2324, 1998.  
定位：第 III 节与 Fig. 9（错误率对比表）　链接：https://doi.org/10.1109/5.726791

**许可与可得性**：MNIST 公开可下、无注册；论文为 IEEE 付费墙，作者主页与 arXiv 有可读版本。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | LeNet 逐层实现与训练（《动手学深度学习》卷积网络章） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 讲义（`lecture`） | course | 卷积网络：局部连接、权值共享与池化（课程讲义） | Stanford CS231n 课程笔记 | 2026 在线版 | 可直连 |
| 文献（`reference`） | course | LeNet-5 原始论文（错误率对比见 Fig. 9） | Proceedings of the IEEE | 86(11), 1998 | 可直连 |
| 数据（`dataset`） | course | MNIST 手写数字库（60k/10k，28×28） | LeCun 官方 MNIST 页 | 1998 版，文件未变更 | 可直连 |
| 代码（`code`） | course | LeNet-5 教学实现（框架版，非作者原始实现） | Dive into Deep Learning 配套代码 | 随教材版本 | 可直连 |
| 习题（`exercise`） | course | 习题：复现 0.95% 并做 MLP/CNN 参数-错误率对照 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：训练曲线、混淆矩阵与错例分析 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`lenet-mnist-classify`｜输入：单张 28×28 灰度 PNG（或 28×28 手写拍照裁剪后二值图）｜输出：10 类概率向量 + top-1 标签｜timeout：30 s

### 案例 02｜大规模图像分类：ResNet 与 ImageNet

> `mv-02-resnet-imagenet` · v1 · 图像分类 · 进阶 · 深层 CNN + 残差连接

| 项 | 内容 |
|---|---|
| **应用场景** | 通用视觉的骨干网络。分类、检测、分割、检索的预训练权重大多源自 ImageNet 上的 ResNet 家族；工业质检、遥感、医疗影像的迁移学习，第一步往往就是拿它初始化。 |
| **问题背景** | 2015 年前后，“加深网络”撞上退化问题：56 层网络在**训练集**上的误差反而高于 20 层，说明不是过拟合，而是优化困难。若深层网络至少能学到恒等映射，多出来的层不该让结果变差——残差学习就是把“学 H(x)”改成“学 F(x)=H(x)−x”，让恒等映射变成把权重压到 0 这么简单的事。 |
| **数据来源** | ImageNet ILSVRC2012 分类子集：1,000 类，约 128 万张训练图、5 万张验证图，测试集标签由服务器保管。图片来自网络，尺寸与长宽比不一，训练时随机裁 224×224。 |
| **所用模型或网络** | ResNet：残差块 + 恒等捷径（shortcut）。34 层用两层 3×3 的 basic block；50/101/152 层用 1×1→3×3→1×1 的 bottleneck。152 层约 113 亿 FLOPs，反而低于 VGG-16 的 153 亿。 |
| **训练与评估方式** | SGD + 动量 0.9，批大小 256，学习率从 0.1 起按验证误差降 10 倍，权重衰减 1e-4，BN 后不用 dropout；测试用 10-crop 平均。核心对照是“plain 网络 vs 残差网络”，同深度、同参数量，只差捷径。 |
| **关键结果指标** | 单模型 top-5 错误率：ResNet-50 **5.25%**、ResNet-152 **4.49%**（验证集）；6 个不同深度模型集成后，ImageNet 测试集 top-5 **3.57%**，获 ILSVRC 2015 分类第一。同表对照 VGG-16 单模型 8.8% 量级。 |
| **实际应用价值** | 残差连接是过去十年被引用最多的结构改动之一，它把“能不能训到很深”变成工程问题而非理论问题。教学上它还有一个好处：同一份代码只要改深度就能复现退化现象，学生能亲眼看到“加深反而更差”，再看到捷径如何修好它。 |

**可核查出处**：He, Zhang, Ren, Sun. Deep Residual Learning for Image Recognition. CVPR 2016, pp. 770–778.  
定位：Table 3（残差 vs plain）、Table 4（单模型）、Table 5（集成）　链接：https://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html

**许可与可得性**：数据需注册并同意 ImageNet 非商用条款；官方 Caffe 定义与训练曲线公开，PyTorch/torchvision 提供等价实现与预训练权重。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | 残差网络：退化问题与恒等捷径（教材章） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 讲义（`lecture`） | course | 迁移学习：预训练特征的复用与微调 | Stanford CS231n 课程笔记 | 2026 在线版 | 可直连 |
| 文献（`reference`） | course | ResNet 原始论文（CVPR 2016 开放获取版） | CVF Open Access | CVPR 2016 | 可直连 |
| 代码（`code`） | course | 作者官方 Caffe 网络定义与训练曲线（非 PyTorch） | KaimingHe/deep-residual-networks | master，末次提交 2017-10-28 | 可直连 |
| 数据（`dataset`） | course | ImageNet ILSVRC2012（1,000 类，约 128 万训练图） | ImageNet 官方站 | ILSVRC2012 固定划分 | 文献互证 |
| 习题（`exercise`） | course | 习题：同深度 plain/残差对照，复现退化现象 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：训练/验证误差曲线与 FLOPs 对照表 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`resnet50-classify`｜输入：单张 RGB 图像（JPEG/PNG，任意尺寸，服务端缩放到 224×224）｜输出：top-5 类别标签与概率｜timeout：60 s

### 案例 03｜视觉 Transformer：ViT 与 ImageNet

> `mv-03-vit-imagenet` · v1 · 图像分类 · 进阶 · Transformer（自注意力）

| 项 | 内容 |
|---|---|
| **应用场景** | 把图像当成词序列处理，是今天多模态模型（图文对齐、视觉问答、文档理解）的默认主干。理解 ViT，等于理解“为什么视觉也开始走大模型路线”。 |
| **问题背景** | 卷积的局部性与平移等变性是人为塞进去的先验。ViT 的问题是：去掉这些先验、只留一个标准 Transformer，还能不能在图像上工作？答案是“能，但要数据管够”——在 ImageNet-1k 上从头训，ViT 打不过同算力的 ResNet；数据涨到 3 亿张，排名才反转。 |
| **数据来源** | 三档预训练集：ImageNet-1k（约 130 万张）、ImageNet-21k（约 1,400 万张）、JFT-300M（约 3.03 亿张、1.8 万类，Google 内部数据，**不公开**）。评测在 ImageNet 验证集、CIFAR-100、VTAB（19 任务）上做迁移。 |
| **所用模型或网络** | ViT：把图像切成 16×16（或 14×14）的 patch，线性投影成 token 序列，加位置编码与 [CLS] token，送入标准 Transformer 编码器（ViT-B 12 层、ViT-L 24 层、ViT-H 32 层），[CLS] 输出接分类头。 |
| **训练与评估方式** | 先在 JFT-300M 上监督预训练（Adam，批大小 4096），再在 ImageNet 上微调，微调分辨率提高到 384×384；分类头在微调时换掉。作者用“同算力下 ResNet vs ViT”的 scaling 曲线论证数据规模是关键变量。 |
| **关键结果指标** | ImageNet top-1：ViT-H/14 **88.55%**（JFT-300M 预训练）、ViT-L/16 **87.76%**；作为对照，同期 BiT-L（ResNet152×4）87.54%、Noisy Student EfficientNet-L2 88.4%。预训练成本 ViT-H/14 约 2,500 TPUv3-core-days，BiT-L 约 9,900。反例同样重要：仅用 ImageNet-1k 从头训，ViT-B/16 为 **77.91%**，低于同算力 ResNet。 |
| **实际应用价值** | 它把“架构先验”与“数据规模”的取舍摊开来讲，是课堂上讲归纳偏置最好的对照实验。同时它也诚实地暴露一个工程事实：论文的旗舰数字依赖私有数据集，外部只能复现 ImageNet-21k 一档。 |

**可核查出处**：Dosovitskiy, Beyer, Kolesnikov, et al. An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale. ICLR 2021.  
定位：Table 2（与 BiT/Noisy Student 对比）、Figure 5（数据规模曲线）　链接：https://arxiv.org/abs/2010.11929

**许可与可得性**：ImageNet 需注册非商用；JFT-300M 不对外，官方权重只有 ImageNet-21k/1k 预训练版（Apache-2.0）。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | 视觉 Transformer：patch 化与位置编码（教材章） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 文献（`reference`） | course | ViT 原始论文（含数据规模消融） | arXiv / ICLR 2021 | arXiv:2010.11929v2 | 可直连 |
| 代码（`code`） | course | 作者官方 JAX/Flax 实现与 ImageNet-21k 权重 | google-research/vision_transformer | main，末次提交 2026-10-01 | 可直连 |
| 数据（`dataset`） | course | ImageNet-1k / 21k（JFT-300M 不可得，需标注） | ImageNet 官方站 | ILSVRC2012 / 21k 版本 | 文献互证 |
| 习题（`exercise`） | course | 习题：同算力下 ResNet 与 ViT 的小数据对照 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：89% 与 78% 两档结果的解释要点 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`vit-b16-classify`｜输入：单张 RGB 图像（缩放到 224×224）｜输出：top-5 ImageNet 类别与概率｜timeout：90 s

### 案例 04｜交通标志识别：GTSRB 与多列 CNN

> `mv-04-gtsrb-sign` · v1 · 图像分类 · 进阶 · CNN 集成（MCDNN）

| 项 | 内容 |
|---|---|
| **应用场景** | 辅助驾驶与道路巡检。车载摄像头在逆光、雨雾、树影、遮挡下识别限速、禁行、警告标志，是机器视觉最典型的“受控类别 + 非受控成像”问题。 |
| **问题背景** | 同一块标志在 10 米与 50 米处只有几十个像素，颜色被白平衡改掉，边缘被运动模糊糊掉；43 个类别还严重不均衡（限速 30 的样本远多于危险路段标志）。这类问题的手工特征（颜色阈值 + 形状检测）在阴天就会崩，需要能同时吃颜色与形状的模型。 |
| **数据来源** | GTSRB：43 类、50,000 张以上实拍图（训练 39,209 张 / 测试 12,630 张），PPM 格式，尺寸 15×15 至 250×250 不等，每张含至少 5 像素边框，标注给出边界框与类别。每个物理标志在数据集中只出现一次，按轨迹（track）成组，同一轨迹内是同一个标志的连续 30 帧。 |
| **所用模型或网络** | 多列深度神经网络（MCDNN）：每列是卷积 + 最大池化交替的 DNN，25 个网络分 5 组、每组用不同的预处理（灰度化、均值差、直方图均衡等），输出取平均。相比单列，集成把识别率从 98.52% 提到 99.46%。 |
| **训练与评估方式** | 只用原始像素，不用手工特征；训练集做平移、缩放、旋转增强，验证集只用未变形原图；验证误差降到 0 即停（通常 15–30 个 epoch），4 块 GTX 580 上训练。 |
| **关键结果指标** | 最终榜单：IDSIA 的 MCDNN **99.46%**，人类平均 **98.84%**（最佳个人 99.22%），第二名 Sermanet 多尺度 CNN 98.31%，CAOR 随机森林 96.14%。这是少数“机器超过人类平均”的公开基准之一，但差距只有 0.6 个百分点。 |
| **实际应用价值** | 它同时提供了三样教学素材：一个真实的不均衡小目标分类集、一条“集成比调单模型更划算”的经验、以及一个必须讲的结论——超过人类平均水平不等于超过最好的人类个体，工程上要按场景定阈值。 |

**可核查出处**：Stallkamp, Schlipsing, Salmen, Igel. Man vs. computer: Benchmarking machine learning algorithms for traffic sign recognition. Neural Networks, 25(5):323–332, 2012.  
定位：第 4 节与最终竞赛结果表；配套 IJCNN 2011 论文 pp. 1453–1460　链接：https://doi.org/10.1016/j.neunet.2012.02.016

**许可与可得性**：数据集公开下载（2019 年起改由外部托管，提交系统已停用）；官方只提供 MATLAB 样例与 Python 读取脚本，无官方训练代码。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | GTSRB 官方说明：43 类、划分、标注格式与最终榜单 | German Traffic Sign Benchmarks（INI, Ruhr-Universität Bochum） | 2026-08 同步版（原 benchmark.ini.rub.de 已并入） | 可直连 |
| 数据（`dataset`） | course | GTSRB 数据（>5 万张 PPM，43 类） | 官方下载（sid.erda.dk 归档） | 2011 竞赛版 | 可直连 |
| 代码（`code`） | course | 官方 Python 读取/预处理脚本（不含训练） | GermanTrafficSignBenchmarks/GTSRB_Python_code | 2026-08 提交 | 可直连 |
| 讲义（`lecture`） | course | 讲义：颜色/形状先验与 CNN 的对比（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：类别不均衡下的重采样与阈值选择 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：混淆矩阵与易混类别（限速 30/50 等） | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`gtsrb-classify`｜输入：单张含单个标志的 RGB 图像（裁剪后 32×32 或 48×48）｜输出：43 类标签 + 置信度｜timeout：20 s

### 案例 05｜实时目标检测：YOLO 与 PASCAL VOC

> `mv-05-yolo-voc` · v1 · 目标检测 · 进阶 · 单阶段检测（回归式）

| 项 | 内容 |
|---|---|
| **应用场景** | 产线抓取、无人机巡检、路口监控都需要“一张图里有什么、在哪、多快给出”。YOLO 把检测从“候选框 + 分类器 + 后处理”的多段流水线，压成一次前向回归。 |
| **问题背景** | 两阶段检测器（R-CNN 系）要先产生约 2,000 个候选区域，再逐个分类与回归，精度高但慢（Fast R-CNN 约 0.5 FPS）。检测能否像分类一样，看成“输入图像、输出张量”的一次映射？代价是精度会掉，收益是能实时。 |
| **数据来源** | PASCAL VOC 2007（9,963 张图、24,640 个目标、20 类）+ VOC 2012 训练集；VOC 标注为每张图的边界框与类别，没有实例掩码。评测用 mAP@0.5。 |
| **所用模型或网络** | YOLOv1：输入 448×448，24 个卷积层 + 2 个全连接层，输出 7×7×(2×5+20) 的张量；每个网格预测 2 个框（x, y, w, h, confidence）与 20 类条件概率，类别置信度 = 条件概率 × 框置信度，最后 NMS 去重。 |
| **训练与评估方式** | 在 VOC 2007+2012 上训练约 135 个 epoch，批大小 64，动量 0.9，权重衰减 0.0005，dropout 0.5，配合缩放/平移/HSV 抖动；损失为坐标、置信度、类别三项加权平方和。 |
| **关键结果指标** | VOC 2007：YOLO **63.4 mAP、45 FPS**（Titan X，无批处理）；Fast YOLO **52.7 mAP、155 FPS**。同表对照 Fast R-CNN 70.0 mAP / 0.5 FPS、Faster R-CNN(VGG-16) 73.2 mAP / 7 FPS。误差分析：YOLO 的背景误报占其 top 检测的 **4.75%**，Fast R-CNN 为 **13.6%**；YOLO 的主要问题是定位误差（19.0%）。VOC 2012 测试集 57.9 mAP，小目标明显落后。 |
| **实际应用价值** | 它是“速度-精度权衡”最好的教学样本：精度不如两阶段，但把检测从离线搬到在线。学生可以亲手验证两个结论——网格越粗，密集小目标越容易漏；用 YOLO 给 Fast R-CNN 重打分，反而能把 mAP 从 71.8 提到 75.0，说明两类模型的错误是互补的。 |

**可核查出处**：Redmon, Divvala, Girshick, Farhadi. You Only Look Once: Unified, Real-Time Object Detection. CVPR 2016, pp. 779–788.  
定位：Table 1（VOC 2007 速度/精度）、Figure 4（误差分解）　链接：https://openaccess.thecvf.com/content_cvpr_2016/html/Redmon_You_Only_Look_CVPR_2016_paper.html

**许可与可得性**：VOC 数据公开可下；YOLOv1 官方实现为 Darknet（C 语言，许可未标准化声明），工程实践多用 Ultralytics YOLOv5（AGPL-3.0，商用需注意）。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | 单阶段检测：锚框、网格与损失设计（教材章） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 讲义（`lecture`） | course | YOLO 系列工程文档（数据格式、训练与导出） | Ultralytics 官方文档 | 2026 在线版 | 可直连 |
| 文献（`reference`） | course | YOLOv1 原始论文（CVPR 2016 开放获取版） | CVF Open Access | CVPR 2016 | 可直连 |
| 代码（`code`） | course | 作者官方 Darknet 实现（YOLOv1/v2 原始代码） | pjreddie/darknet | master，末次提交 2024-05-03 | 可直连 |
| 数据（`dataset`） | course | PASCAL VOC 2007/2012（20 类，含标注） | Oxford VGG 官方站 | VOC2012 发布版 | 可直连 |
| 习题（`exercise`） | course | 习题：网格尺寸对密集小目标召回的影响 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：mAP-速度曲线与误差分解复现 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`yolo-voc-detect`｜输入：单张 RGB 图像（448×448）｜输出：检测框列表（类别、置信度、xywh）｜timeout：30 s

### 案例 06｜实例分割：Mask R-CNN 与 COCO

> `mv-06-maskrcnn-coco` · v1 · 图像分割 · 综合 · 两阶段检测 + 掩码分支

| 项 | 内容 |
|---|---|
| **应用场景** | 需要“数清楚、分得开”的场景：细胞计数、货架盘点、零件堆叠抓取、遥感建筑提取。语义分割只给类别，实例分割还要给每个个体一个独立掩码。 |
| **问题背景** | Faster R-CNN 的 RoIPool 在量化坐标时会把特征图上的框对齐到整数格，几个像素的偏移在分类上无所谓，在像素级掩码上就是错位。Mask R-CNN 的核心问题不是“再加一个分支”，而是“让特征与输入像素严格对齐”。 |
| **数据来源** | COCO 2017：约 118,000 张训练图、5,000 张验证图、80 类，标注含边界框、实例掩码与 17 个人体关键点；平均每张图 7 个实例，大量小目标与遮挡。 |
| **所用模型或网络** | Mask R-CNN = Faster R-CNN + 并行的 mask 分支（每个 RoI 输出 K 个 C×C 的二值掩码，只对真实类别那一路算损失）+ RoIAlign（双线性插值取特征，不做量化）。骨干可用 ResNet-50/101 + FPN，或 ResNeXt。 |
| **训练与评估方式** | 多任务损失 L = L_cls + L_box + L_mask，端到端训练；推理时 mask 分支与分类、回归并行，额外开销很小（约 5 FPS 含分割）。同一框架换输出维度即可做关键点检测。 |
| **关键结果指标** | COCO test-dev 实例分割 **mask AP 35.7**（ResNet-101-FPN，5 FPS），超过当年 COCO 2016 冠军 FCIS+++；同一框架做人体关键点 **AP 63.1**（ResNet-50-FPN）。消融：RoIAlign 比 RoIPool 带来约 +1.1 AP（框），多任务训练 +0.9 AP，换 ResNeXt-101 +1.6 AP。 |
| **实际应用价值** | 它示范了“一个框架、三种输出”（框、掩码、关键点），也示范了“一个对齐细节值 1 个点”这种工程真相。教学上适合讲清 RoI 系列算子，以及为什么实例分割的评测要用 AP@[.5:.95] 而不是单一 IoU 阈值。 |

**可核查出处**：He, Gkioxari, Dollár, Girshick. Mask R-CNN. ICCV 2017, pp. 2961–2969.  
定位：Table 1（实例分割）、Table 2（消融）、Table 4（关键点）　链接：https://openaccess.thecvf.com/content_iccv_2017/html/He_Mask_R-CNN_ICCV_2017_paper.html

**许可与可得性**：COCO 图片可下载（各图版权归原作者，须遵守 Flickr 原许可）；Detectron2 提供 Apache-2.0 的完整实现与预训练权重。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | 区域卷积网络家族：R-CNN → Fast/Faster R-CNN（教材章） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 讲义（`lecture`） | course | Mask R-CNN 专章（RoIAlign 与掩码分支） | 待课程持有人编写 | — | 部分 |
| 文献（`reference`） | course | Mask R-CNN 原始论文（ICCV 2017 开放获取版） | CVF Open Access | ICCV 2017 | 可直连 |
| 代码（`code`） | course | Detectron2：Mask R-CNN 参考实现与预训练权重 | facebookresearch/detectron2 | main，末次提交 2026-12-08 | 可直连 |
| 数据（`dataset`） | course | COCO 2017（118k 训练 / 5k 验证，80 类） | COCO 官方站 | 2017 版 | 可直连 |
| 习题（`exercise`） | course | 习题：RoIPool 与 RoIAlign 的掩码错位对比 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：AP@[.5:.95] 计算过程与错例 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`maskrcnn-coco-segment`｜输入：单张 RGB 图像（短边缩放到 800）｜输出：实例列表（类别、框、掩码 RLE/PNG）｜timeout：120 s

### 案例 07｜语义分割：FCN 与 PASCAL VOC

> `mv-07-fcn-voc` · v1 · 图像分割 · 进阶 · 全卷积网络 + 跳连融合

| 项 | 内容 |
|---|---|
| **应用场景** | 把分类网络改造成“逐像素分类器”，是自动驾驶可行驶区域、遥感地物提取、医学器官勾画共同的地基。今天所有分割模型（U-Net、DeepLab、SegFormer）都站在它上面。 |
| **问题背景** | 分类网络末端是全连接层，输出一个标签；分割要的是每个像素一个标签。而且语义与位置天然矛盾：深层特征语义强但分辨率低，浅层位置准但语义弱。FCN 要解决的是“怎么在同一个网络里既要语义又要位置”。 |
| **数据来源** | PASCAL VOC 2011/2012 分割子集（20 类 + 背景）；论文还用了 NYUDv2（RGB-D 室内）与 SIFT Flow（几何+语义）做跨任务验证。VOC 分割标注为逐像素类别图，边界处存在标注歧义。 |
| **所用模型或网络** | FCN：把 VGG-16 的全连接层换成 1×1 卷积，得到 coarse 的类别图，再用反卷积上采样；FCN-16s 融合 pool4、FCN-8s 再融合 pool3，用跳连把浅层定位信息接回来。 |
| **训练与评估方式** | 整图前向 + 逐像素 softmax 损失，端到端训练（不做 patch 采样，论文证明整图训练更快且效果不差）；用 ImageNet 预训练权重初始化，反卷积层学习率单独设置。 |
| **关键结果指标** | 测试集 mIoU：FCN-8s 在 VOC 2011 为 **62.7**、VOC 2012 为 **62.2**；此前最好的 SDS 为 52.6 / 51.6，相对提升约 20%。推理 **175 ms/张**，SDS 约 50 s，整体快 **286 倍**。跳连消融（VOC2011 验证子集）：FCN-32s 59.4 → FCN-16s 62.4 → FCN-8s 62.7。 |
| **实际应用价值** | 它把“分割”从多阶段系统工程变成一次前向，顺带给出了一个可复用的设计套路：先降采样拿语义，再逐级上采样 + 跳连找回位置。速度提升 286 倍的对照，也是讲“系统形态变化比单点精度更重要”的好例子。 |

**可核查出处**：Long, Shelhamer, Darrell. Fully Convolutional Networks for Semantic Segmentation. CVPR 2015, pp. 3431–3440.  
定位：Table 2（跳连消融）、Table 3（VOC 测试集）　链接：https://openaccess.thecvf.com/content_cvpr_2015/html/Long_Fully_Convolutional_Networks_2015_CVPR_paper.html

**许可与可得性**：VOC 公开；作者提供了 Caffe 模型定义与 prototxt，但仓库未声明标准开源许可，教学复用需注明来源。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | 语义分割与转置卷积（教材章） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 讲义（`lecture`） | course | 语义分割数据集与评测（mIoU 定义） | Dive into Deep Learning（中文版） | 2026-12 在线版 | 可直连 |
| 文献（`reference`） | course | FCN 原始论文（CVPR 2015 开放获取版） | CVF Open Access | CVPR 2015 | 可直连 |
| 代码（`code`） | course | 作者官方 Caffe 模型定义与训练脚本 | shelhamer/fcn.berkeleyvision.org | master，末次提交 2021-09-27 | 可直连 |
| 数据（`dataset`） | course | PASCAL VOC 2012（含分割标注） | Oxford VGG 官方站 | VOC2012 发布版 | 可直连 |
| 习题（`exercise`） | course | 习题：跳连层数对边界 mIoU 的影响 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：59.4/62.4/62.7 三档复现记录 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`fcn-voc-segment`｜输入：单张 RGB 图像（任意尺寸）｜输出：逐像素类别图（PNG 调色板）｜timeout：60 s

### 案例 08｜医学图像分割：U-Net 与 ISBI 电镜数据

> `mv-08-unet-isbi` · v1 · 图像分割 · 进阶 · 编码器-解码器 + 跳连

| 项 | 内容 |
|---|---|
| **应用场景** | 把电子显微镜下的细胞膜从噪声里勾出来，是神经科学重建连接组的必经步骤；同样的结构后来被用到 CT 肺结节、MRI 肿瘤、遥感水体提取上，成为医学影像分割的默认骨架。 |
| **问题背景** | 医学数据标注极贵，ISBI 2012 只给 30 张 512×512 的训练图，却要在整段切片上分割；组织形变又是最常见的变化。所以问题不是“模型够不够大”，而是“怎样用几十张图训练出不靠后处理就能用的分割器”。 |
| **数据来源** | ISBI 2012 EM 分割挑战赛：30 张 512×512 的果蝇一龄幼虫腹神经索连续切片透射电镜图，逐像素标注为细胞/细胞膜；测试图公开但标签不公开，参赛者提交膜概率图，由组织方在 10 个阈值下二值化后评分。 |
| **所用模型或网络** | U-Net：收缩路径 4 次下采样（每次 2 个 3×3 卷积 + ReLU + 2×2 最大池化，通道 64→512），扩张路径 4 次上采样并与同层特征拼接（concat），最后 1×1 卷积输出 2 类；共约 23 个卷积层。 |
| **训练与评估方式** | 用弹性形变做数据增广（在 3×3 粗网格上采高斯位移再双三次插值），收缩末端加 dropout 作隐式增广；SGD + 动量 0.99，用重叠平铺策略分割任意大图；预测时对输入的 7 个旋转版本取平均。 |
| **关键结果指标** | ISBI EM 挑战赛（2015-03-06 榜单，按 warping error 排序）：U-Net **warping 0.000353、Rand 0.0382、pixel 0.0611**，排名第一；人类标注者 0.000005 / 0.0021 / 0.0010；Ciresan 滑动窗 CNN 0.000420 / 0.0504 / 0.0613。ISBI 细胞追踪挑战赛：PhC-U373 平均 IoU **92.03%**（第二名 83%），DIC-HeLa **77.56%**（第二名 46%）。 |
| **实际应用价值** | 它证明“小数据 + 强增广 + 合适的结构”能打赢当时的大模型流水线，而且不需要任何后处理——对比方法里有人提交了 78 个不同解再挑最好的。这也是讲“数据增广不是凑数，而是把领域先验写进训练”的最好案例。 |

**可核查出处**：Ronneberger, Fischer, Brox. U-Net: Convolutional Networks for Biomedical Image Segmentation. MICCAI 2015, pp. 234–241.  
定位：Table 1（EM 挑战赛）、Table 2（细胞追踪）　链接：https://doi.org/10.1007/978-3-319-24574-4_28

**许可与可得性**：ISBI 2012 数据经挑战赛页面公开；作者放出 Caffe 版与权重，另有大量 PyTorch/Keras 复现。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 讲义（`lecture`） | course | ISBI 2012 EM 分割挑战赛说明（数据、指标、提交格式） | ImageJ / Fiji 事件页 | 2012 起长期在线 | 可直连 |
| 文献（`reference`） | course | U-Net 原始论文（MICCAI 2015） | Springer（MICCAI 论文集） | LNCS 9351 | 可直连 |
| 代码（`code`） | course | 作者官方 Caffe 实现与预训练权重 | University of Freiburg（Ronneberger 主页） | 2015 版 | 可直连 |
| 代码（`code`） | course | Keras 复现（含数据与训练脚本，便于课堂演示） | zhixuhao/unet | master，末次提交 2026-03-27 | 可直连 |
| 数据（`dataset`） | course | ISBI 2012 EM 训练集（30 张 512×512） | 挑战赛官方页 | 2012 版 | 可直连 |
| 习题（`exercise`） | course | 习题：有/无弹性形变增广的 Dice 对比 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：三个指标的读法与常见误读 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`unet-em-segment`｜输入：单张 512×512 灰度 EM 图｜输出：细胞膜概率图（PNG，0–255）｜timeout：60 s

### 案例 09｜人脸验证与聚类：FaceNet 与 LFW

> `mv-09-facenet-lfw` · v1 · 图像识别 · 进阶 · 深度度量学习（triplet loss）

| 项 | 内容 |
|---|---|
| **应用场景** | 门禁、相册聚类、证件照比对。这类任务的输出不是“这是谁”，而是“这两张是不是同一个人”——一个距离阈值问题，而不是分类问题。 |
| **问题背景** | 把人脸当分类问题训练，类别数一变（来了一位新员工）就得重训。度量学习换个思路：把每张脸映射到一个 128 维向量，让同一个人的距离小、不同人的距离大，之后用最近邻或阈值就能做验证、识别、聚类三件事。 |
| **数据来源** | 评测用 LFW：13,233 张网络抓取的人脸、5,749 人，标准协议是 6,000 对“同人/异人”各半，分 10 折交叉验证阈值。训练集是私有的 1 亿–2 亿张人脸、约 800 万身份，**外部无法获取**。 |
| **所用模型或网络** | FaceNet：Inception 风格的深卷积网络（NN1/NN2/NN3 三种容量），输出做 L2 归一化的 128 维嵌入；损失为 triplet loss，‖f(a)−f(p)‖² + α < ‖f(a)−f(n)‖²，margin α=0.2。 |
| **训练与评估方式** | 在线三元组挖掘：在一个约 1,800 样本的大 batch 内挑“最难的正例 + 半难的负例”，避免三元组组合爆炸；SGD 训练，输入 96×96 到 160×160 的人脸缩略图，只做缩放与平移对齐，不做 3D 对齐。 |
| **关键结果指标** | LFW **99.63% ± 0.09%**（6,000 对里错 22 对：9 对异人误判为同人、13 对同人误判为异人；作者指出其中 5 对是 LFW 自身标错）；YouTube Faces DB **95.12% ± 0.39%**。论文称相对此前最好结果错误率下降约 30%（对照 DeepFace 97.35%、DeepID2+ 99.47%）。嵌入仅 128 维，可量化成 128 字节/张。 |
| **实际应用价值** | 它把“识别”拆成“表示 + 距离”两步，是今天人脸、行人重识别、图像检索的共同范式。教学价值还在于两条必须讲的边界：一是标注噪声真实存在（22 个错例里 5 个是数据集错），二是训练数据涉及肖像与合规，课程不能直接分发。 |

**可核查出处**：Schroff, Kalenichenko, Philbin. FaceNet: A Unified Embedding for Face Recognition and Clustering. CVPR 2015, pp. 815–823.  
定位：Abstract 与第 4.1 节（LFW/YTF 结果）　链接：https://arxiv.org/abs/1503.03832

**许可与可得性**：LFW 学术免费、需遵守站点条款；训练集为 Google 私有，官方未开源代码，社区复现（davidsandberg/facenet）用 CASIA-WebFace 等替代数据，指标不可直接对标。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | FaceNet 原始论文（含 LFW/YTF 结果与三元组挖掘） | arXiv / CVPR 2015 | arXiv:1503.03832v3 | 可直连 |
| 数据（`dataset`） | course | LFW：13,233 张 / 5,749 人 / 6,000 对评测协议 | UMass Amherst 官方页 | 2007 版 | 文献互证 |
| 代码（`code`） | course | 社区复现（Keras/TF，含预训练模型；非官方） | davidsandberg/facenet | master，末次提交 2023-07-24 | 可直连 |
| 讲义（`lecture`） | course | 讲义：度量学习与三元组损失（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：阈值-误接受率/误拒绝率曲线与业务取舍 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：22 个错例的分类与标注噪声讨论 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`facenet-verify`｜输入：两张人脸裁剪图（160×160）｜输出：是否同人（布尔）+ 128 维嵌入的欧氏距离｜timeout：30 s

### 案例 10｜场景文字识别：CRNN 与 IIIT-5K

> `mv-10-crnn-ocr` · v1 · 图像识别 · 综合 · CNN + BiLSTM + CTC

| 项 | 内容 |
|---|---|
| **应用场景** | 工业读码、票据识别、路牌与门牌识别。与印刷体 OCR 不同，场景文字的字体、透视、光照、背景都不可控，而且长度不定、没有词典约束。 |
| **问题背景** | 文字识别是序列问题：输出长度随图像宽度变化，字符之间没有显式分隔。传统做法要先做字符切分，切错就全错；而中文、连笔、粘连场景下切分本身极难。能否不切分，直接“图进、串出”？ |
| **数据来源** | 训练用合成数据（SynthText 等，约 800 万张带词级标注的合成词图）；评测用 IIIT-5K（3,000 张网络词图）、SVT（街景）、IC03/IC13（裁剪词图）。评测分无词典、50k 词典、全文词典三种口径。 |
| **所用模型或网络** | CRNN：7 层卷积（VGG 式）提取 1×W/4×512 的特征序列 → 双向 LSTM（2×256）建模上下文 → 逐帧 softmax + CTC 解码。全网络可端到端训练，无需字符级标注。 |
| **训练与评估方式** | 用词级标签训练（不需要每个字符的位置），CTC 损失自动对齐；输入统一缩放到高 32、宽按比例（至少 100）；SGD/AdaDelta 训练，约 50 小时收敛；推理每样本约 0.16 s（IC03，无词典）。 |
| **关键结果指标** | 识别准确率：**IIIT-5K 78.2%**（无词典）、**SVT 80.8%**（无词典）、**IC03 86.7%**（无词典）；有词典时更高（IIIT-5K 50k 词典 83.3%、全文词典 86.0%）。 |
| **实际应用价值** | CTC 是“不定长序列 + 无对齐标注”的通用解法，语音、手写、车牌都用同一套思路。教学上它还能讲清一个易错点：**词典约束会把指标抬高好几个点**，跨论文比较必须先对齐口径。 |

**可核查出处**：Shi, Bai, Yao. An End-to-End Trainable Neural Network for Image-based Sequence Recognition and Its Application to Scene Text Recognition. IEEE TPAMI, 39(11):2298–2304, 2017.  
定位：Table 2（四个数据集的识别准确率，按词典口径分列）　链接：https://arxiv.org/abs/1507.05717

**许可与可得性**：SynthText/MJSynth 可下（Oxford VGG）；IIIT-5K 需向 IIIT 申请；官方 Torch 实现已归档但可读。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | CRNN 原始论文（TPAMI 版，含词典口径对照表） | arXiv / IEEE TPAMI | arXiv:1507.05717v1 | 可直连 |
| 代码（`code`） | course | 作者官方 Torch 实现（含训练与评测脚本） | bgshih/crnn | master，末次提交 2019-03-04 | 可直连 |
| 数据（`dataset`） | course | SynthText 合成训练集（约 800 万词，词级标注） | Oxford VGG 官方站 | 2014 版 | 可直连 |
| 数据（`dataset`） | course | IIIT-5K 评测集（3,000 张词图） | IIIT Hyderabad CVIT | 2013 版 | 文献互证 |
| 讲义（`lecture`） | course | 讲义：CTC 对齐与不定长序列解码（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：有/无词典两种口径的指标差异 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：易混字符（0/O、1/l）与后处理策略 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`crnn-ocr`｜输入：单张文字行裁剪图（高 32，宽可变）｜输出：识别字符串 + 逐帧置信度｜timeout：20 s

### 案例 11｜人体关键点检测：HRNet 与 COCO

> `mv-11-hrnet-pose` · v1 · 关键点检测 · 综合 · 高分辨率并行网络

| 项 | 内容 |
|---|---|
| **应用场景** | 动作捕捉、健身姿态纠正、作业姿势风险评估、人机协作安全。关键点比框更精细：手肘偏 5 个像素，动作判定就可能翻面。 |
| **问题背景** | 主流做法是“先降采样提语义，再上采样回分辨率”，但下采样过程中的位置信息一旦丢掉就补不回来。关键点恰恰对位置最敏感。HRNet 的出发点是：能不能从头到尾都保留一条高分辨率通路，而不是靠事后恢复？ |
| **数据来源** | COCO Keypoints：约 15 万张人体图、17 个关键点（鼻、眼、耳、肩、肘、腕、髋、膝、踝），标注含可见性标记；MPII 人体姿态集：约 2.5 万张、16 个关键点，评测用 PCKh@0.5。 |
| **所用模型或网络** | HRNet：从一条高分辨率支路开始，逐阶段并行加入 1/2、1/4、1/8 分辨率支路，阶段间用交换单元（exchange unit）反复做多尺度融合；输出端把多分辨率特征上采样拼接到最高分辨率，回归 17 张热力图。 |
| **训练与评估方式** | 在 COCO train2017 上从头训练（或 ImageNet 预训练骨干），输入 256×192 或 384×288，Adam 优化，用高斯热力图 + MSE 监督，推理取热力图最大值位置（可加 quarter-offset 修正）。 |
| **关键结果指标** | COCO test-dev **AP 75.5**（HRNet-W48，384×288 输入）；COCO val **76.3 AP**；MPII 验证集 **92.3 PCKh@0.5**（HRNet-W32，28.5M 参数）。加 AI Challenger 额外数据后 COCO 达 77.0 AP。与同输入尺寸的 SimpleBaseline 相比，W32 高 3.0 AP，参数量与 FLOPs 相当；对 ResNet-152 版则高 1.4 AP，而后者参数与 FLOPs 约翻倍。 |
| **实际应用价值** | 它用“保持高分辨率”这一条结构主张，换来小目标与遮挡场景的稳定提升，也让 HRNet 成为分割、检测常用的骨干。教学上适合讲“特征分辨率”这条主线：不是所有任务都能靠后处理补回丢失的空间细节。 |

**可核查出处**：Sun, Xiao, Liu, Wang. Deep High-Resolution Representation Learning for Human Pose Estimation. CVPR 2019, pp. 5693–5703.  
定位：Table 1（COCO 验证集）、Table 2（test-dev）、Table 3（MPII）　链接：https://arxiv.org/abs/1902.09212

**许可与可得性**：COCO 图片可下（版权归原主）；官方 PyTorch 实现与预训练权重 MIT 许可。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | HRNet 原始论文（COCO/MPII 结果与结构消融） | arXiv / CVPR 2019 | arXiv:1902.09212v1 | 可直连 |
| 代码（`code`） | course | 作者官方 PyTorch 实现与 COCO/MPII 预训练权重 | leoxiaobin/deep-high-resolution-net.pytorch | master，末次提交 2024-08-30 | 可直连 |
| 数据（`dataset`） | course | COCO Keypoints 2017（17 关键点标注） | COCO 官方站 | 2017 版 | 可直连 |
| 讲义（`lecture`） | course | 讲义：热力图监督与多尺度融合（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：输入分辨率对 AP 与小目标召回的影响 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：遮挡与多人场景的失败模式分析 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`hrnet-pose`｜输入：单张含单人的 RGB 图像（256×192）｜输出：17 个关键点坐标与置信度（JSON）｜timeout：60 s

### 案例 12｜光流估计：RAFT 与 Sintel/KITTI

> `mv-12-raft-flow` · v1 · 运动估计 · 综合 · 相关体 + 循环迭代更新

| 项 | 内容 |
|---|---|
| **应用场景** | 视觉里程计、视频插帧、运动目标跟踪、工业传送带测速。光流回答的是“每个像素从上一帧到这一帧移动了多少”，是运动分析的底层量。 |
| **问题背景** | 传统方法靠亮度恒定假设 + 变分优化，在遮挡、大位移、弱纹理处失效。深度学习方法早期走“由粗到细”的金字塔路线，每层只比较局部邻域，误差会逐层累积；大位移仍然难。 |
| **数据来源** | 训练用 FlyingChairs（约 2.2 万对合成图）与 FlyingThings3D（约 2.2 万对）；评测用 MPI Sintel（合成电影镜头，含 clean/final 两个版本，final 带运动模糊与大气散射）与 KITTI-15（真实车载，含稀疏激光真值，指标 F1-all 为离群像素比例）。 |
| **所用模型或网络** | RAFT：特征编码器（6 个残差块）+ 上下文编码器，构建 4D 全对相关体（所有像素对的相似度，多尺度池化），再用卷积 GRU 的更新算子反复查表修正光流；权重在各次迭代间共享。 |
| **训练与评估方式** | 先在 FlyingChairs 训 100k 次迭代，再在 FlyingThings 训 60k 次；微调阶段分别加 Sintel、KITTI-15、HD1K 数据。损失为多次迭代预测的 L1 加权和（指数递增权重）。 |
| **关键结果指标** | Sintel（final）**EPE 2.855** 像素，比此前最好结果 4.098 低约 30%；KITTI-15 **F1-all 5.10%**，比此前最好 6.10% 低约 16%。零样本跨数据集（只在合成数据训练）KITTI-15 train F1-all 17.4%、EPE 5.04，说明泛化尚可但未解决域差。 |
| **实际应用价值** | 它把“相关体 + 迭代优化”做成了可学习的模块，结构清楚、实现相对简单，很适合课堂复现。同时它也给了讲“合成数据到真实场景”的现成素材：同模型在 Sintel 与 KITTI 上的绝对误差差一个量级。 |

**可核查出处**：Teed, Deng. RAFT: Recurrent All-Pairs Field Transforms for Optical Flow. ECCV 2020, pp. 402–419.  
定位：Table 1（Sintel/KITTI 榜单）、第 5 节（消融）　链接：https://arxiv.org/abs/2003.12039

**许可与可得性**：代码 BSD-3-Clause 开源、含预训练权重；Sintel 与 KITTI 需注册后下载，仅学术用途。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | RAFT 原始论文（含 Sintel/KITTI 指标与消融） | arXiv / ECCV 2020 | arXiv:2003.12039v3 | 可直连 |
| 代码（`code`） | course | 作者官方 PyTorch 实现与预训练权重 | princeton-vl/RAFT | master，末次提交 2025-08-24 | 可直连 |
| 数据（`dataset`） | course | MPI Sintel（clean/final 两版，含光流真值） | MPI 官方站 | 2012 发布版 | 可直连 |
| 数据（`dataset`） | course | KITTI Scene Flow 2015（真实车载，稀疏真值） | KITTI 官方站 | 2015 版 | 可直连 |
| 讲义（`lecture`） | course | 讲义：光流评价指标（EPE / F1-all）与可视化（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：迭代次数对 EPE 的边际收益 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：遮挡区与边界处的误差分析 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`raft-flow`｜输入：两帧同尺寸 RGB 图像（建议 ≤ 1024×436）｜输出：光流场（.flo 或 16 位 PNG 双通道）+ 可视化图｜timeout：120 s

### 案例 13｜图像超分辨率：SRCNN 与 Set5

> `mv-13-srcnn-sr` · v1 · 图像增强 · 进阶 · 三层卷积网络

| 项 | 内容 |
|---|---|
| **应用场景** | 工业相机的亚像素测量、监控截图放大、医学影像细节增强、老旧影像修复。产线上“分辨率不够”往往无法靠换镜头解决，只能靠算法补。 |
| **问题背景** | 超分是病态问题：一张低分辨率图对应无穷多张高分辨率图。传统插值（双三次）只会把边缘糊掉；稀疏编码方法慢且依赖外部字典。能否用一个小卷积网络，直接从低分到高分学一个映射？ |
| **数据来源** | 训练集为 91 张自然图像（常用 Yang91），可做旋转/缩放增强；评测用 Set5（5 张）、Set14（14 张）、BSD100、Urban100 等，指标为 PSNR 与 SSIM，按 ×2/×3/×4 三种放大倍数分别报告。 |
| **所用模型或网络** | SRCNN：三层卷积——9×9 提取块特征（64 通道）、1×1 非线性映射、5×5 重建（TPAMI 版为 9-5-5）；输入是双三次上采样后的低分图，网络只学“如何修正”，不做上采样本身。 |
| **训练与评估方式** | 从高分辨率图降采样造训练对，MSE 损失，SGD/Adam 训练；因为输入已上采样，计算量随放大倍数增长，这也是后续 ESPCN 把上采样移到最后的主要动因。 |
| **关键结果指标** | Set5 平均 PSNR：×2 **36.66 dB**、×3 **32.75 dB**、×4 **30.48 dB**；对照双三次插值 ×4 为 **28.42 dB**，即 +2.06 dB。SSIM 同步提升（×4：0.8104 → 0.8628）。 |
| **实际应用价值** | 它是“用深度学习做低层视觉”的开篇之作，结构小到可以在课堂上从零实现并跑完。更重要的是它留下一条可讨论的边界：PSNR 高不等于看起来好，超分模型容易生成“统计上正确、纹理上虚假”的细节，工业测量场景必须用可溯源的指标而不是肉眼。 |

**可核查出处**：Dong, Loy, He, Tang. Learning a Deep Convolutional Network for Image Super-Resolution. ECCV 2014；扩展版 IEEE TPAMI 38(2):295–307, 2016.  
定位：Table 2（Set5/Set14 的 PSNR/SSIM，按倍数分列）　链接：https://arxiv.org/abs/1501.00092

**许可与可得性**：作者主页提供 MATLAB 训练/测试代码与模型；91 张训练图与 Set5 无单一官方主页，社区镜像多，需核对划分一致。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | SRCNN 原始论文（TPAMI 扩展版） | arXiv / IEEE TPAMI | arXiv:1501.00092v3 | 可直连 |
| 代码（`code`） | course | 作者官方 MATLAB 训练/测试代码与模型 | CUHK MMLab 项目页 | 2014 版 | 可直连 |
| 代码（`code`） | course | TensorFlow 复现（便于课堂演示） | tegg89/SRCNN-Tensorflow | master，末次提交 2023-07-12 | 可直连 |
| 数据（`dataset`） | course | Set5 / Set14 评测集（社区镜像，需核对划分） | 待课程持有人确认镜像 | — | 待确认 |
| 讲义（`lecture`） | course | 讲义：PSNR/SSIM 的定义与局限（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：×4 下 SRCNN 与双三次的差距来源 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：PSNR 与主观质量的偏差案例 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`srcnn-upscale`｜输入：单张 RGB 图像 + 放大倍数（2/3/4）｜输出：放大后的 PNG + PSNR/SSIM（有真值时）｜timeout：60 s

### 案例 14｜工业缺陷检测：PatchCore 与 MVTec AD

> `mv-14-patchcore-mvtec` · v1 · 工业视觉 · 进阶 · 预训练特征 + 最近邻（无需训练）

| 项 | 内容 |
|---|---|
| **应用场景** | 产线表面质检：划痕、凹陷、脏污、缺件。真实工厂里，缺陷样本极少且类型不断新增，拿不到足够正样本训练分类器——“只用正常样本建模”才是可落地的形态。 |
| **问题背景** | 无监督异常检测的难点是：正常样本的多样性往往比缺陷本身还大（同一批零件的光照、姿态都在变）。只用正常样本学一个“正常长什么样”的判据，既要对正常变化宽容，又要对细小缺陷敏感。 |
| **数据来源** | MVTec AD：15 个类别（5 种纹理 + 10 种物体）、共 5,354 张高分辨率图（3,629 张训练/验证，全为正常样本；1,725 张测试，含正常与缺陷），73 种人工缺陷、约 1,900 个像素级标注区域，分辨率 700×700 至 1024×1024。 |
| **所用模型或网络** | PatchCore：用 ImageNet 预训练网络（WideResNet-50）提取中层局部特征，构建正常样本的 patch 特征记忆库，并用 coreset 贪心采样压缩到 1% 左右；推理时对每个测试 patch 找最近邻距离作为异常分数，上采样得到像素级异常图。**不做梯度训练，也不需要缺陷样本**。 |
| **训练与评估方式** | 无训练：只做特征提取与记忆库构建；核心超参是 coreset 比例与邻域聚合方式。因不训练，换产线/换品类只需重新采正常样本，部署成本低。 |
| **关键结果指标** | MVTec AD：图像级 **AUROC 99.1%**、像素级 **AUROC 98.1%**（论文报告值）；论文称推理快于同类嵌入方法，具体倍数随骨干与图像尺寸变化，未给统一值。 |
| **实际应用价值** | 它把“异常检测”从训练难题变成“特征 + 检索”的工程问题，特别适合教学演示：学生不需要 GPU 训练几小时，几十分钟就能看到完整的“建模—打分—定位”链路。同时它也是讲“预训练特征迁移能力”的好例子。 |

**可核查出处**：Roth, Pemula, Zepeda, Schölkopf, Brox, Gehler. Towards Total Recall in Industrial Anomaly Detection. CVPR 2022, pp. 14318–14328.  
定位：Table 2（MVTec AD 图像级/像素级 AUROC）　链接：https://arxiv.org/abs/2106.08265

**许可与可得性**：MVTec AD 需在官网填表下载，CC BY-NC-SA 4.0，禁止商用；代码 Apache-2.0，含 MVTec 上的评测脚本。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | PatchCore 原始论文（MVTec AD 指标与消融） | arXiv / CVPR 2022 | arXiv:2106.08265v2 | 可直连 |
| 代码（`code`） | course | Amazon 官方实现与 MVTec 评测脚本 | amazon-science/patchcore-inspection | main，末次提交 2024-07-10 | 可直连 |
| 数据（`dataset`） | course | MVTec AD（15 类 / 5,354 张 / 73 种缺陷） | MVTec 官方数据集页 | 2021 扩展说明版 | 可直连 |
| 讲义（`lecture`） | course | 讲义：无监督异常检测的三种范式（重构/密度/嵌入）（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：coreset 比例对漏检率与内存的权衡 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：纹理类与物体类的失败模式对比 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`patchcore-detect`｜输入：单张工业图像（短边 256–1024）+ 已建好的类别记忆库｜输出：图像级异常分数 + 像素级热力图（PNG）｜timeout：90 s

### 案例 15｜糖网筛查：Inception-v3 与眼底照片

> `mv-15-dr-eyepacs` · v1 · 医学影像 · 综合 · CNN 分类（迁移学习）

| 项 | 内容 |
|---|---|
| **应用场景** | 糖尿病视网膜病变（DR）筛查。中国糖尿病患者基数大、眼科医生集中在大城市，把“要不要转诊”这一步自动化，是最有公共卫生价值的一类机器视觉应用。 |
| **问题背景** | 一张眼底照片里，出血点可能只有几个像素，早期病变与拍摄伪影（反光、模糊、睫毛遮挡）很难区分；而且分级标准是 5 级有序标签，临床真正关心的只有一条线——是否需要转诊。因此问题被重构成二分类，并由阈值决定灵敏度/特异度取舍。 |
| **数据来源** | 开发集 128,175 张眼底图，由 54 位美国执业眼科医师各标注 3–7 次，取多数意见作为参考标准；验证集两个：EyePACS-1（9,963 张 / 4,997 人，可转诊 DR 患病率 7.8%）、Messidor-2（1,748 张 / 874 人，患病率 14.6%），各由至少 7 位医师标注。Kaggle 版 EyePACS 训练集约 3.5 万张，标注粒度更粗。 |
| **所用模型或网络** | Inception-v3 深卷积网络（ImageNet 预训练），输入 128×128 到 299×299 的中心裁剪，输出“可转诊 DR”的二分类概率；推理时对同一张图的多个裁剪取平均。 |
| **训练与评估方式** | 在 128,175 张开发集上微调，按可转诊 DR 的二分类标签训练；在开发集上选两个工作点——一个偏高特异度、一个偏高灵敏度，再在验证集上固定评估，避免在测试集上调阈值。 |
| **关键结果指标** | AUC：EyePACS-1 **0.991**（95% CI 0.988–0.993）、Messidor-2 **0.990**（0.986–0.995）。高特异度工作点：灵敏度 **90.3%** / 特异度 **98.1%**（EyePACS-1），**87.0%** / **98.5%**（Messidor-2）。高灵敏度工作点：97.5%/93.4% 与 96.1%/93.9%。 |
| **实际应用价值** | 它是医学影像 AI 的标杆案例，同时最适合讲三件工程事：一是指标要按临床后果选（漏诊代价 ≠ 误诊代价）；二是参考标准本身是“多数意见”，存在标注噪声上限；三是同一模型换数据集，AUC 几乎不变但灵敏度掉了 3 个点，说明阈值不能跨域照搬。 |

**可核查出处**：Gulshan, Peng, Coram, et al. Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy in Retinal Fundus Photographs. JAMA, 316(22):2402–2410, 2016.  
定位：Results 节（两个验证集的 AUC、灵敏度、特异度）　链接：https://doi.org/10.1001/jama.2016.17216

**许可与可得性**：Messidor-2 需向项目方申请；Kaggle EyePACS 受竞赛条款约束、不可再分发；论文代码与权重未公开。

**材料台账**（kind / visibility 按 `docs/database.md` 的 materials 口径）：

| kind | 可见范围 | 材料 | 来源 | 版本/提交 | 状态 |
|---|---|---|---|---|---|
| 文献（`reference`） | course | Gulshan 等原始论文（JAMA 2016，两个验证集结果） | JAMA / DOI | 316(22):2402–2410 | 可直连 |
| 数据（`dataset`） | course | Kaggle 糖网检测竞赛数据（EyePACS 版，约 3.5 万训练图） | Kaggle 竞赛页 | 2015 竞赛版 | 需申请 |
| 代码（`code`） | course | 迁移学习参考实现（Inception-v3 + 自定义分类头） | 待课程持有人选定框架版本 | — | 缺件 |
| 讲义（`lecture`） | course | 讲义：医学影像的阈值选择与评价指标（中文） | 待课程持有人编写 | — | 缺件 |
| 习题（`exercise`） | course | 习题：同一模型在两个数据集上的阈值迁移 | 待课程持有人编写 | — | 缺件 |
| 答案（`answer`） | staff | 参考答案：漏诊/误诊代价分析与工作点选择 | 待课程持有人编写 | — | 缺件 |

**缺件与责任人**：课程持有人

**可封装算法（A1 口径）**：`dr-referral`｜输入：单张眼底彩色照片（任意尺寸，服务端裁剪到 299×299）｜输出：可转诊概率 + 二分类结果（按给定阈值）｜timeout：60 s

## 四、材料台账说明与缺件汇总

**台账字段与 `docs/database.md` 的对应**：

| 台账列 | 目标表字段 | 说明 |
|---|---|---|
| case_id / version | materials.case_id / version | 与案例登记 CSV 一致，联合指向 case_versions |
| kind | materials.kind | 取 lecture/code/dataset/exercise/answer/reference 六类，均属字段字典允许值 |
| visibility | materials.visibility | course 师生可见；answer 一律 staff |
| title | materials.title | 材料标题，可作为「打开入口」的显示名 |
| source / url / version_pin | 无对应字段 | 落库前由 2 号在发布时补 file_id；来源信息留在台账与票面 |
| status / owner | 无对应字段 | 用于跟踪缺件，不进入业务表 |

**缺件按责任方汇总**：

| 责任方 | 缺件内容 | 涉及案例 |
|---|---|---|
| 课程持有人 | 习题与参考答案（全部 15 项） | 01–15 |
| 课程持有人 | 中文讲义 8 项；Mask R-CNN 专章 1 项 | 04、06、09、10、11、12、13、14、15 |
| 课程持有人 | 数据许可确认与申请（ImageNet、IIIT-5K、Sintel、KITTI、EyePACS、MVTec） | 02、03、10、12、14、15 |
| 课程持有人 | 代码版本选定（04 无官方训练代码、13 评测集镜像、15 无官方实现） | 04、13、15 |
| 课程持有人 + 法务 | 非商用 / 肖像 / 医疗数据合规复核 | 02、09、14、15 |
| 3 号 | 按 A1 口径登记 15 个算法（命令、依赖、权重、资源上限） | 01–15，见 30 号票 |

## 五、来源核验记录（2026-12-09）

逐条实测材料链接；本机网络对部分境外站点不可达的，改以论文与官方文献互证，并在此标明。

| 链接 | 实测结果 |
|---|---|
| https://zh.d2l.ai/chapter_convolutional-neural-networks/lenet.html | HTTP 200 |
| https://cs231n.github.io/convolutional-networks/ | HTTP 200 |
| https://doi.org/10.1109/5.726791 | DOI 解析 302（跳转出版社） |
| http://yann.lecun.com/exdb/mnist/ | HTTP 200 |
| https://zh.d2l.ai/chapter_convolutional-modern/resnet.html | HTTP 200 |
| https://cs231n.github.io/transfer-learning/ | HTTP 200 |
| https://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html | HTTP 200 |
| https://github.com/KaimingHe/deep-residual-networks | GitHub API 核验仓库存在（master，末次提交 2017-10-28，MIT） |
| https://www.image-net.org/ | 本机不可直连；以 Deng et al. 2009 与官方条款互证 |
| https://zh.d2l.ai/chapter_attention-mechanisms-and-transformers/vision-transformer.html | HTTP 200 |
| https://arxiv.org/abs/2010.11929 | HTTP 200 |
| https://github.com/google-research/vision_transformer | GitHub API 核验仓库存在（main，末次提交 2026-10-01，Apache-2.0） |
| https://github.com/houbensebastian/GermanTrafficSignBenchmarks | HTTP 200（经网页抓取核验） |
| https://sid.erda.dk/public/archives/daaeac0d7ce1152aea9b61d9f1e19370/published-archive.html | 来自官方 README 的下载页 |
| https://zh.d2l.ai/chapter_computer-vision/ssd.html | HTTP 200 |
| https://docs.ultralytics.com/ | HTTP 200 |
| https://openaccess.thecvf.com/content_cvpr_2016/html/Redmon_You_Only_Look_CVPR_2016_paper.html | HTTP 200 |
| https://github.com/pjreddie/darknet | GitHub API 核验仓库存在（master，末次提交 2024-05-03，许可未标准化声明） |
| http://host.robots.ox.ac.uk/pascal/VOC/voc2012/ | HTTP 200 |
| https://zh.d2l.ai/chapter_computer-vision/rcnn.html | HTTP 200 |
| https://openaccess.thecvf.com/content_iccv_2017/html/He_Mask_R-CNN_ICCV_2017_paper.html | HTTP 200 |
| https://github.com/facebookresearch/detectron2 | GitHub API 核验仓库存在（main，末次提交 2026-12-08，Apache-2.0） |
| https://cocodataset.org/ | HTTP 200 |
| https://zh.d2l.ai/chapter_computer-vision/transposed-conv.html | HTTP 200 |
| https://zh.d2l.ai/chapter_computer-vision/semantic-segmentation-and-dataset.html | HTTP 200 |
| https://openaccess.thecvf.com/content_cvpr_2015/html/Long_Fully_Convolutional_Networks_2015_CVPR_paper.html | HTTP 200 |
| https://github.com/shelhamer/fcn.berkeleyvision.org | GitHub API 核验仓库存在（master，末次提交 2021-09-27，未声明标准许可） |
| https://imagej.net/events/isbi-2012-segmentation-challenge | HTTP 200 |
| https://doi.org/10.1007/978-3-319-24574-4_28 | DOI 解析 302 |
| https://lmb.informatik.uni-freiburg.de/people/ronneber/u-net/ | HTTP 200 |
| https://github.com/zhixuhao/unet | GitHub API 核验仓库存在（master，末次提交 2026-03-27，MIT） |
| https://arxiv.org/abs/1503.03832 | HTTP 200 |
| http://vis-www.cs.umass.edu/lfw/ | 本机不可直连（502）；以 Huang et al. 2007 与 FaceNet 论文互证 |
| https://github.com/davidsandberg/facenet | GitHub API 核验仓库存在（master，末次提交 2023-07-24，MIT） |
| https://arxiv.org/abs/1507.05717 | HTTP 200 |
| https://github.com/bgshih/crnn | GitHub API 核验仓库存在（master，末次提交 2019-03-04，MIT） |
| https://www.robots.ox.ac.uk/~vgg/data/text/ | HTTP 200 |
| https://cvit.iiit.ac.in/research/projects/cvit-projects/the-iiit-5k-word-dataset | 本机不可直连；以 CRNN 论文互证 |
| https://arxiv.org/abs/1902.09212 | HTTP 200 |
| https://github.com/leoxiaobin/deep-high-resolution-net.pytorch | GitHub API 核验仓库存在（master，末次提交 2024-08-30，MIT） |
| https://arxiv.org/abs/2003.12039 | HTTP 200 |
| https://github.com/princeton-vl/RAFT | GitHub API 核验仓库存在（master，末次提交 2025-08-24，BSD-3-Clause） |
| http://sintel.is.tue.mpg.de/ | HTTP 200 |
| https://www.cvlibs.net/datasets/kitti/eval_scene_flow.php | HTTP 200 |
| https://arxiv.org/abs/1501.00092 | HTTP 200 |
| https://mmlab.ie.cuhk.edu.hk/projects/SRCNN.html | HTTP 200 |
| https://github.com/tegg89/SRCNN-Tensorflow | GitHub API 核验仓库存在（master，末次提交 2023-07-12，MIT） |
| https://arxiv.org/abs/2106.08265 | HTTP 200 |
| https://github.com/amazon-science/patchcore-inspection | GitHub API 核验仓库存在（main，末次提交 2024-07-10，Apache-2.0） |
| https://www.mvtec.com/company/research/datasets/mvtec-ad | HTTP 200 |
| https://doi.org/10.1001/jama.2016.17216 | DOI 解析 302 |
| https://www.kaggle.com/c/diabetic-retinopathy-detection | HTTP 200 |

**指标复核要点**（易被误引的几处，已按原文订正）：

| 常见误引 | 原文口径 |
|---|---|
| ResNet top-5 3.57% 当作单模型 | 3.57% 是 **6 模型集成**（ImageNet 测试集）；单模型 ResNet-152 为 4.49%，ResNet-50 为 5.25% |
| U-Net Rand error 记作 0.0499 | U-Net 为 **0.0382**；0.0504 是 Ciresan 滑动窗 CNN 的值 |
| SRCNN Set5 ×4 记作 32.75 dB | 32.75 dB 是 **×3**；×4 为 **30.48 dB**，×2 为 36.66 dB |
| ViT 88.55% 当作 ImageNet 训练所得 | 该数字依赖 **JFT-300M 私有预训练**；ImageNet-1k 从头训练为 77.91% |
| GTSRB「机器已超过人类」 | 超过的是人类**平均** 98.84%；最佳个人 99.22%，差距仅 0.6 个百分点量级 |
| FaceNet 训练集可复现 | 1 亿–2 亿张私有数据、官方未开源；社区复现不可直接对标 99.63% |

## 六、与 30 号票的接口

每个案例末行给出可封装算法的输入/输出/超时边界，供 3 号按 A1 登记 `algorithm_id` / `algorithm_version` / `input_schema` / `output_schema` / `timeout_s`。按落地成本分三档：

| 档位 | 案例 | 理由 |
|---|---|---|
| 首批可运行（CPU 可跑、权重公开、单图输入） | 01、04、08、10、13、14 | 模型小、无需大数据集即可演示 |
| 需 GPU 或较大权重 | 02、03、05、06、07、09、11、12 | 依赖预训练骨干或高分辨率输入 |
| 演示为主（数据不可分发） | 15 | EyePACS 受竞赛条款约束，只能用脱敏样例 |

## 七、仍未完成 / 待确认

| # | 事项 | 影响 | 责任方 |
|---|---|---|---|
| 1 | 15 项是否为课程持有人认可的正式清单 | 决定案例能否定稿；本文是按公开文献选的教学候选 | 课程持有人 |
| 2 | 习题与参考答案 | 票面要求「材料覆盖」，当前全部缺件 | 课程持有人 |
| 3 | 数据与肖像/医疗合规 | ImageNet 非商用、EyePACS 不可再分发、MVTec 非商用、LFW 涉肖像 | 课程持有人 + 法务 |
| 4 | Set5/Set14 评测集镜像版本 | 社区镜像划分不一致会让 PSNR 不可比 | 课程持有人 |
| 5 | 材料落库与 file_id 绑定 | 台账目前只有来源，尚无受控存储中的文件 | 2 号（发布时） |

> 结论：**技术内容与材料台账已可交付，授权与习题仍缺**，因此票面不勾选、状态保持 `ready-for-agent`。
