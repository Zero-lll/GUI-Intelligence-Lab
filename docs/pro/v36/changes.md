# V36 · 从同题分数到复验名单

[返回项目](../../../README.md) · [桌面](desktop.png) · [手机](mobile.png) · [无共同页](empty36.png) · [选型单](example.json)

本地验收日期为 2026-12-22（UTC+8）。Windows、Python 3.12.16、Node 24.24.0、Chrome、Playwright。源码基线 7b588e88。旧版报告保留在[独立演示仓库](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo/tree/aa104b9)。查看 V36 历史报告不消耗推理额度。

## 快速复验

在仓库根目录操作，前四条只需 Python 标准库。打开生成的 comparison.html，点击「导出选型单」，把最后一条的样例路径换成下载文件即可核对同批数据和排序。导出内容使用全批次，图表筛选不改变决策分母。复算器仅接受这批冻结实验。

```powershell
python lab.py build
python scripts/release/measure.py
python scripts/release/review.py
python scripts/release/replay_choice.py docs/pro/v36/example.json
```

[报告构建器](../../../scripts/release/report_sample.py)与在线版复用 [experiment](../../../web/bank/pro.js)。原始请求见 [requests35](../requests35.json)，原版结果见 [five-models](../five-models.json)。复算写到 dist/review36，不覆盖二者。原版与复算的 five-models.json SHA-256 均为 `4f8df97228c5c963b1a89875541135a0c1555ec293ce524dd80ce0e407225a8e`。audit.json 包含三次失败的模型位置、每页目标状态、剔除结果和模型两两配对。没有图片时以坐标复核，仍可看[归档截图](../evidence.png)。若已有独立 Pages 仓库的本地副本，添加 `--assets ../GUI-Intelligence-Lab-Demo`，按清单核验后嵌入 7 张图。

## 证据与主要取舍

| 过去的风险 | 本轮路径及证据 | 仍有的限制 |
|---|---|---|
| 先展示共同样本，首轮失败被忽略 | 首屏显示首轮交付、请求完成、有效坐标、共同命中、场景等权。展开逐页记录查模型、原始返回时间、题号和来源 | 缓存的原始时间与复用时间不同。失败发生时刻未保留，以场景内序号说明补测顺序 |
| 空集合求平均触发 StatisticsError | [评分](../../../scripts/release/measure.py)在缺场景时返回缺失列表和空等权分。全失败时保留流水，显示无人达标 | 缺失不能解释成风险为零 |
| 单个平均分掩盖业务变化 | [敏感性分析](../../../scripts/release/review.py)在完整样本外单列逐场景剔除。两候选按页 1 胜、5 平、1 负。只去论坛或在线工具会出现相反顺序 | 探索性观察，不据此删样本 |
| 模型错误与服务错误混记 | [调用](../../../server/gui-lab-live/index.js)、[解析](../../../server/gui-lab-live/pages.js)、[队列](../../../web/bank/online.js)保留安全类别，区分超时、网络、拒答、格式错误、漏目标、非法坐标、图外、框外和命中。轮询事件追加，失败不自动重扣。复测另起任务 | 历史只有解析后结果。旧失败为 unknown_failure，旧缺点为 unknown_output，不能反推责任 |
| 旧版缓存掩盖首次构建失败 | [hosted](../../../scripts/release/hosted.py)先生成和校验图片，再组装报告。入口来自 release.py 的 dist/pages、bank/online.js 和 pro.js。本机 FastAPI 的 /review36 使用同一报告生成器 | public/index.html 为历史归档，不会随源码自动改变 |
| 框外点可能是等价入口 | [W196 记录](W196.json)保留待确认状态、来源、版本与审批。页面里填写的意见只进入 JSON，不改分 | 正式改标须先验证权限、对象和最终状态，再审批新标注版本，冻结旧版并对所有模型统一复算 |

### 五模型归档

