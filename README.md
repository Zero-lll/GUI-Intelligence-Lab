[![GUI Intelligence Lab · 5 款云端模型 · 7 个场景 · 585 张真实网页 · 1,763 个标注目标](docs/pro/overview.svg)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34)

<div align="center">

### [进入在线工作台 ↗](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34)　｜　[打开真实实验报告 ↗](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)　｜　[浏览公开题库 ↗](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/#6/datasets)

</div>

# GUI Intelligence Lab

**给五款视觉模型看同一批网页，谁点得准，谁响应快，谁更容易点错？** 在浏览器中选择模型和场景，工作台会自动匹配公开标注、运行同题评测、生成可下载的对比报告。每一道错题都能回到原网页截图，查看模型实际点在了哪里。

> **30 秒看成果**　[打开双模型实测报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)，点击「优先复核」里的 **contact sales**。两款模型在同一张网页上只差几十像素，结果却是一命中、一落空。直接查看报告无需密钥，也不消耗推理额度。

## 01　选模型　·　五款云端视觉模型自由组合

| 可选模型 | 实际调用版本 |
| :--- | :--- |
| **DeepSeek V4.1 Flash** | `deepseek-v4.1-flash-1017` |
| **通义千问 Qwen 3.5 Flash** | `qwen3.5-flash` |
| **MiniMax M4** | `minimax-m4` |
| **Kimi K2.5** | `kimi-k2.5` |
| **GLM 5.3 Flash** | `glm-5.3-flash` |

[![在线工作台实拍，完整展示五款模型和可多选的模型列表](docs/pro/select-models.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34)

可单独测试一款，也可以多选做横向对比。下面用 **DeepSeek V4.1 Flash × 千问 3.5 Flash** 跑一轮，从选题到复核都使用同一组样本。

## 02　选场景　·　从七个场景中抽取真实网页

选择 **人工浏览 → 快速模式 → 控件定位**，保留抽样编号 **32**。本轮抽到 **5 张网页、22 个目标**。每页的多个目标合并成一次推理，两款模型合计对应 10 次网页请求。

[![七场景选择与实际样本预览，右侧显示目标数量、抽样编号和预算](docs/pro/select-scenes.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34)

点击「开始云端评测」前，可预览截图和请求预估。相同请求会复用已有实测，页面中的额度与缓存状态以访问时为准。项目设置了全站累计 **10 元**预留上限，超额会阻止新增调用。额度不足时仍能查看报告或选择浏览器本地推理。

## 03　读报告　·　准确率、速度和用量一起看

**千问多命中 2 个目标，DeepSeek 的单页耗时中位数少约 0.67 秒。** 在这组网页上，两个模型各有优势。点击大图可进入交互报告，切换网页、筛选小目标或打印 PDF。

[![双模型报告全宽实拍，展示网页等权分、命中率、错误类型和四道分歧题](docs/pro/scoreboard.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)

| WebClick 人工浏览 | 逐题命中率 | 网页等权分 | 单页耗时中位数 | 总 Token |
| :--- | ---: | ---: | ---: | ---: |
| 千问 3.5 Flash | **21 / 22（95.45%）** | **96%** | 4.32 秒 | 6,855 |
| DeepSeek V4.1 Flash | 19 / 22（86.36%） | 86% | **3.65 秒** | **4,309** |

### 差距集中在哪一页？

第 4 张网页最值得看。千问命中 **4/4**，DeepSeek 命中 **2/4**，两道分歧题分别是联系销售和拒绝 Cookie。再看第 5 张网页，DeepSeek 找对了千问漏掉的自行车入口。只看总分，容易忽略这种差异。

[![逐页命中率差值、逐页领先次数、网页热力图与推理耗时和用量](docs/pro/page-breakdown.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)

这份报告来自 **5 次新推理和 5 次实测复用**，耗时和用量按原始请求逐页统计。它只覆盖一个场景的两款模型。其余三款可在工作台自行选择，未参与本次对比。[逐题原始记录](docs/pro/cloud-comparison.json) · [指标复算代码](tests/test_distribution.py)

## 04　查错例　·　把每个分数还原到截图

**任务 `WC1-0433`　找到「Contact sales」按钮。** 绿色方框是公开答案。千问的落点 `(206, 671)` 位于框内，DeepSeek 的落点 `(215, 619)` 在按钮上方。横向位置只差 9 像素，纵向却相差 52 像素。

[![Stripe 网页上 Contact sales 的公开答案框、千问命中点和 DeepSeek 框外落点](docs/pro/evidence.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)

22 个目标中，双方共同命中 **18** 个，仅千问命中 **3** 个，仅 DeepSeek 命中 **1** 个。工作台保留每个有效落点，支持下载 HTML 报告，方便产品与评测团队复核分歧。

---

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

## 06　工程实现与数据库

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

## 07　本地启动与开发

Windows + Python 3.12，在仓库根目录运行 `start.cmd`，首次启动需要联网安装依赖。按终端提示打开[本机工作台](http://127.0.0.1:8768/#6)。仅查看历史归档可下载仓库后双击 [public/index.html](public/index.html)。当前公开实测入口在本页顶部。

```powershell
python lab.py build                 # 生成兼容运行目录，无需安装依赖
python -m unittest discover -s tests # 检查构建、报告数值和文档链接
node server/parse.test.js           # 校验云端题号和坐标解析
python lab.py run pro_tests         # 安装本机依赖后运行离线回归
python lab.py run release pages     # 构建只读离线体验包
```

源码按职责分为 [src](src/)、[web](web/)、[server](server/)、[config](config/)、[scripts](scripts/) 和 [tests](tests/)。`lab.py` 将源码装配到 Git 忽略的 `.workbench/`，保留冻结实验依赖的路径和文件内容。请修改源码目录，运行目录中的代码会随构建更新。模型、数据库和新增实验留在运行目录，请勿删除。旧版用户请保留原工作目录，先备份本机状态再迁移。

完整数据恢复、模型下载、已知限制和线上版构建步骤见[操作手册](docs/guide.md)。历史脚本在 `.workbench/` 内执行。公开仓库不包含服务端密钥、本机数据库或完整模型权重。
