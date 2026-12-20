# GUI Intelligence Lab 6 使用与交接

当前操作见 [项目首页](../../README.md) 和 [数据流与验收](workflow26.md)。以下是引擎恢复和高级配置参考，版本号及旧页面名称沿用历史记录。

## 运行与治理

Windows 运行 start.cmd。首次创建 Python 3.12 环境，安装 requirements.txt。服务只绑定回环，默认从 8768 顺延，具体地址见 .address。请勿同时用多个实例写同一个 state。无密钥时可以完整查看 V5 历史、导入私有题集、导入自报预测。推理环境由 [V3 恢复说明](../v3/reproduce.md) 管理。安装 llama.cpp 和 Smol 后，阅读 [Liquid 模型条款](https://huggingface.co/LiquidAI/LFM2.5-VL-450M-GGUF)，同意后用 .lab/Scripts/python.exe restore_pro.py 下载校验权重与视觉投影，大小约 332 MB。LFM Open License 1.0 有额外商业条件，不按 OSI 开源计。固定提交和 SHA 在 weights.json。GoClick 仅使用已校验模型文件，Windows V5 推理使用只读 F32 文件映射，禁止训练、原地修改或替换任意权重。映射会触发 PyTorch 只读张量提示。必要时启动前将 LAB_ORIGINAL_CLICK 设为 1 切回原加载器。预留数 GB 可用虚拟内存，避免同时启动多个推理服务。

- Studio 5 包含 80 组内容的双语页面及 32 张宽窄配对变体。160 张基础图各 9 题，另有 64 道鲁棒题，其中 32 个基准输入与对象题重复。192 张文件、1504 个评分条目、1472 个不同的图像与题面组合。前后版本还包括 93 张 V4、12 张 V3 受控图。172 张 [ScreenSpot-v2](../real.md) 为 32 开发、100 历史、40 独立只读，另 62 张仍封存。合计 469 个哈希、1781 个评分条目，其中 1749 个不同的图题输入。不是 469 个独立网站。八类业务覆盖来自受控模板，真实网页保留来源标签。每种来源独立评测。V1 模拟、V3 的其他问答与 V4 防护策略均未拼入 V5 统计。
- 私有数据支持 PNG/JPEG。用数据集页导出模板，按图像左上、右下像素填框，或填字符串、字段对象。单次 JSON 4 MiB，最多 50 张，每张至多 600 万像素，剥离元数据，按 PNG 哈希去重。相同文件拒绝，视觉近重复仍需人工复查。批次内容哈希为版本，原图与任务记录分开保存。自定义图禁止经内置云端发送。上传前确认权利并清理个人信息。无接口时可导出题单，在本地填写 name 和 raw 再导入，缺答计错。题单只含指令、标识和哈希，不附受限图片。
- V5 的配置和运行状态在 state 下。服务关闭后完整备份 state 与 .v3/cache 到私有目录，恢复到新解压目录，按需重建模型、媒体并核对库存。预算账本单独与渠道账单对齐，禁止回滚额度。state/pro/history.db 含 jobs 快照和 attempts 追加记录，state/reviews.db 按复核范围追加。只恢复已确认未执行或可安全重算的本地题，云端中断不自动补发。不同条件采用不同缓存指纹，命中项不作为新推理。默认单路，停止等在途请求返回。运行时不要公开 state、.v3、环境配置、供应商账单或私有导出。
- SQL 审计可用 SQLite 打开 state/pro/history.db 的只读副本。下列统计包括历次失败重试，不等于正式题目分母。

```sql
SELECT rid, count(*) AS saved_attempts, count(DISTINCT sid) AS questions,
       sum(json_extract(answer,'$.hit')) AS correct_attempts
FROM attempts GROUP BY rid;
```

## 模型目录与授权

目录核对日期为 2026-12-20。候选清单与官方链接在 pro_registry.py，UI 显示接入侧实际支持的 PNG。发现只同步候选名，不下载或自动启用。HF 和 ModelScope 的 InternVL 在线检索已返回名称。云端 GET /models 须单独设置 LAB_CATALOG 为渠道别名并在服务端有密钥，未授权或不支持时使用离线卡片。开放权重候选 [InternVL3.5 1B](https://huggingface.co/OpenGVLab/InternVL3_5-1B)、[MiniCPM-V 4.5](https://huggingface.co/openbmb/MiniCPM-V-4_5)、[UI-TARS 1.5 7B](https://huggingface.co/ByteDance-Seed/UI-TARS-1.5-7B) 未下载，需独立核对托管许可与输出格式。用户可在 state/endpoints.json 授权实际可信的本机服务，例如下列格式。只允许固定回环地址、显式模型名，不接受浏览器提交的地址、密钥或重定向。服务本身不能未经授权转发。

```json
{"local_default":{"base":"http://127.0.0.1:9000/v1","allow":["your-vision-id"]}}
```

登记 user_local，填写服务实际的模型 ID、精确版本和别名。更新版本时保留历史快照，删除配置不清历史。只有本机白名单中的服务才能运行。内置模型只能禁用。密钥仅放在启动进程环境中，不能写入资料、截图、题面或浏览器。未经逐次授权保持云端关闭。

|渠道 / 模型号|参考费率，每百万输入 / 输出 token|凭据环境名|
|---|---|---|
|[OpenAI GPT-4.1 mini](https://platform.openai.com/docs/models/gpt-4.1-mini) 2025-04-14|USD 0.40 / 1.60|OPENAI_API_KEY|
|[Google Gemini 3.5 Flash Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite)|USD 0.30 / 2.50|GEMINI_API_KEY|
|[Claude Haiku 4.5](https://platform.claude.com/docs/en/about-claude/pricing) 20251001|USD 1 / 5|ANTHROPIC_API_KEY|
|[Qwen3-VL Plus](https://help.aliyun.com/zh/model-studio/model-pricing)|区域、上下文分档，实际账户待核|DASHSCOPE_API_KEY|
|[GLM-4.6V-Flash](https://docs.bigmodel.cn/cn/guide/models/vlm/glm-4.6v)|标称免费，需鉴权及额度确认|ZHIPU_API_KEY|

参考价不作自动报价。别名可能漂移，正式实验前锁定实际版本、地区及单题最大费用。新增 [Claude Opus 5.5 与 Sonnet 5.5](https://platform.claude.com/docs/en/about-claude/models/overview) 与 Haiku 共用 Anthropic Messages。关闭已有实例，在独立 PowerShell 窗口执行 .\Claude-Setup.ps1，按提示输入 Console 密钥。仅用于本次启动，不写盘，启动时清除云端执行与目录授权。脚本不验证供应商账户权限，聊天订阅不自动提供密钥。真实调用应在完成授权后按下文配置单独的启动环境。

先由账户所有者明确授权模型、合成素材、次数和总额，再通过 commercial.init() 建立预算账本。LAB_ALLOW 只允许一个精确模型，LAB_ASSETS 为 pro-synthetic-dev。LAB_QUOTE、LAB_TASK、LAB_BATCH、LAB_TOTAL 分别对应每题预留、每题上限、批次上限和总上限，均为正整数微美元。LAB_COUNT 为请求总数。仅允许 Studio 5 开发图，单模型一次最多 3 张。云端不读预测缓存。先原子占额，再请求，失败保留占额，未知账单不得当零。费用上限依赖预留价能覆盖真实账单，需配合供应商硬限额。未授权不调用。CloseAI Asia 的 [隐私条款](https://doc.closeai-asia.com/legal/privacy-policy.html)、渠道可用性、留存与实际单价未形成可核实授权链，未调用或查余额。

## 数据与开源取舍

[ScreenSpot-Pro](https://huggingface.co/datasets/likaixin/ScreenSpot-Pro) 标 MIT，高分辨率专业软件定位，不与 Web 混评。[Mind2Web](https://github.com/OSU-NLP-Group/Mind2Web) 数据 CC BY 4.0、代码 MIT，需对齐轨迹时刻及可见框。[WebLINX](https://huggingface.co/datasets/McGill-NLP/WebLINX) 的对话与导航轨迹受 CC BY-NC-SA 4.0 约束。[VisualWebArena](https://github.com/web-arena-x/visualwebarena) 和 [MiniWoB++](https://github.com/Farama-Foundation/miniwob-plusplus) 的 MIT 代码适合交互环境。[BrowserGym](https://github.com/ServiceNow/BrowserGym/blob/main/LICENSE) 框架为 Apache 2.0，各任务独立授权。均未据此转发截图或把行动成功率混入静态判断。

复用 [EvalScope](https://github.com/modelscope/evalscope) 1.16.0 的 ScreenSpot 区域判定及兼容接口、FastAPI、SQLite、Playwright、RapidOCR、GoClick、llama.cpp 与现有 V3/V4 队列、预算、复核及打包工具。参考 [前端设计指南](https://github.com/anthropics/skills/tree/main/skills/frontend-design) 的层级与排版原则，自行实现自然色导航、渐进式设置和证据叠图。自研贡献还包括双语题库、分维度评分、配对指令实验、受控云端适配和可重算选型。无新增外部脚本或在线字体依赖。