| 输入范围 | 模型页记录 | 缓存 | 非缓存 | 完成 | 请求失败 | 运行跳过 |
|---|---:|---:|---:|---:|---:|---:|
| 首轮 7 页 16 目标，抽样号 32 | 35 | 4 | 31 | 33 | 2 | 0 |
| 补测 3 页 | 15 | 4 | 11 | 14 | 1 | 0 |
| 全档 | 50 | 8 | 42 | 47 | 3 | 0 |

日历 #1 MiniMax 失败，#2 千问复用了失败记录，#3 全员返回。电商 #1 千问失败，#2 全员返回。其他五个场景保留首轮。首轮共同完成的只是 5 页 10 题。另取的共同集是 7 页 16 题，按页排除 3 张不齐的页面，不覆盖原首轮。前后交集 10 题，另 6 题变化。完整命中矩阵与失败来源见[导出数据](example.json)。当前真实请求 0；无法从非缓存条数推断实际计费次数。

- 千问日历 #3 完成但 0/5 有效点；GLM 共同集 16/16 有效，10 个小目标全未中。两者均缺原始文本。只允许把坐标格式和缩放当排查假设。
- [固定合成响应](parser-fixtures.json)对照基线 7b588e88 与当前解析器，6 例期望包括 1 个应拒绝的右边界。原解析正确 4/6，指定单位和尺寸后 6/6。1200×800 的 (600,200) 和 2400×1600 的 (1200,400) 应还原为 (500,250) 千分坐标。2 例差异来自适配器，真实模型改善未验证。线上协议仍使用历史千分制与小数兼容策略，不擅自推断像素单位。更换协议必须升级缓存版本。
- W196 左侧为原答案。右侧链接与之等价性未验证。受控实验用两个角色、两种入口语义、左右点击 8 次，加 1 次小按钮和 1 次放弃，共 10 次脚本动作，0 次断言失败、0 跳过。[记录](tasks.json)仅代表沙盒行为，不能修改公开基准成绩。
- 共同集计算原始整页请求 P50、最近秩 P90 和总 Token / 命中，失败不计入共同集耗时。缓存等待与整批等待只在新运行时计时。计费函数要求每次非缓存尝试（含失败与重试）有账单凭证和分值；没有命中只展示合计费用，不除零。历史真实账单、端到端等待和新模型效果均未验证。

### 复验方案与预算

[清单生成器](../../../scripts/release/plan36.py)按场景分层，使用公开摘要和抽样号排序，可用 --scenes 选场景、--size small 或 normal 控制大小。冻结输入尺寸、原图与 WebP 摘要、题号、指令、目标框、版本、参数、提示模板摘要和预算。仅生成清单，不执行。以下数值单位为分，均为模拟预算上限，不是花费授权。

```powershell
python scripts/release/plan36.py --n 5 --budget 0 --out dist/blocked.json
python scripts/release/plan36.py --n 5 --budget 2170 --out dist/new.json
python scripts/release/plan36.py --mode repeat --n 1 --repeats 3 --budget 1302 --out dist/repeat.json
python scripts/release/plan36.py --n 5 --arm single --budget 20000 --out dist/single.json
python scripts/release/plan36.py --n 5 --arm zh --budget 2170 --out dist/zh.json
```

第一条应非零退出，保留报价。最后一条缺审核译文时也应阻止，--translations 接受题号到已审核译文的 JSON。新页排除 requests35 中全部 10 张图，共 35 页 × 5 模型 = 175 次，按每页 3、1、25、8、25 分预留 2170 分。未验证训练集或跨站独立性。固定首轮 7 页重复 3 次检验稳定性，需隔离缓存、控制版本和轮换顺序。中文对英文固定合并方式，单题对合并固定英文，均锁定相同网页与目标；这些对照尚未实际调用。不得拿缓存当重复推理。

按同页计算两模型命中率差，再在场景内平均。至少 30 页且每场景至少 2 页才启用 2,000 次场景内配对网页重采样，报告差值百分位区间。该阈值是工程策略，不能保证统计功效。本轮每场景只有 1 页，不报区间，也不作显著性断言。

