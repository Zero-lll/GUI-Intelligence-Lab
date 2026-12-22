# GUI Intelligence Lab

[![GUI Intelligence Lab · 5 款云端模型 · 7 个场景 · 585 张真实网页 · 1,763 个标注目标](docs/pro/overview.svg)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?rev=19880cc)

<div align="center">

### [进入在线工作台 ↗](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?rev=19880cc)　｜　[五模型选型报告 ↗](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)　｜　[浏览公开题库 ↗](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?rev=19880cc#6/datasets)　｜　[产品迭代历程](#06-产品迭代历程)

</div>

**网页助手上线前，产品经理和算法工程师该先复验哪两款模型？** 在实时助手示例里，DeepSeek V4.1 Flash 与 Kimi K2.5 都完成首轮 7/7 页，共同集各命中 14/16。DeepSeek 首轮正确交付多两题，Kimi 在论坛页找到了其他模型漏掉的入口。移除一个场景就可能改变领先者，两者都值得扩样。

**30 秒体验 V36**　打开选型报告，切换「离线批处理」，把论坛权重调到 20，观察候选顺序并导出选型单。查看报告不消耗模型额度。

**动手试一轮**　进入工作台，保留默认双模型，选「人工浏览」和「快速 · 每场景 5 张」。先看预计新请求数和预留金额。若显示 0 次，结果来自历史实测缓存。全站共享额度不足时可改用浏览器本地推理。

