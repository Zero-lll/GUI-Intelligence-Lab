# 启动、恢复与复验

当前 Windows 工作区运行 `.\start.cmd`，打开 [实验中心](http://127.0.0.1:8767/#6)。若端口已有服务，直接打开。服务仅绑定回环，Ctrl+C 停止前台实例。旧版 8765 可能仍占用，两个实例不要同时修改 V1 记录。仅在测试数据经授权时启用外部接口。归档报告不依赖模型常驻。

## 新目录
在解压目录运行 start.cmd 会在项目内准备 uv 和 Python 3.12 环境，首次需联网。启动后即可看已归档成绩，图像和重跑环境需另行恢复。只下载图像时不需下载权重。在同目录 PowerShell 中按需执行以下命令。

```powershell
$env:PYTHONUTF8=1
$py='.lab/Scripts/python.exe'
$uv='.venv/Scripts/uv.exe'
& $py restore_v3.py --images
& $py v3_controls.py
& $uv venv --python 3.12 .vision
& $uv pip install --python .vision/Scripts/python.exe -r vision-requirements.txt
& $uv venv --python 3.12 .click
& $uv pip install --python .click/Scripts/python.exe -r click-requirements.txt
& $py restore_v3.py --goclick --smol
& $py fetch_web.py
```

图像抓取按已知 ZIP 中央目录及 Range 读取，约 219 个候选文件，核验 CRC 和入选图 SHA256。受控题需要 Windows Chrome 和相同字体；渲染不一致会中止，勿手改哈希。GoClick 从固定提交仅取清单文件，在本机加载官方 Florence2 自定义模块前检查 SHA256。llama.cpp 的二进制和模型许可见 [V2 说明](../real.md)。若被防火墙或审批拦截，保留离线归档即可。

## 复算与测试

```powershell
& $py v3_checks.py
& $py v3_checks.py protocol
& $py v3_clean.py
& $py v3_browser.py
& $py v3_browser.py live
```

浏览器测试需启动工作台，live 会在当前 state 写新运行并真正执行一次 OCR。其余 V3 测试不调用商业模型。全量原始 OCR 留在采集机，压缩包仅保留选中点、匹配分、区域数和图像哈希。SQLite 文件在 output/v3/analytics.sqlite，docs/v3/analysis.sql 可直接用于 SQLite。paired 是 main 的嵌套子集，不可将两组求和。数据包不附环境、配置、凭据或受限原图。

## 可重复实验

在独立副本内，执行 `& $py run_v3.py --recompute` 进行批量实验。它优先使用已有诊断和 DOM 记录；需要全新推理时，先在新副本将 output/v3/diagnosis-results.json 及 dom.json 另存到备份位置。脚本会重新出具分析与报告，不在原归档上复跑。复用原答只做 SQL 与报告更新可在保存了 .v3/cache 的副本中运行 v3_analyze.py 和 v3_publish.py。数据下载、工具和权重只在恢复阶段需要网络，计算会长时间占用 CPU。历史缩略图/网页与 V1 原生上游复验命令见 README。