## 试用与验收

沿用[三个试用任务](../../product/brief.md#三个试用任务)。对照组用旧版五模型表格和错例，实验组使用本地 V36。随机分配旧版或新版优先，记录顺序；两角色分别计数。产品角色在 90 秒内按实时门槛选两款，说明两个 16 的区别并导出理由；算法角色复核千问日历、W196，指出缺失证据并复算候选。旧版允许手填同字段表格。两版均保留超时和失败。

匿名编号仅在本地使用。依次填角色 product / algorithm、old / new、耗时秒、分母解释正确、错例复核成功、理由充分、完成任务。后四项用 0 或 1。理由充分要求列出准入条件、候选证据与一个复验限制。真人用 `python scripts/experiments/trial36.py --record 编号 角色 版本 秒数 分母 复核 理由 完成`，无参数汇总；--sample 只读合成样例，不写真人文件。样例每角色 1 对、两版用时相同，不能推断提升。真人 0 对，耗时和各成功率未验证。各项计数除以同角色完整对数，未配对数量单列，不丢弃记录。

安装本机依赖后在干净副本验证。下面的 LAB_ARCHIVE_WEB 指向已授权且包含 web 与许可文件的演示副本。没有该副本时按[原操作说明](../../guide.md)恢复公开数据。浏览器检查会拦截模型网关，勿加 --live。

```powershell
python -m unittest discover -s tests
node server/parse.test.js
node server/diagnostic.test.js
python lab.py run pro_tests
python lab.py run release
python lab.py run local_review_check
python tests/browser/task_sandbox.py
python tests/browser/decision_check.py dist/review36/comparison.html dist/evidence
$env:LAB_ARCHIVE_WEB = (Resolve-Path ../GUI-Intelligence-Lab-Demo).Path
python lab.py run hosted
python lab.py run accept36
```

accept36 运行 report_check、cloud_check 正常及单故障分支，再回放首轮 35 条，核对浏览器、HTML、JSON 和 Python 的逐题一致性，最后模拟两次超时。旧预期错误注入见 [test_review.py](../../../tests/test_review.py)。[无密钥 CI](../../../.github/workflows/review.yml)覆盖小包路径，运行全量浏览器验收还需本地公开图片。

## 本地验收结果

| 类别 | 输入及对照 | 结果 | 异常和跳过 |
|---|---|---|---|
| 基线和本轮 | 7b588e88 原有 4 项单元测试，本轮 15 项 | 两轮分别 4/4、15/15 通过，包含把预期命中改成 15 的反例 | 测试失败 0、跳过 0；反例按预期被拒绝 |
| 归档复算 | 首轮 35 条请求、5 张共同页、10 题 | 浏览器逐题对象与 Python 相等，离线 HTML 再导出的记录与在线页相等 | 2 次历史失败保留，0 条跳过 |
| 模拟云端 | 每组 2 模型、5 页、22 目标，10 次调用 | 正常 10/10 完成，故障组 9/10 完成并保留 4 页 19 题 | 注入 1 次失败，整页 3 题不进入共同集。另有 2/2 模拟超时，0 页可比，仍能导出。无静默跳过 |
| 模拟服务 | 7 项网关用例含网络、超时、拒答、空响应、解析、成功、限额 | 7/7 断言通过，缓存不重扣，限额下调用数为 0 | 0 项失败、0 跳过。未连接供应商 |
| 生成与浏览 | 原只读包、本机包、585 张 WebP、报告入口、390 px 窄屏、离线点击复核 | 分别生成 1 和 505 个包内文件，解包校验通过；两种入口同一渲染器 | 未验证其他浏览器、远程部署与真实设备 |
| 新实验计划 | 英文 35 页 81 题，合并与逐题、固定 7 页重复 3 次、中文与零预算 | 预计 175、405、105 次请求，预留 2170、5022、1302 分 | 中文缺 81 条审核译文及零预算两组按设计阻止。5 份计划均未发起推理 |

日志中旧测试的 `PASS False` 表示 `live=False`，即模拟模式的断言通过。页面显示的模拟金额和速度不作为模型证据。真实推理、实际扣费、真人试用、第三方入口功能等价均未验证。本轮没有观察到归档模型能力变化。

## V36 公网验收

[Pages 发布记录](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo/actions/runs/50940822324) · [源码首次验收](https://github.com/Zero-lll/GUI-Intelligence-Lab/actions/runs/50940861718) · [保留的 V35 报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison-v35.html)

- Pages 版本 `545b295`，云函数沿用原配置，仅更新代码。浏览器通过真实状态接口核对预估，没有发起新推理。默认双模型人工浏览在验收时快速模式 5 页 22 个目标，预计全部复用。标准模式 15 页 59 个目标，预留 0.40 元超过当时剩余 0.29 元，提交被拦截。额度和缓存会变化。
- 公网报告验证导出、权重变化、无候选、复核标记和 390 px 布局。首次在断网状态刷新公网 URL 失败，脚本现仅在公网刷新前恢复网络，本地文件仍断网刷新。两种路径均复测通过。公网地址不保证离线重载。

## 同步与回退

源码仓库与 [Pages 仓库](https://github.com/Zero-lll/GUI-Intelligence-Lab-Demo)分离。发布前先对比 .workbench/dist/hosted 的 index.html、comparison.html、web 摘要与许可，保留演示仓库的 .nojekyll、pair.html、video.html 和 media。云函数单独审核、测试和发布，不带入服务端凭据。在线入口为[工作台](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/?v=36)和[选型报告](https://zero-lll.github.io/GUI-Intelligence-Lab-Demo/comparison.html?v=36)。

回退可在旧版独立工作树执行 `git worktree add --detach ../lab-before-v36 7b588e88`，在其中重新构建。勿覆盖当前工作目录、模型、状态库、冻结档案或预留账本。还原线上版本另需发布授权。

## 默认双模型公网复测（2026-12-22）

人工浏览，抽样 32，标准 15 张、59 个目标，按页面和模型合并为 30 次请求。保留此前所有失败和预留，复测仅归档指定的千问异常记录，沿用其余 29 条成功结果。每次重新请求都经过原预算锁。四次新增千问请求累计预留 4 分，实际账单未核实。

| 运行 | 结果 | 解释 |
| --- | --- | --- |
| 旧版 | 76.6 秒，14/15 页、54/59 题 | 10 缓存、19 新成功、1 次解析失败 |
| 首次并发 | 3/30 请求返回，27 次网络错误 | 缓存突发也需限速，改为 4 个并行任务、启动间隔 440 ms、网络错误最多重试 2 次 |
| 限速后排查 | 千问分别出现重复题号、解析失败、5 个无效坐标 | 三次均保留记录。不可把请求完成当成坐标有效 |
| 最终复测 | 17.211 秒，30/30 完成，15/15 页，59/59 题，网络重试 0 | 千问 1 次新推理 4236 ms、1570 Token，原异常页 5/5 命中。全批 DeepSeek 48/59，千问 56/59 |

千问多目标请求改用带题号的框和 JSON 输出，适配器支持同类型数字字符串，拒绝混合类型、重复题号和无法对齐的输出。之前的原响应不可用，无法证明历史失败根因。最终结果混用新旧协议，限于功能验收。下载后离线核对 15 张图片、逐题坐标判分、分歧题和 390 px 布局。

速度对照另用原批次 30 条请求的等待时间作为模拟延迟，固定 10 个缓存任务与 20 个新任务、合成返回，旧调度 74.6 秒，新调度 24.3 秒。未验证全新题的真实加速倍数。回归入口为 `node server/queue.test.js`（较短模拟延迟）、`node server/parse.test.js` 和 `node server/diagnostic.test.js`。回退前端可从 Pages 仓库 545b295 恢复 index.html，云函数代码基线为源码仓库 9d0817a，保留当前账本和归档。
