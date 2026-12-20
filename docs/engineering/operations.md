# 运行与授权边界

浏览器 → FastAPI 回环服务 → 原 jobs 单队列 → v3_batch 子进程 → 原答缓存及 state/v3 任务 → EvalScope 边界判定 → 切片与选型。批次 JSON 原子替换，发布端按冻结文件构建 SQLite 派生表和只读静态快照。没有第二套在线调度服务。模型、来源、种子、哈希与规则分别保存在任务和协议中。run.id × 题号唯一，每个运行绑定模型版本。attempts 保存提交时间及判定，重试前的失败记录进 previous。V3 一图五问按一次请求计费。商业预留单独按渠道与素材去重。复核以对比组合和题号为键，追加版本，独立于机器原判。

## 恢复

- 启动前检查剩余空间，模型和第三方图像按需恢复。端口从 LAB_PORT 或 8767 开始，健康标识包含工作目录和状态目录，冲突时顺延。只运行一个写入实例，不要同时使用遗留页面启动任务。开发机的早期服务保留。前台 Ctrl+C 停止。浏览器关闭不会取消任务。
- 停止后已派发请求可能结束。异常退出后重新启动，界面选择继续，已落盘题跳过；外部受理不明禁止自动补发。存储异常先腾出空间，保留 state 备份并检查最近一次已提交 JSON。磁盘硬故障、文件被手工破坏和多个外部写入进程不在保证范围。
- 保留旧 V3 分析库不改表，增量 analytics.db 可从 JSON 重建。reviews.db 使用短事务、WAL、5 秒等锁；现有非空 0 版迁移前备份，数据库副本已测试。退回旧版请在新目录检出 v3-before-master-1624220，并从停服备份还原 state。不得用旧备份覆盖新增记录。商业账本绝不能回滚或删除后重发。首轮中断定位见 STATUS.md。
- 自定义导入仅支持 JSON 和已注册图，限制 4 MiB 与 100 页，拒收上传压缩包、任意路径和新图片。生成的 ZIP 独立校验清单及散列。复核意见只在本机持久化，导出的本地报告可能含题面，不应直接发布。

## 商业视觉接口核查 · 2026-12-20 本机记录

[CloseAI Asia 隐私条款](https://doc.closeai-asia.com/legal/privacy-policy.html) 涉及第三方转发、运行日志、审计与留存。无法从公开说明确定具体账户、渠道价格、素材许可及实际数据流，因此未接入该代理、未探测余额。以下为两个直接渠道候选，未验证地区和账户资格，尤其不能假定中国大陆可用。[OpenAI 支持范围](https://platform.openai.com/docs/supported-countries) 和 [Google 支持范围](https://ai.google.dev/gemini-api/docs/available-regions) 需由授权方复核。

|候选|参考价格 USD / 百万 token|图像、输出与留存|
|---|---|---|
|[GPT-4.1 mini](https://platform.openai.com/docs/models/gpt-4.1-mini) 2025-04-14|输入 0.40、输出 1.60|[图像计量](https://platform.openai.com/docs/guides/images-vision) 为 32 px patch、缩放上限和 1.62 系数。支持结构化输出。[数据说明](https://platform.openai.com/docs/guides/your-data) 默认滥用监控一般至多 30 天，图片另有例外。|
|[Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite)|[标准输入 0.30、输出 2.50](https://ai.google.dev/gemini-api/docs/pricing)|[图像 token](https://ai.google.dev/gemini-api/docs/image-understanding) 取决于分辨率。支持结构化输出。[条款](https://ai.google.dev/gemini-api/terms) 区分免费与付费服务，不能假设免费输入保密或零留存。|

两者共用 EvalScope OpenAICompatibleAPI 客户端和 [兼容消息格式](https://ai.google.dev/gemini-api/docs/openai)，PNG data URL，单图单问，提示要求 JSON [x,y] 归一化 0–1000，按项目约定显式解析，不假定供应商原生坐标一致。256 输出 token，45 秒超时，禁重定向、禁 SDK 重试，串行间隔 5 秒。上表仅供询价，不能作为扣款上限。未使用服务端 JSON Schema 强制约束，非数组或无效坐标计失败。

预检运行 .lab/Scripts/python.exe commercial.py。默认零预算、无外发。仅在明确授权型号、地区、数据流、素材与费用且取得含图像、推理、输出及附加费用的保守单次上界后，才可另行初始化 commercial.py init 并在服务端按 .env.example 注入环境（不会读取文件）。LAB_ALLOW 精确匹配型号，LAB_ASSETS 为 synthetic-dev-only。LAB_QUOTE、TASK、BATCH、TOTAL（均加 LAB_ 前缀）按整数微美元，LAB_COUNT 为累计请求上限。预留 3 × QUOTE，不得超过批次与累计余额。原子事务逐题占用，失败不释放。同一渠道同一题不重发。账本不可读时阻断。实际账单由供应商核对，不把预留作为实付。本机评测向导的云端模型区提供同样的三题试测。零费用预检通过后，须勾选外发与费用确认，再点击付费试测；运行入现有串行队列。历史账本已有预留就阻止再次发送，界面只读回本机成绩，切勿删除账本规避重复保护。静态体验不能发起商业请求。也可使用专用命令 commercial.py execute openai 或 commercial.py execute google，仅准 Dev50B、51B、52B。不得扩展至受限网页。原答和 usage 仅在 state/paid。未授权也无需填任何值。
