# 模型预选
核对日期为本机 2026-12-20。设备 [资源记录](../../output/v3/resource-profile.json) 显示 i5-1135G7、4 核 8 线程、约 15.8 GiB RAM，开始时仅约 1.9 GiB 可用。MX450 2 GiB，NVML 初始化失败，未发现 nvcc。纯 CPU 运行。D 盘初始约 47 GB 可用。

|候选与一手资料|取舍|
|---|---|
|[GoClick-Base](https://huggingface.co/HongxinLi/GoClick-Base) · [官方实现](https://github.com/ZJULiHongxin/GoClick)|选入。MIT，专用于指令定位。卡片标题有 Large 字样，按 Base 固定修订、config 与实际 768 维权重核实。单一 safetensors 约 1.084 GB，预估权重加运行时约 2–3 GiB。未下载优化器和旧 bin。官方模板、处理器与模型代码在审阅导入和本地哈希锁定后使用。|
|[ShowUI](https://github.com/showlab/ShowUI)、[UI-TARS](https://github.com/bytedance/UI-TARS)、[GUI-Actor](https://github.com/microsoft/GUI-Actor)|核对官方仓库。更大的多模态骨干或专门动作头增加本机内存与适配负担。未跑分。|
|[Aguvis](https://github.com/xlang-ai/aguvis)、[SeeClick](https://github.com/njucckevin/SeeClick)、Qwen-VL、InternVL、MiniCPM-V|候选背景，未逐一做兼容性试验，未下载或引用论文榜单作为本机成绩。|
|[Vocaela-500M](https://huggingface.co/vocaela/Vocaela-500M)、[OmniParser](https://huggingface.co/microsoft/OmniParser-v2.0)|前者非商业许可需要额外界定，后者的检测框仍需指令匹配，旧检测器和新检测器授权不同。|
|[SmolVLM](https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct)、[RapidOCR](https://github.com/RapidAI/RapidOCR)|原有负向基线和低成本词匹配路线。复用已有权重。|

## 实际决策
按 [官方提示](https://huggingface.co/HongxinLi/GoClick-Base/blob/main/README.md) 使用 Description Grounding，提取唯一 loc 对，解析失败保留为空。输入直接为原图，官方预处理缩放到 768×768。以 CPU FP32、贪心解码、16 输出 token 运行。前三图各约 10–11 秒，预估百图 17–19 分钟，进程峰值实测约 1971 MiB。头三条采集程序的 Windows 句柄位宽导致峰值读作 0，修正后后续数据可用，历史 0 视为未知。模型加载和进程初始化未计入单页时间。

开发集前 12 条 GoClick 命中 10/12、RapidOCR 3/12。SmolVLM 复用 V2 历史输入，长边与 V3 不同，开发数字不直接排名。见 [预选逐题数据](../../output/v3/model-pilot.csv)。SmolVLM 的 12 题新图实验用于配对，不再扩到 100。正式集不按结果调参。无法证明任何预训练模型未接触公开基准。
