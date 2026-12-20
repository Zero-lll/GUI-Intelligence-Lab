# GUI Intelligence Lab

[离线体验页](public/index.html) · 下载仓库并解压后，双击 public/index.html 即可浏览，无需安装环境。

## 先选模型，再选网页，最后看结果

给模型一张网页截图和一句指令，比如“找到订单 B 的退款按钮”。工作台检查模型指出的位置是否在目标控件内，按网页类型对照成绩，并可复核点错对象的案例。没有发生真实业务点击。

1. **选模型**。GoClick Base 做视觉定位，RapidOCR 是文字匹配基线，SmolVLM 256M 是轻量视觉语言模型。可以只看一个。选中 SmolVLM 后，自动使用三种方法都做过的 12 页，不能直接和百题总分比较。
2. **选网页与任务**。默认使用 ScreenSpot-v2 历史 100 页。也能看另抽的 40 页，筛选购物、论坛、工具或后台，分别看文字和图标定位。本机选择 SmolVLM 和自建网页后还可测文字读取、图标语义、状态、空间关系和目标存在。
3. **看结果**。有效坐标落在目标框内计 1 分，错误、无效和超时计 0 分。显示命中数、应评数、有效坐标、P50 / P95 和逐题记录。点击“业务错例”查看自建页面上的预测点。

|历史网页类型|页数|GoClick Base|RapidOCR|
|---|---:|---:|---:|
|电商购物|26|20/26|8/26|
|社区论坛|26|19/26|10/26|
|在线工具|26|20/26|8/26|
|后台管理|22|16/22|9/22|
|全部|100|75/100|35/100|

[原始运行记录](output/v3/runs.json) · [独立复验与局限](docs/evaluation/results.md)。12 页是百题的子集。另抽 40 页中购物占 30 页，后台仅 1 页，不能用单个案例比较业务优劣。所有耗时均来自对应本地批次。

### 如何接入其他视觉模型

- **无需密钥的离线评分**。打开 public/index.html，在第一步展开“用其他模型答题”，导出 30 道自建网页同名按钮题及 JSON 模板。用外部模型在自己的环境中作答，横纵坐标均为 0–1000，未答保留 null。填写真正的模型与版本名，按原题号导入，查看订单退款、后台权限、文件共享、社交回复和内容管理五类成绩。文件只在本页计算，不并入平台实测排名。不可向模型输入答案或预测叠加图。
- **本地实跑**。启动完整服务，选择“在本机评测”。需恢复模型、依赖和对应原图，无模型仍可浏览归档。高级评测和任务记录保留原有协议及重试入口。
- **云端小样本**。GPT-4.1 mini 和 Gemini 3.5 Flash-Lite 是仓库配置的候选，未验证当前账号可用性，没有预置实测分数。检查配置不调用供应商。仅在本地所有授权、凭据、素材、费用与账本条件均满足并再次确认后，才能对三张自建工单开发图发起可能付费的试测。预留金额不是实付金额，不能与公共网页成绩混排。详情见[配置说明](docs/engineering/operations.md)。

## 本地环境与复现

**Windows 本地版**　解压完整工程，在目录中双击 start.cmd 或运行 `.\start.cmd`。首次需要 Python、网络和可用的 Python 3.12 环境，启动脚本通过 uv 创建项目隔离环境。打开控制台实际打印的回环地址，默认从 8767 顺延，前台 Ctrl+C 停止。无密钥和模型仍可看归档及受控图。

**离线版**　解压 GUI-Lab-Pages.zip 后双击 index.html。独立快照无需 Python 或后端，不包含商业连接、第三方原图或任务启动。构建后也可以运行 `& .lab/Scripts/python.exe preview.py`，打开打印的子路径。未公开部署。手动发布时只将首页文件放入单独公开仓库的 public 目录，授权后参考 [手动工作流](docs/engineering/pages.yml.example)，不要公开整个工作区。回滚用上次核验通过的静态文件。

## 三分钟体验

实验数据 → 切换独立和历史样本 → 图标格 → 业务错例 → 同一目标切换 A/B → 敏感上限设零 → 导出选型单。真实 ScreenSpot-v2 复验 40 题，GoClick 29、RapidOCR 15。另有 30 对严格控制任务，GoClick 从 30 命中降至 28，发生两次错对象同动作。不同来源分开计分。OCR 路由、受控规则、模拟接口均单列。

## 复现和验证

在解压目录 PowerShell 操作。大型权重与受限原图默认不下载。使用项目带的版本清单。以下命令按需运行。

```powershell
$env:PYTHONUTF8=1
$py='.lab/Scripts/python.exe'
& $py selfcheck.py
& $py rescore.py
& $py master_report.py all
& $py master_tests.py
& $py commercial.py
& $py release.py pages
& $py master_browser.py
```

Chrome 浏览器测试需要本机已装 Google Chrome。自检对未恢复模型会输出 False。新包先运行一次 start.cmd。实际推理前按 [环境与权重](docs/v3/reproduce.md) 在新目录恢复图像、.vision、.click 和 GoClick；不需要 SmolVLM 时可省略 --smol。开发图与 V3 数据源相关的检查需恢复图片。兼容历史归档时不必再发布 V3 数据库。在服务运行中打开新建评测选择三个历史样本并取消缓存，或在第二个终端将 LAB_PORT 设为实际端口后运行 master_live.py，同时启动两种方法各三题。master_report.py all 在未带数据库的目录也会重建历史 SQLite 并对齐原有 13 组查询。工程包可通过 release.py 生成两份 ZIP，随后执行 verify_release.py 进行临时目录解压复核。更多复验见 [实验记录](docs/evaluation/results.md)。

[产品简报](docs/product/brief.md) · [冻结协议](docs/evaluation/protocol.md) · [运行与商业预检](docs/engineering/operations.md) · [质量验收](docs/qa/acceptance.md) · [演示与简历](docs/portfolio/demo.md) · [第三方致谢](docs/v3/contribution.md) · [数据许可](docs/real.md)

仅复用 EvalScope 的既有判定和客户端，CPU 推理仍走本地引擎。自建页面、跨行误选分析、协议保护与交互由本项目实现。来源许可和图片内容权利分开处理。不要把本机导出原答直接公开。
