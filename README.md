[![GUI Intelligence Lab · 7 个场景，585 张公开网页，1,763 个定位目标](docs/pro/overview.svg)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34)

<div align="center">

# GUI Intelligence Lab

**多模态模型网页定位评测与选型工作台**

[**进入在线工作台 ↗**](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34)　 ·　 [**查看交互报告 ↗**](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)　 ·　 [浏览公开题库](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/#6/datasets)　 ·　 [本地复现](docs/guide.md)

</div>

同一张网页上，模型能否按指令找到正确控件？如果两个模型只差两题，差距来自哪些网页？工作台把模型的预测落点、公开答案框和推理用量放在同一份报告里，帮助选型者核对每一分的来源。

## 先看一次真实对比

**30 秒看结果**　打开[同题报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)，选择「分歧题」，点开任意一张网页，对照目标框查看两个模型分别点在哪里。报告已内嵌证据，无需密钥，也不会发起新推理。

[![点击查看交互报告，包含网页等权成绩、对比图和单题复核](docs/pro/report34.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html)

| WebClick 人工浏览 · 抽样编号 32 | 逐题命中 | 网页等权 | 单页耗时中位数 | 总 Token |
| :--- | ---: | ---: | ---: | ---: |
| 千问 3.5 Flash | **21 / 22**（95.45%） | **96%** | 4.32 秒 | 6,855 |
| DeepSeek V4.1 Flash | 19 / 22（86.36%） | 86% | **3.65 秒** | **4,309** |

**如何解读**　5 张网页中，两款模型共同命中 18 个目标。剩下 4 题里，只有千问命中 3 题，只有 DeepSeek 命中 1 题。千问在本批样本多命中 2 题，DeepSeek 的单页耗时中位数低约 0.67 秒。若业务看重漏点，建议先复核这 4 题，再扩大到其他场景验证。

这次包含 5 次新推理和 5 次历史实测复用。耗时与用量按原始请求逐页统计。样本只覆盖一个场景、两款模型，无法据此推断五款模型的总体排名。可下载[逐题记录与坐标](docs/pro/cloud-comparison.json)，或查看[指标复算测试](tests/test_distribution.py)。

## 自己跑一轮

| ① 选模型 | ② 选场景和样本 |
| :--- | :--- |
| [![选择云端模型](docs/pro/cloud31.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34) | [![同一网页匹配多个目标](docs/pro/cloud32.png)](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=34) |
| 在「开始评测」勾选千问和 DeepSeek | 选择人工浏览、快速模式，查看实际网页数与目标数 |

**③ 运行评测**　确认预算预估，开始云端评测。模型共用同一批网页和指令。相同请求可复用已完成的真实预测，报告区分新推理与缓存。

**④ 复核与导出**　在工作台查看结果，从场景和目标分组定位差异，回到截图看错例，下载 HTML 报告。在线体验受全站累计 10 元预留上限约束，超额会拦截新请求。额度不足时仍可打开交互报告，或使用浏览器本地推理。

### 可选模型

| 推理方式 | 模型与用途 |
| :--- | :--- |
| 云端视觉模型 | 千问 `qwen3.5-flash` · DeepSeek `deepseek-v4.1-flash-1017` · MiniMax `minimax-m4` · Kimi `kimi-k2.5` · GLM `glm-5.3-flash` |
| 浏览器本地 | Florence-2 Base、Base FT、Large FT，可直接在访客设备推理，首次需下载权重。另提供两种共用 Tesseract OCR 的匹配策略 |
| 本机独立复验 | GoClick 与 RapidOCR。冻结的 ScreenSpot-v2 40 题中分别命中 **29** 和 **15** 题，独立于上方云端样本。[复验结果](docs/evaluation/results.md) |

## 数据与评测协议

| 公开标注来源 | 网页场景 | 去重截图 | 可用目标 |
| :--- | :--- | ---: | ---: |
| [WebClick](https://huggingface.co/datasets/Machivelli/WebClick) | 日历操作、智能体浏览、人工浏览 | 453 | 1,631 |
| [ScreenSpot-v2](https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2) | 在线工具、电商购物、后台管理、社区论坛 | 132 | 132 |
| **正式题库** | **7 个场景** | **585** | **1,763** |

1. **先抽网页，再匹配元素。** 快速、标准、深入分别按场景取 5 张、15 张、全部可用截图，每页最多 5 个公开标注目标。因此深入模式普通定位最多测 1,557 题。自采截图与受控实验独立保存。
2. **保持同题。** 固定抽样编号、截图和目标指令。服务端校验图片摘要和题号，模型只接收题面。只对共同完成的样本比较命中率，运行失败单列。
3. **从坐标算到场景。** 预测点进入参考框即命中。逐题命中率按元素统计，网页等权先对同一页的目标取平均，再按网页汇总场景，最后对场景取平均，避免多标注页面主导成绩。

测量范围是截图上的单步定位。页面语义理解、多步任务完成率需要另外验证。[数据治理](docs/pro/webclick.md) · [评分协议](docs/pro/protocol.md) · [数据许可](docs/real.md)

## 工程实现

| 环节 | 实现与源码 |
| :--- | :--- |
| 评测前端 | [界面与报告](web/bank/pro.js) · [在线抽样与推理](web/bank/online.js) · GitHub Pages [部署仓库](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo) |
| 云端服务 | [CloudBase 函数](server/gui-lab-live/) 代理 CloseAI，密钥仅存服务端。PostgreSQL 管理请求预留和复用，服务端限制模型、题目和总预算。[部署与费用说明](server/README.md) |
| 本机工作台 | [FastAPI 与 SQLite](src/workbench/) 管理任务、缓存和历史记录。[数据流与 SQL](docs/pro/workflow26.md) |
| 评测方法 | [公开选题与评分](src/evaluation/) · [模型适配](src/inference/) · [历史实验产物](output/) |

项目复用 EvalScope 客户端、Playwright、RapidOCR 和开源视觉模型。自主实现截图与标注核验、同页多目标抽样、任务恢复、共同样本对比、网页等权计分和可离线复核的交互报告。[开源复用清单](docs/v3/contribution.md)

## 本地启动与开发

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
