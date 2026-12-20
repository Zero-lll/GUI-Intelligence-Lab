# GUI Intelligence Lab

**网页 GUI 理解评测与模型选型工作台** · [在线体验](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/) · [直接打开对比报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/#6/compare/examples) · [查看公开题库](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/#6/datasets)

同一张网页、同一句指令，哪些模型能准确找到目标？如果页面上有三个同名按钮，它们能点对指定订单的那一个吗？工作台把这两个问题拆成公开网页定位和受控对象消歧实验，让用户从场景得分回到单题证据。

## 在浏览器里实际跑一次

[打开新版工作台](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=29) → 保持默认勾选 → **下一步 · 选择场景** → **全部场景** → 样本量选 **试用 · 每场景 1 张** → **开始浏览器实测**。首次运行从本站加载约 8 MB 的 OCR 组件。完成后点逐题命中图，查看正确框和不同方法的落点。下载报告可以离线查看指标。刷新会清除在线测试记录。

![在线测试选题与评测配置](docs/pro/choose28.png)

![七个场景的浏览器实测，两种匹配策略共用 OCR 结果，小样本仅用于流程演示](docs/pro/result28.png)

浏览器版与本地版共用七个公开场景、题目、答案框和按网页抽样规则。网页截图按原尺寸转为 WebP，压缩可能影响识别精度。默认选人工浏览，每场景 15 张。浏览器按页运行英文 Tesseract OCR，用短语匹配和首词匹配两种策略预测落点，再与公开答案框比较。纯图标和语义指令是这两种策略的局限。自建网页和历史模型成绩均不参与现场计分。下载报告保留指标与坐标，原图复核请在工作台进行。

线上版复建需先按下文恢复两套公开数据，再运行 `python release.py pages` 和 `python hosted.py`，然后用 `python -m http.server 8937 --bind 127.0.0.1 --directory dist/hosted` 预览。另开终端运行 `python online_check.py` 可测试现场识别、落点和导出。依赖及许可见 [浏览器 OCR 说明](browser-ocr/NOTICE.txt)。

## 体验路径

| 版本 | 建议操作 | 数据范围 |
| --- | --- | --- |
| [GitHub Pages](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=29) | 选择方法与场景，现场 OCR，查看错例，导出报告 | 公开标注截图现场识别、归档实测 |
| [离线体验](public/index.html) | 下载仓库后双击 `public/index.html` | 只读归档与交互报告，无需网络和密钥 |
| 本地工作台 | 运行 `start.cmd`，恢复截图与推理环境，选择场景并提交任务 | 支持实际推理、队列、失败复核、同题比较与本机报告 |

## 本地公开基准评测流程

1. **配置**　直接勾选一个或多个模型，选择场景和评测能力。默认人工浏览，标准模式每场景 15 张。快速 5 张，深入取全部符合条件的网页。可用网页不足时全取。
2. **抽样**　按场景抽取不同网页，每页抽 1–5 个带答案框的目标。保存抽样编号、题号、输入配置和模型版本，同批模型共用题目。重新抽样可检验结论是否依赖某一批图。
3. **运行**　任务在本机排队，展示成功、失败和未处理数量。相同输入可复用推理缓存。RapidOCR 还能复用同图识别出的文字区域，对不同指令分别匹配。
4. **比较**　先取选中模型共同成功运行的题号。运行失败不算识别错误，成功返回但答案无效计错。报告区分逐题命中率和网页等权得分，部分交集只做描述性比较。
5. **复核**　按场景、控件或题号定位分歧，查看正确框与模型落点。在线实测显示公开网页的 WebP 版本，本地版使用恢复后的原图。下载的 HTML 可离线筛选、打印。

### 本机操作界面

![工作台，顶部为任务队列，下方按共同完成题比较已选模型](docs/pro/board26.png)

截图中的两个模型仅共同完成 18/54 道题。GoClick 运行失败的 36 题不进入这张对比表。该例说明为什么需要同时展示任务覆盖和命中率。

### 真实历史实验

![ScreenSpot-v2 独立复验报告及场景、控件类型和分歧图表](docs/pro/report26.png)

在冻结的 ScreenSpot-v2 独立复验集上，两种方法各完成相同的 40 题。GoClick 命中 **29/40**，RapidOCR 命中 **15/40**。其中双方都命中 13 题，仅 GoClick 命中 16 题，仅 RapidOCR 命中 2 题，两者都未中 9 题。差距为 35 个百分点，结论限于这批题和对应版本。[实验协议](docs/evaluation/protocol.md) · [原始指标](docs/evaluation/results.md)

## 数据集与数据库

| 公开标注来源 | 场景 | 可用截图 | 标注题 |
| --- | --- | ---: | ---: |
| [ScreenSpot-v2](https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2) | 后台管理、电商购物、社区论坛、在线工具 | 132 | 132 |
| [WebClick](https://huggingface.co/datasets/Machivelli/WebClick) | 日历操作、智能体浏览、人工浏览 | 453 | 1,631 |
| **合计** | **7 个场景** | **585** | **1,763** |

这是可用题库规模。普通定位七场景全选，标准模式覆盖 105 张图，深入模式覆盖 585 张图、最多 1,557 题。另有 40 张独立复验图只读，62 张后备图封存。自采网页留在本地参考区。公开批量评测只使用公开标注，测量单次定位，不执行真实业务操作。精细定位按目标框面积低于整图 0.2% 筛选。图标与文字专项仅开放给有相应类型标签的题库。[场景统计](docs/pro/catalog.json) · [WebClick 清洗规则](docs/pro/webclick.md)

工作台通过 FastAPI 读写本地 SQLite。默认数据库为 `state/pro/history.db`，使用 WAL 日志。每道题完成时在同一事务内写入作答记录和任务快照。数据库、模型、原始网页截图、个人配置和密钥不随仓库发布。

| 存储 | 内容与用途 |
| --- | --- |
| `jobs(id, snapshot)` | 任务标识与当前 JSON 快照，恢复进度、题号、模型配置和状态 |
| `attempts(seq, rid, sid, answer)` | 追加作答事件，按任务和题号追踪失败及重试 |
| `state/pro/batch-*.json` | 同批任务、抽样编号、能力、场景与配置指纹 |
| `output/master`、`output/pro` | 经筛选的历史实验、固定协议和受控样本，可离线复核 |

[数据流、SQL 示例与验收](docs/pro/workflow26.md) · [历史分析 SQL](docs/evaluation/metrics.sql)

## 本地启动与复现

Windows、Python 3.12。先在项目根目录运行 `start.cmd`，首次启动需联网安装依赖。打开控制台输出的地址，默认 [本机工作台](http://127.0.0.1:8768/#6)。未安装权重时可先查看历史示例。

在第二个 PowerShell 窗口执行以下命令，按需下载公开原图并准备 OCR 基线。下载前请查看上游使用条件。完成后在队列空闲时重启服务。

```powershell
$py = '.lab/Scripts/python.exe'
& $py fetch_web.py
& $py restore_v3.py --images
& $py webclick_import.py
& $py -m venv .vision
& .vision/Scripts/python.exe -m pip install -r vision-requirements.txt
```

[其他引擎与权重](docs/v3/reproduce.md) · [模型接入与预算](docs/pro/guide.md) · [第三方贡献](docs/v3/contribution.md) · [数据来源与许可](docs/real.md)

**已知限制**　GoClick 在当前 Windows 环境出现过权重加载崩溃，建议首次演示用历史报告，实跑优先用 RapidOCR。商业模型只验证过本地协议、凭据遮蔽和预算逻辑，未报告商业 API 实测成绩。线上版只在浏览器运行 OCR，不调用本地服务和商业模型。历史文档中的题量与导航对应当时版本，当前入口以本页为准。

## 技术与贡献

- 复用 EvalScope 的兼容模型客户端和已有判定逻辑，使用 FastAPI、SQLite、Playwright、RapidOCR 和本地视觉模型。模型本身由各上游项目提供。
- 本项目实现题库清洗与隔离、同图多目标采样、指纹校验、缓存与失败恢复、同题交集对比、网页等权报告、对象消歧实验和可交互离线发布。
- [核心选题](public_web.py) · [运行与持久化](pro_api.py) · [评分](pro_score.py) · [工作台与报告](bank/pro.js) · [打包](release.py)
