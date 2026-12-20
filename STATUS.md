# V27 浏览器现场识别

GitHub Pages 使用 hosted.py 和 bank/online.js，在浏览器加载 Tesseract.js 与英文权重。以调用者选中的受控图片现场推理，对比同图历史落点。公开网页、受控实验和商业接口分别说明。原离线快照保留。

# V26 交付记录

当前文档见 README.md。公开交付采用独立代码仓库与静态体验仓库。下方记录按版本保留，授权、端口、页面和数据规模均为各自阶段的快照。

# GUI Intelligence Lab · M4 交付状态

本机工作台 http://127.0.0.1:8768/#6 ，静态预览 http://127.0.0.1:8770/GUI-Intelligence-Lab/ 。仅本机可用，实际地址以启动输出为准。

- 1624220 已保留，回滚标签 v3-before-master-1624220。本机状态备份 .v3/pre-master。保留 V1–V3 记录，未更换模型权重。
- b5d4a1e 冻结独立 40 页，另 62 页封存。642b009 冻结业务任务和策略。4bd21d1 集成复验、队列、预检、评分与工作台。原答见 output/master，保留研究机原始 OCR，不导入公开体验。
- 已完成 15 份归档复评、独立验证、93 张业务页、拒绝、风险、三题路由、商业回环、静态与本机浏览器走查。V4 入口和产品路径见 README，开发贡献、明细和限制见 docs 下五组交付材料。11 组专项检查和 5 组隔离测试均通过，完整计数见 docs/qa/summary.txt。
- 恢复时先运行 selfcheck.py，缺失上游原图按 docs/v3/reproduce.md 恢复。无需重跑模型。若压缩包未通过验证，运行 release.py 再运行 verify_release.py，先检查 docs/qa 记录，再针对失败项修复。新命令统一使用 .lab/Scripts/python.exe。
- 禁用控件由系统保留人工确认，未授权任何商业支出、真实外发、远程推送或部署。高优先级证据缺口为不同网站模板、禁用状态和供应商真实能力。
V5 P0 已核对本地 4b18d6a、main fd4f2c8、向导 f97af79。仅在本机整合，保留 V4。正在构建八场景受控集，进行 LFM 小样本接入。
V5 P1 已接入四个本地引擎与五个云端适配，469 个文件指纹、1781 个任务条目。HF、ModelScope 在线目录实查返回。P1 原始预测逐行存档，完成后 pro_report.py 复算。
V5 P2 已完成 126 条 P1 记录和独立短指令 20 次实验。只读加载在 3 张图上输出一致，工作台 N021 重试命中。浏览器含旧版路径通过。原始及失败记录均在 output/pro。下一步复验本地与静态 ZIP。
V5 P3 操作、实验、性能与逐项验收见 docs/pro。Windows 新环境完成 122 包安装与历史回归。恢复命令为 pro_tests.py、pro_ab.py、release.py、verify_release.py。发布前核对 dist/SHA256SUMS.txt。此版仅本机交付。
V6 真实网页优先、按场景批量评测与可下载图表。实测缓存复算 72 条，Claude 三型号共享环境变量，7 个协议通过本机测试。没有新增云端调用或发布。
V7 已在现有进程导入 25 个站点并核对场景、图表、导出。原图仅保留本机，重建时保留 state/media 和 state/datasets。旧任务继续运行。
合并模型中心至开始评测，四项导航和旧链接兼容已通过 Chrome 检查。
模型对比实验报告已接入批次结果、单次结果与模型对比页。report_browser.py 已验证工作台 22 组、静态版 12 组及离线下载。pro_browser.py 本地和静态 Chrome 回归通过。40 题独立复验与 100 题历史集分开计分，未新增推理。
真实站点扩容已完成。新增 154 张，9 个场景可评测 311 张。scene_check.py browser 全量预览与单选、多选、翻页验证通过。恢复见 docs/pro/web-scenes.md。私人原图备份不得随公开包发布。
工作台主流程样板已通过 Chrome 回归。独立环境两题金融实测与主工作台两题缓存回放采用不同样本，不能合并评分。运行 workflow_browser.py 校验懒加载，scene_check.py browser 校验选题，report_browser.py 校验报告。
模型选择现为直接勾选的多选下拉栏。本地及静态版 Chrome 多尺寸回归通过，已核对 MiniCPM 恢复启用。
新建评测默认单选数据分析，标准六题。Chrome 已验证默认预览、手动多选及新建重置。
九场景已接入同页五目标定位，标准保留六题。RapidOCR 23/45，含 36 次复用同图文字区域重新匹配。数据分析同页实测 GoClick 3/5、RapidOCR 2/5。详见 docs/pro/web-scenes.md。
WebClick 新增 453 张、1631 题。全部可评测共 764 张、1978 题，另有 40 张只读。RapidOCR 公开三组抽测 7/15。详见 docs/pro/webclick.md。
## 公开题库切换 V16

