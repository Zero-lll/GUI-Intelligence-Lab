# GUI Intelligence Lab

[离线体验页](public/index.html) · 下载仓库并解压后，双击 public/index.html 即可浏览，无需安装环境。

网页界面理解评测与模型选型工作台。先看真实网页，再检查受控页面上同名按钮的跨行误选，最后导出带约束的选型单。

![工作台](docs/portfolio/home.png)

**Windows 本地版**　解压完整工程，在目录中双击 start.cmd 或运行 `.\start.cmd`。首次需要 Python、网络和可用的 Python 3.12 环境，启动脚本通过 uv 创建项目隔离环境。打开控制台实际打印的回环地址，默认从 8767 顺延，前台 Ctrl+C 停止。无密钥和模型仍可看归档及受控图。开发机 [当前入口](http://127.0.0.1:8768/#6) 仅在本机运行时有效。

**离线版**　解压 GUI-Lab-Pages.zip 后双击 index.html。独立快照无需 Python 或后端，不包含商业连接、第三方原图或任务启动。构建后也可以运行 `& .lab/Scripts/python.exe preview.py`，打开打印的子路径。未公开部署。手动发布时只将首页文件放入单独公开仓库的 public 目录，授权后参考 [手动工作流](docs/engineering/pages.yml.example)，不要公开整个工作区。回滚用上次核验通过的静态文件。

## 三分钟体验

真实对照 → 切换独立和历史样本 → 图标格 → 业务错例 → 同一目标切换 A/B → 敏感上限设零 → 导出选型单。真实 ScreenSpot-v2 复验 40 题，GoClick 29、RapidOCR 15。另有 30 对严格控制任务，GoClick 从 30 命中降至 28，发生两次错对象同动作。不同来源分开计分。OCR 路由、受控规则、模拟接口均单列。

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