[![V36 五模型选型首屏，交付、共同集、业务门槛与优先复验建议](docs/pro/v36/desktop.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)

[改进记录与复验步骤](docs/pro/v36/changes.md) · [本地验收结果](docs/pro/v36/changes.md#本地验收结果) · [选型单样例](docs/pro/v36/example.json) · [手机界面](docs/pro/v36/mobile.png) · [全失败示例](docs/pro/v36/empty36.png)

> **证据范围**　题库有 585 张图、1,763 个目标。五模型实验共用到 10 张图，首轮 7 页、补测 3 页。报告复算历史实测，不能据此推断总体排名或业务成功率。下方视频与早期截图保留历史界面。

**离线复验**　在仓库根目录用 Python 3.12 运行 `python scripts/release/review.py`，打开 `dist/review36/comparison.html`。无需密钥或下载模型。带图构建见[复验手册](docs/pro/v36/changes.md)。

[![播放产品演示 · 01:17 · 五模型评测、报告对比与错例复核](docs/pro/watch.svg)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/video.html?v=1)

## 01　选模型　·　五款云端视觉模型自由组合

| 可选模型 | 实际调用版本 |
| :--- | :--- |
| **DeepSeek V4.1 Flash** | `deepseek-v4.1-flash-1017` |
| **通义千问 Qwen 3.5 Flash** | `qwen3.5-flash` |
| **MiniMax M4** | `minimax-m4` |
| **Kimi K2.5** | `kimi-k2.5` |
| **GLM 5.3 Flash** | `glm-5.3-flash` |

[![在线工作台实拍，完整展示五款模型和可多选的模型列表](docs/pro/select-models.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?rev=19880cc)

归档实验选择 **全部五款模型**，沿用同一套英文目标指令、网页截图、坐标格式和评分规则。每页目标合并请求，每个模型各答一次。

## 02　选场景　·　七个场景，同一批题

在「全部场景」选择 **试用 · 每场景 1 张** 和 **控件定位**，抽样编号 **32**。首轮 7 张网页共 16 个目标，其中日历一页有 5 题，社区论坛一页只有 1 题。仅看总命中率会让日历场景的影响放大五倍。

[![五模型与全部七场景，首轮配置、选图、元素量与请求记录](docs/pro/select-scenes.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?rev=19880cc)

**为什么保留两套分母？** 首轮有两次请求失败。固定首轮全部 16 个目标衡量实际交付，未返回也算未交付。为了比较定位能力，再按同一顺序补测 3 页，每个场景取首张五款模型均完成请求的网页。日历取第 3 页，电商取第 2 页，其余取首张。共同集也是 7 页 16 题，**题目发生了变化**。报告保留全部失败，未按分数选页。

在线重跑首轮只会展示首轮共同完成页。要复核包含补测的实验，请打开[五模型交互报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)。全站累计预留上限为 20 元，额度不足时可直接查看报告或使用浏览器本地推理。

## 03　选型指标　·　准不准、能否交付、等多久、用多少

**首轮交付率**回答用户最终拿到了多少个正确落点。**共同样本命中率**回答在相同、已完成的题上，哪个模型定位更准。两者一起看，避免只统计成功请求带来的偏差。

| 产品问题 | 量化指标 | 判定方法 |
| :--- | :--- | :--- |
| 用户拿到正确结果了吗 | 首轮交付率 | 首轮命中数 ÷ 16 个原定目标。失败、缺答均未交付 |
| 请求能跑完吗 | 请求完成率 | 首轮返回已完成状态的页数 ÷ 7。一次完成不代表坐标有效 |
| 点击落在控件内吗 | Click Accuracy | 预测点位于答案框内记 1，否则记 0。无有效点也计 0 |
| 各场景是否均衡 | 场景等权分 | 先算每页命中率，场景内按页平均，再对场景平均 |
| 能否稳定输出坐标 | 有效落点率 | 可解析且在图内的坐标数 ÷ 目标数。框外点也可能有效 |
| 难点在哪里 | 小目标命中、全中页 | 面积小于截图 0.2% 的目标单列；一页所有目标均命中才算全中 |
| 用户要等多久 | 单页 P50 / P90 | 取每页原始推理请求耗时的中位数和第 90 百分位。7 页时 P90 等于最大值 |
| 用量是否可控 | Token / 命中 | 共同集逐页去重后的总 Token ÷ 命中数。不同模型计量和单价有差异，不能直接换算为账单 |

定位判定参考 [WinSpot §4.1 的 Click Accuracy](https://aclanthology.org/2025.acl-short.85/) 与 [WebClick 的边界框标注](https://huggingface.co/datasets/Machivelli/WebClick)。交付、等权和效率指标由本项目为选型补充。

### 五款模型历史实测

[![五模型完整成绩、请求耗时、有效点、小目标、全中页和单位命中用量](docs/pro/scoreboard.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)

| 模型 | 首轮交付 | 共同集命中 | 场景等权 | P50 / P90 秒 | Token / 命中 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek V4.1 Flash | **14/16** | **87.5%** | **71.4%** | 3.65 / 6.38 | **495.4** |
| 千问 3.5 Flash | 12/16 | 62.5% | **71.4%** | **3.47 / 5.38** | 1,473.0 |
| MiniMax M4 | 6/16 | 68.8% | 57.1% | 7.16 / 16.07 | 1,992.3 |
| Kimi K2.5 | 12/16 | **87.5%** | **71.4%** | 4.47 / 6.18 | 1,614.7 |
| GLM 5.3 Flash | 4/16 | 25.0% | 28.6% | 9.78 / 11.82 | 6,258.0 |

### 产品决策　·　先定门槛，再看错例

| 选型示例 | 首轮请求完成 | 首轮正确交付 | 原始单页 P50 | 框外代价 | 等权时优先复验 |
| :--- | ---: | ---: | ---: | ---: | :--- |
| 实时助手 | 100% | ≥ 75% | ≤ 5 秒 | 2 | DeepSeek、Kimi |
| 离线批处理 | ≥ 80% | ≥ 60% | ≤ 15 秒 | 1 | 千问、DeepSeek |

先按硬条件过滤，再比较按业务权重汇总的页均收益。命中得 1 分，缺答扣 1 分，框外按配置扣分。收益相同先比较 P50，再比较每命中 Token。离线示例中三款模型等权收益相同，千问仅凭较短的中位耗时排在前面，需先查日历页的 5 个无效落点。真实价格和可接受等待时间需业务方确认。填入账单上限时，缺少实际账单的模型不会过关。

| 敏感性检查 | DeepSeek | Kimi | 解读 |
| :--- | ---: | ---: | :--- |
| 全部共同题 | 14/16 | 14/16 | 按页各胜 1 页，5 页平局 |
| 暂不计社区论坛 | 14/15 | 13/15 | DeepSeek 多 1 题 |
| 暂不计在线工具 | 13/15 | 14/15 | Kimi 多 1 题 |

剔除检查不改成绩。正式复验先按业务流量固定权重，再抽独立网页。每场景仅一页时，P90 是七个值中的最大值，同页目标不能充当独立网页。缓存读取等待、整批等待、失败和重试的货币成本均未验证。

[![场景 × 模型命中矩阵、首轮服务交付与补测失败记录](docs/pro/page-breakdown.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)

- **优先复验 DeepSeek**。与 Kimi 同为 14/16，但小目标 10/10，单页中位数快约 0.82 秒。Kimi 的 P90 则略低，两者都要扩大样本复核。
- **千问的速度需要结合可用性解读**。共同集日历请求返回完成状态，5 个目标都没有可用坐标。按页等权它与前两者并列，按元素计分只有 10/16。当前证据不能区分模型输出与解析适配的责任。
- **进一步排查**。MiniMax 的 P90 达 16.07 秒。GLM 有效点 16/16，但小目标 0/10。应优先核对坐标格式、缩放与提示适配，再判断视觉能力。

共 **10 张去重截图、50 条模型页记录**。历史实验当时 42 条标为非缓存请求，8 条来自历史记录（含 1 条失败），最终 47 条完成、3 条失败。单场景只有 1 张共同评测页，补测还会引入选择偏差。结果仅用于初筛，无法推断总体排名或长期可用率。

[原始请求结果与答案框](docs/pro/requests35.json) · [逐题得分与指标](docs/pro/five-models.json) · [离线复算](scripts/release/measure.py) · [历史双模型报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/pair.html)

## 04　查错例　·　点在框外，业务一定失败吗？

**社区论坛 · W196 · create a new page**。Kimi 的预测点 `(253, 411)` 命中左侧答案框。DeepSeek、千问和 MiniMax 的点集中在右侧「Create page」链接附近。按原始标注，只有 Kimi 得分。

[![论坛页左侧标注按钮与右侧同名入口，五款模型预测点叠加展示](docs/pro/evidence.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)

**评测边界**　截图无法证明两个入口是否执行相同动作。保留原始判分，并把它列为多入口复核案例。若要测业务成功率，还要在可交互环境中检查点击后的实际状态。


## 05　题库与评测方法


| 公开标注来源 | 网页场景 | 去重截图 | 可用目标 |
| :--- | :--- | ---: | ---: |
| [WebClick](https://huggingface.co/datasets/Machivelli/WebClick) | 日历操作、智能体浏览、人工浏览 | 453 | 1,631 |
| [ScreenSpot-v2](https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2) | 在线工具、电商购物、后台管理、社区论坛 | 132 | 132 |
| **正式题库** | **7 个场景** | **585** | **1,763** |

1. **先抽网页，再匹配元素。** 快速、标准、深入分别按场景取 5 张、15 张、全部可用截图，每页最多 5 个公开标注目标。因此深入模式普通定位最多测 1,557 题。自采截图与受控实验独立保存。
2. **保持同题。** 固定抽样编号、截图和目标指令。服务端校验图片摘要和题号，模型只接收题面。只对共同完成的样本比较命中率，运行失败单列。
3. **从坐标算到场景。** 预测点进入参考框即命中。逐题命中率按元素统计，网页等权先对同一页的目标取平均，再按网页汇总场景，最后对场景取平均，避免多标注页面主导成绩。

测量范围是截图上的单步定位。页面语义理解、多步任务完成率需要另外验证。[数据治理](docs/pro/webclick.md) · [评分协议](docs/pro/protocol.md) · [数据许可](docs/real.md)

## 06 产品迭代历程

最初，工作台只需要回答「同一批题，哪个模型点得更准？」到了五模型实测阶段，首轮出现两次请求失败，另有一页虽然返回成功，却没有可用坐标。于是报告把**用户实际拿到的结果**和**模型在共同题上的定位能力**分开呈现。

![六个里程碑，从独立复验、公开题库和按页抽样，到浏览器实测、云端五模型和量化选型](docs/pro/evolution.svg)

### 三次改变评测结果解读方式的迭代

| 发现的问题 | 产品调整 | 现在能回答的问题 |
| :--- | :--- | :--- |
| 自采页面和公开基准的标注来源不同 | [V16 切换正式题库](docs/STATUS.md#公开题库切换-v16)，保留自采网页作参考 | 每道题的标准答案从哪里来？ |
| 一张日历图有 5 题，论坛图只有 1 题 | [按网页抽样与计分](docs/pro/workflow26.md)，同时展示逐题命中率与场景等权分 | 总分领先是否由少数多题页面带动？ |
| 请求失败会让共同样本变少 | [五模型报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)保留首轮分母，补测另列 | 即使同样命中 14/16，用户第一次能拿到多少正确结果？ |

<details>
<summary><strong>展开查看历代界面、版本提交与可交互的历史报告</strong></summary>

| [早期 · 独立复验首页](docs/portfolio/home.png) | [本机工作台 · 任务队列与同题对比](docs/pro/board26.png) |
| :---: | :---: |
| ![早期研究首页](docs/portfolio/home.png) | ![工作台任务队列](docs/pro/board26.png) |

| 里程碑 | 交付成果 | 版本证据 |
| :--- | :--- | :--- |
| 独立复验 | 在冻结的 40 道题上复验 GoClick 与 RapidOCR，保留业务对象消歧实验 | [V4 归档](https://github.com/Zero-lll/GUI-Intelligence-Lab/tree/fd4f2c877f4f2916a7452d0270432583c1949442) |
| 公开题库 | WebClick 与 ScreenSpot-v2 覆盖七个场景，逐题可查看答案框 | [题库切换记录](docs/STATUS.md#公开题库切换-v16) |
| 评测工作台 | 自动匹配目标、按页抽样、最近批次与队列、失败隔离 | [本地工作台快照](https://github.com/Zero-lll/GUI-Intelligence-Lab/tree/96b6889a9e68095241c85d437631b1a8d45fa809) |
| 浏览器实测 | 访客可以直接在设备上运行 OCR 和三款 Florence-2 模型 | [七场景 OCR](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo/commit/035590bc733d2dc26bffddcdc3665c5b8d03097c) · [视觉推理](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo/commit/2a3932b73f0e8278dc446f165bcbd78f720cc50a) |
| 云端五模型 | 增加服务端密钥保护、预算预留、同页多目标推理和结果复用 | [五模型接入](https://github.com/Zero-lll/GUI-Intelligence-Lab/commit/9d1689ffdd8ea391cba14bfac0be40ed3cbcf24e) · [多目标评测](https://github.com/Zero-lll/GUI-Intelligence-Lab/commit/861aff030ef6112836750f0b706ce1a04368059a) |
| 量化选型 | 从双模型单场景错例分析扩展到五模型七场景，对照交付、定位、耗时与用量 | [历史双模型报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/pair.html) · [五模型实验记录](https://github.com/Zero-lll/GUI-Intelligence-Lab/tree/de0f73ae5a34661a89e546fea8781cd5baf6940e/docs/pro) |
| V36 业务复验 | 区分首轮与补测，按业务门槛筛选，逐场景检查结论并导出选型单 | [交互报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36) · [V35 原报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison-v35.html) |

早期版本号沿用[项目记录](docs/STATUS.md)，后期按功能发布归档。历次实验使用的样本与模型不同，不能把跨版本分数差直接当成模型提升幅度。

</details>

## 07　工程实现与数据库

| 环节 | 实现与源码 |
| :--- | :--- |
| 评测前端 | [界面与报告](web/bank/pro.js) · [在线抽样与推理](web/bank/online.js) · GitHub Pages [部署仓库](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo) |
| 云端服务 | [CloudBase 函数](server/gui-lab-live/) 代理 CloseAI，密钥仅存服务端。PostgreSQL 管理请求预留和复用，服务端限制模型、题目和总预算。[部署与费用说明](server/README.md) |
| 本机工作台 | [FastAPI 与 SQLite](src/workbench/) 管理任务、缓存和历史记录。[数据流与 SQL](docs/pro/workflow26.md) |
| 评测方法 | [公开选题与评分](src/evaluation/) · [模型适配](src/inference/) · [历史实验产物](output/) |

### 其他推理方式与历史成果

| 推理方式 | 模型与用途 |
| :--- | :--- |
| 浏览器本地 | Florence-2 Base、Base FT、Large FT，可直接在访客设备推理，首次需下载权重。另提供两种共用 Tesseract OCR 的匹配策略 |
| 本机独立复验 | GoClick 与 RapidOCR。冻结的 ScreenSpot-v2 40 题中分别命中 **29** 和 **15** 题，独立于上方云端样本。[复验结果](docs/evaluation/results.md) |

项目复用 EvalScope 客户端、Playwright、RapidOCR 和开源视觉模型。自主实现截图与标注核验、同页多目标抽样、任务恢复、共同样本对比、网页等权计分和可离线复核的交互报告。[开源复用清单](docs/v3/contribution.md)

## 08　本地启动与开发

Windows + Python 3.12，在仓库根目录运行 `start.cmd`，首次启动需要联网安装依赖。按终端提示打开[本机工作台](http://127.0.0.1:8768/#6)。仅查看历史归档可下载仓库后双击 [public/index.html](public/index.html)。当前公开实测入口在本页顶部。

```powershell
python scripts/release/review.py     # 生成当前选型报告，不写回历史档案
python scripts/release/replay_choice.py docs/pro/v36/example.json
python scripts/release/measure.py     # dist/review36/five-models.json
python lab.py build                 # 生成兼容运行目录，无需安装依赖
python -m unittest discover -s tests # 检查构建、报告数值和文档链接
node server/diagnostic.test.js
node server/parse.test.js           # 校验云端题号和坐标解析
python lab.py run pro_tests         # 安装本机依赖后运行离线回归
python lab.py run release pages     # 构建只读离线体验包
```

源码按职责分为 [src](src/)、[web](web/)、[server](server/)、[config](config/)、[scripts](scripts/) 和 [tests](tests/)。`lab.py` 将源码装配到 Git 忽略的 `.workbench/`，保留冻结实验依赖的路径和文件内容。请修改源码目录，运行目录中的代码会随构建更新。模型、数据库和新增实验留在运行目录，请勿删除。旧版用户请保留原工作目录，先备份本机状态再迁移。

完整数据恢复、模型下载、已知限制和线上版构建步骤见[操作手册](docs/guide.md)。历史脚本在 `.workbench/` 内执行。公开仓库不包含服务端密钥、本机数据库或完整模型权重。

### 版本与限制

本轮从源码基线 `7b588e88` 演进，公开演示由独立 Pages 仓库发布。回退请另开工作树复建原版本，保留现有数据和本地改动。详见[同步与回退说明](docs/pro/v36/changes.md#同步与回退)。