正式批量评测改用 WebClick 三组与 ScreenSpot-v2 四组，默认人工浏览、每组标准六题。快速 23 页 35 题，标准 30 页 42 题，深入 585 页 1763 题。自采 179 张移至数据集末尾，只读，旧记录保留。独立复验 40 张仍隔离。旧九场景选题与金融试跑脚本的可选 pilot/cached 路径不再适用于当前版本。

本地 RapidOCR 标准批次 e94bfb5c080c89597a6b，ScreenSpot-v2 命中 8/24，WebClick 命中 8/18。39 次缓存，3 次新推理，零运行失败。离线报告 dist/public16.html。已验证 scene_check.py browser、elements_browser.py、webclick_check.py、workflow_browser.py 默认路径及离线切换。未推送。

财务候选 https://huggingface.co/datasets/s4um1l/accounting_grounding_v1 版本 79bc98b，52 份 targets 的截图为 2400×1788，未证实与标注坐标对齐。另 13 份 ground_truth 为空。数据分析候选 https://arxiv.org/abs/2611.27355 未找到可验证许可及完整测试图框下载。AI 创作未验证专用网页子集。均未纳入。
V17 场景页增加每页元素量上限，默认自动，保留原快速、标准和深入模式。WebClick 按同页标注优先抽样，ScreenSpot-v2 每页固定一题。element_limit_check.py 与 elements_browser.py 已通过，仅预览未启动新推理。
V18 元素量改为自动匹配，取消手动上限。旧版限制不再影响新选题。element_limit_check.py 与 elements_browser.py 已通过。
V19 样本量下新增评测能力下拉，默认控件定位。精细定位为本地筛选条件，目标框面积占比小于 0.2%，721 题。ScreenSpot-v2 支持文字 69 题、图标 63 题。预测导入移到更多工具。ability_check.py、scene_check.py browser、element_limit_check.py 通过。仅选题验证，未新增推理。
V20 网页抽样。新建与重新抽样生成随机编号，同一批所有模型按编号与页面哈希排名抽同题，刷新保持不变。快速每场景5页，标准30页，深入全页，每页1–5个目标。普通定位七组合计35/210/585页，深入1557题。旧接口不带 page_seed 时保留原题量协议。报告按页再按场景等权，独立网页假设下给出单项保守95% Hoeffding区间。RapidOCR 人工浏览快速验收 811ea09dd4c9770798a1，5页22题8中，网页等权35.7%，逐题36.4%，已复核离线报告 dist/page20.html。element_limit_check、ability_check、scene_check browser、webclick_check、elements_browser 已通过。
V21 评测页和数据集统一场景顺序，日历操作在首位，社区论坛在全部场景之前。保留人工浏览默认选中。scene_check.py browser 通过。
V22 标准改为每场景15页，普通定位全选105页，快速与深入不变。四项旧任务状态均为已停止后更新服务。element_limit_check 与 ability_check 已通过。
V23 模型对比默认打开最近批次，可勾选模型或只看已作答模型。按协议和题号匹配，排除运行失败与未处理，无效答案仍计错。部分样本单独标注且不推断整组。历史对比在 #6/compare/examples。Chrome 实测最近四模型、同题交集、移动端、离线报告、历史示例和按需加载通过。GoClick 与 RapidOCR 共同 18/54，分别命中 14 与 9。验收文件 .v3/check23.py 适用于本次批次。
V24 工作台沿用 #6/compare，顶部汇总本机三处任务队列，前台每4秒刷新，暂停对比快照时仍更新队列。最近批次与历史示例保留。workbench_check.py 真实空队列与浏览器模拟任务更新、移动布局通过，未新增评测。
V25 数据集页移除评测所选场景与导出清单，保留筛选、翻页与答案框，scene_check.py browser 与 webclick_check.py 通过。

## GitHub Pages · 七场景公开网页实测

公开页面使用 585 张同尺寸 WebP 和 1,763 条公开标注。抽样遵循 pages-v1，按页执行 OCR。运行 python online_check.py 可验证七场景选题、现场识别、答案框与下载。线上版本不加载个人数据和模型权重。

## 浏览器视觉推理 · Pages 2a3932b

公网 Chrome W037 单题 Base FT 命中，Base 未命中。相同构建本机浏览器七场景各抽一页共 12 题，两者分别命中 1 和 0，仅用于流程检查。Large FT 本地浏览器 W037 命中。运行 vision_check.py 复验，组件需首次下载。

## Pages ca2a700 · 云端五模型七场景
CloudBase 事件函数与 PostgreSQL 预留账本已启用。模型和题号白名单固定，费用及复测说明见 server/README.md。

## Pages 6527c0d · 多网页与多目标评测
全量题库按页匹配最多五题，云端 v3 按题号集缓存，预留合并各版账本。上线配置和复测入口见 server/README.md。

## Pages 22915ff · 交互对比报告
报告增加逐页差值、领先页数、定位错误构成、分歧截图、按页耗时与用量。示例复用实测记录，未新增推理。
