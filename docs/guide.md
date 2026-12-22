> [返回首页](../README.md) · 先在仓库根目录运行 `python lab.py build`，历史脚本命令均在 `.workbench/` 下执行。

# GUI Intelligence Lab

**网页 GUI 理解评测与模型选型工作台** · [在线体验](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/) · [直接打开对比报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html) · [查看公开题库](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=36#6/datasets)

同一张网页、同一句指令，哪些模型能准确找到目标？如果页面上有三个同名按钮，它们能点对指定订单的那一个吗？工作台把这两个问题拆成公开网页定位和受控对象消歧实验，让用户从场景得分回到单题证据。

## 历史双模型示例

[打开历史交互报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/pair.html) · 5 张 WebClick 人工浏览网页，22 个目标。千问和 DeepSeek 共同命中 18 题。点击 4 道分歧题，可以查看同一截图上的目标框和两款模型的落点。抽样编号 32，结果仅供样本复核。

![同题对比摘要与逐题复核](../docs/pro/report34.png)

网页等权得分先按页平均，再按场景平均。逐题命中率按目标统计。耗时和 Token 用量按网页去重。示例由已验证的[实测记录](../docs/pro/cloud-comparison.json)和公开截图构建，无需调用模型。新版五模型报告构建后运行 python report_check.py 可断网验证内嵌证据、筛选和移动端宽度。

## 在云端对比五个模型

[进入工作台](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=36) → 勾选 DeepSeek、千问、MiniMax、Kimi、GLM 中的一款或多款 → 选择场景 → 开始云端评测 → 在报告中复核落点、下载结果。建议先选人工浏览和快速模式，查看多目标落点。

![云端模型选择](../docs/pro/cloud31.png)

![云端多目标抽样](../docs/pro/cloud32.png)

云端和浏览器本地模式共用公开题库及抽样规则。默认标准模式每场景 15 张，快速 5 张，深入模式全量。每页按标注自动匹配 1 到 5 个不同目标，先按能力过滤，再使用抽样编号排序。首次抽样编号为 32，重新抽样可换一批图。七场景默认控件定位标准抽样共 105 张、229 个目标。深入模式 585 张、1,557 个目标，剩余标注可在重新抽样时入选。

每个云端模型每页一次请求，按题号返回独立坐标。仅比较所有参评模型都成功完成的网页。有效响应中的缺答计错。新推理与复用次数分开显示。同一页多目标联合提示与历史单题提示不同，分开缓存，勿将两种协议直接混合排名。完整批次同时报告网页等权成绩和按元素的命中率。

全站累计预留上限 10 元。启动前计算缓存和新请求预留，超额时保留原选题并提示调整。浏览器本地模式不消耗云端预算。预留为项目估算，实际支出以供应商账单为准。[云函数与预算说明](../server/README.md)

## 浏览器本地推理

[打开在线工作台](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=36) → 切换到 **浏览器本地推理** → 勾选 **Florence-2 Base FT** 与 **Florence-2 Base** → 选择一个场景 → 样本量选 **试用 · 每场景 1 张** → **开始浏览器实测**。完成后点逐题命中图，查看公开答案框和模型落点。下载报告可以离线查看指标。刷新会清除本次测试记录。

![浏览器视觉模型选择](../docs/pro/vision30.png)

| 可选项 | 推理方式 | 首次权重下载约 |
|---|---|---:|
| [Florence-2 Base FT](https://huggingface.co/onnx-community/Florence-2-base-ft) | 微调权重，直接从截图和英文指令生成区域 | 278 MB |
| [Florence-2 Base](https://huggingface.co/onnx-community/Florence-2-base) | 基础权重，同一视觉定位任务 | 278 MB |
| [Florence-2 Large FT](https://huggingface.co/onnx-community/Florence-2-large-ft) | 更大的微调版本，推荐内存充足的电脑 | 833 MB |
| Tesseract 短语匹配、首词匹配 | 同一个英文 OCR 的两种基线策略 | 合计约 8 MB（含组件） |

三个视觉模型属于同一系列，各自加载独立 Q8 权重。初次还需加载约 23 MB 的 Transformers.js 与 ONNX Runtime Web 运行环境。权重来自 Hugging Face，需能访问其文件服务。浏览器可能复用下载缓存。无需密钥或付费 API。推荐电脑 Chrome，网络和内存不足时可单选 OCR。首次默认勾选 Base FT 与短语基线。选全场景或标准样本前建议先跑一张，整批推理可能需要较长时间。

### 如何保证同题对比

- 所选模型依次使用同一批公开网页和题目，按网页复用视觉特征。推理线程仅接收图片和题目。Florence-2 使用开放词汇检测，去掉英文开头的操作动词后预测区域。取首个矩形或多边形外接框中心，映射回截图坐标，再由评分器与公开框比对。
- 模型返回无有效区域计为缺答。运行失败、停止和超时导致的未完成网页排除在共同计分范围外。耗时不含加载权重，视觉模型首题包含当页图像编码，OCR 同页耗时均摊。小样本不用于推断模型总体排名。
- 这些通用视觉模型没有针对本项目调优，可能预测整页或错误区域。七个场景测量的是单次静态定位，不代表真实操作成功率。

![在线测试选题与评测配置](../docs/pro/choose28.png)

![七个场景的浏览器实测，两种匹配策略共用 OCR 结果，小样本仅用于流程演示](../docs/pro/result28.png)

浏览器版与本地版共用七个公开场景、题目、答案框和按网页抽样规则。网页截图按原尺寸转为 WebP，压缩可能影响识别精度。默认选人工浏览，每场景 15 张。浏览器按页运行英文 Tesseract OCR，用短语匹配和首词匹配两种策略预测落点，再与公开答案框比较。纯图标和语义指令是这两种策略的局限。自建网页和历史模型成绩均不参与现场计分。线上报告导出保留指标和坐标，另尝试内嵌前 20 张公开截图。

线上版复建在 `.workbench/` 中执行，需先按下文恢复两套公开数据，再运行 `python release.py pages` 和 `python hosted.py`，然后用 `python -m http.server 8937 --bind 127.0.0.1 --directory dist/hosted` 预览。另开终端运行 `python online_check.py` 可测试现场识别、落点和导出。运行 `python vision_check.py` 可在本地预览站点对 W037 做双模型浏览器实测，首次下载约 580 MB。依赖及许可见 [视觉模型组件](../web/browser-vlm/NOTICE.txt) 和 [浏览器 OCR 说明](../web/browser-ocr/NOTICE.txt)。

## 体验路径

| 版本 | 建议操作 | 数据范围 |
| --- | --- | --- |
| [GitHub Pages](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=36) | 选择云端模型与场景，或在浏览器运行视觉模型和 OCR，查看错例，导出报告 | 公开标注截图现场识别、归档实测 |
| [离线体验](../public/index.html) | 下载仓库后双击 `public/index.html` | 只读归档与交互报告，无需网络和密钥 |
| 本地工作台 | 运行 `start.cmd`，恢复截图与推理环境，选择场景并提交任务 | 支持实际推理、队列、失败复核、同题比较与本机报告 |

## 本地公开基准评测流程

1. **配置**　直接勾选一个或多个模型，选择场景和评测能力。默认人工浏览，标准模式每场景 15 张。快速 5 张，深入取全部符合条件的网页。可用网页不足时全取。
2. **抽样**　按场景抽取不同网页，每页抽 1–5 个带答案框的目标。保存抽样编号、题号、输入配置和模型版本，同批模型共用题目。重新抽样可检验结论是否依赖某一批图。
3. **运行**　任务在本机排队，展示成功、失败和未处理数量。相同输入可复用推理缓存。RapidOCR 还能复用同图识别出的文字区域，对不同指令分别匹配。
4. **比较**　先取选中模型共同成功运行的题号。运行失败不算识别错误，成功返回但答案无效计错。报告区分逐题命中率和网页等权得分，部分交集只做描述性比较。
5. **复核**　按场景、控件或题号定位分歧，查看正确框与模型落点。在线实测显示公开网页的 WebP 版本，本地版使用恢复后的原图。下载的 HTML 可离线筛选、打印。

### 本机操作界面

![工作台，顶部为任务队列，下方按共同完成题比较已选模型](../docs/pro/board26.png)

截图中的两个模型仅共同完成 18/54 道题。GoClick 运行失败的 36 题不进入这张对比表。该例说明为什么需要同时展示任务覆盖和命中率。

### 真实历史实验

![ScreenSpot-v2 独立复验报告及场景、控件类型和分歧图表](../docs/pro/report26.png)

在冻结的 ScreenSpot-v2 独立复验集上，两种方法各完成相同的 40 题。GoClick 命中 **29/40**，RapidOCR 命中 **15/40**。其中双方都命中 13 题，仅 GoClick 命中 16 题，仅 RapidOCR 命中 2 题，两者都未中 9 题。差距为 35 个百分点，结论限于这批题和对应版本。[实验协议](../docs/evaluation/protocol.md) · [原始指标](../docs/evaluation/results.md)

## 数据集与数据库

| 公开标注来源 | 场景 | 可用截图 | 标注题 |
| --- | --- | ---: | ---: |
| [ScreenSpot-v2](https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2) | 后台管理、电商购物、社区论坛、在线工具 | 132 | 132 |
| [WebClick](https://huggingface.co/datasets/Machivelli/WebClick) | 日历操作、智能体浏览、人工浏览 | 453 | 1,631 |
| **合计** | **7 个场景** | **585** | **1,763** |

这是可用题库规模。普通定位七场景全选，标准模式覆盖 105 张图，深入模式覆盖 585 张图、最多 1,557 题。另有 40 张独立复验图只读，62 张后备图封存。自采网页留在本地参考区。公开批量评测只使用公开标注，测量单次定位，不执行真实业务操作。精细定位按目标框面积低于整图 0.2% 筛选。图标与文字专项仅开放给有相应类型标签的题库。[场景统计](../docs/pro/catalog.json) · [WebClick 清洗规则](../docs/pro/webclick.md)

工作台通过 FastAPI 读写本地 SQLite。默认数据库为 `state/pro/history.db`，使用 WAL 日志。每道题完成时在同一事务内写入作答记录和任务快照。数据库、模型、原始网页截图、个人配置和密钥不随仓库发布。

| 存储 | 内容与用途 |
| --- | --- |
| `jobs(id, snapshot)` | 任务标识与当前 JSON 快照，恢复进度、题号、模型配置和状态 |
| `attempts(seq, rid, sid, answer)` | 追加作答事件，按任务和题号追踪失败及重试 |
| `state/pro/batch-*.json` | 同批任务、抽样编号、能力、场景与配置指纹 |
| `output/master`、`output/pro` | 经筛选的历史实验、固定协议和受控样本，可离线复核 |

[数据流、SQL 示例与验收](../docs/pro/workflow26.md) · [历史分析 SQL](../docs/evaluation/metrics.sql)

## 本地启动与复现

Windows、Python 3.12。先在项目根目录运行 `start.cmd`，首次启动需联网安装依赖。打开控制台输出的地址，默认 [本机工作台](http://127.0.0.1:8768/#6)。未安装权重时可先查看历史示例。

在第二个 PowerShell 窗口先执行 `cd .workbench`，再执行以下命令，按需下载公开原图并准备 OCR 基线。下载前请查看上游使用条件。完成后在队列空闲时重启服务。

```powershell
$py = '.lab/Scripts/python.exe'
& $py fetch_web.py
& $py restore_v3.py --images
& $py webclick_import.py
& $py -m venv .vision
& .vision/Scripts/python.exe -m pip install -r vision-requirements.txt
```

[其他引擎与权重](../docs/v3/reproduce.md) · [模型接入与预算](../docs/pro/guide.md) · [第三方贡献](../docs/v3/contribution.md) · [数据来源与许可](../docs/real.md)

**已知限制**　GoClick 在当前 Windows 环境出现过权重加载崩溃，建议首次演示用历史报告，实跑优先用 RapidOCR。原本地商业接口的模拟测试与线上真实请求分开记录。云端体验通过服务端调用 CloseAI，浏览器本地模式仅在访客设备上推理。历史文档中的题量与导航对应当时版本，当前入口以本页为准。

## 技术与贡献

- 复用 EvalScope 的兼容模型客户端和已有判定逻辑，使用 FastAPI、SQLite、Playwright、RapidOCR 和本地视觉模型。模型本身由各上游项目提供。
- 本项目实现题库清洗与隔离、同图多目标采样、指纹校验、缓存与失败恢复、同题交集对比、网页等权报告、对象消歧实验和可交互离线发布。
- [核心选题](../src/evaluation/public_web.py) · [运行与持久化](../src/workbench/pro_api.py) · [评分](../src/evaluation/pro_score.py) · [工作台与报告](../web/bank/pro.js) · [打包](../scripts/release/release.py)
