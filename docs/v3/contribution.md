# 贡献和开源边界

|组件|直接复用|新增工作|
|---|---|---|
|[EvalScope](https://github.com/modelscope/evalscope) 1.16.0|ScreenSpot-Pro 的 point_in_bbox、OpenAICompatibleAPI 的同步客户端、已完成的三页原生评测|沿用 score.py 半开边界适配、真实推理队列。V3 本机模型走独立 Python 进程，未声称整批通过 run_task。|
|[GoClick](https://github.com/ZJULiHongxin/GoClick) · MIT 模型卡|官方 Florence2 模型代码、处理器、分词器、ScreenSpot 描述提示和 loc token|锁定 SHA256，禁用远程联网加载、保留非法输出，加入意图提示及 OCR 辅助组。官方示例提示变量和传入变量名不一致，适配器显式传入同一个 prompt。|
|[RapidOCR](https://github.com/RapidAI/RapidOCR) · Apache 2.0|PP-OCRv4 检测和识别、方向分类|复用 V2 分词和交并比，提取密度、重复词干扰等特征，固定阈值离线回放。|
|[llama.cpp](https://github.com/ggml-org/llama.cpp) · MIT|本机 CPU 多模态 OpenAI 格式服务|健康检查、进程生命周期、乱图对照、单图多题语法和输入隔离。|
|[VLMEvalKit](https://github.com/open-compass/VLMEvalKit)|已核对仓库，未安装第二套推理引擎|GoClick 官方适配已覆盖本机需求。|
|Playwright / SQLite|沿用 Chrome 渲染、真实浏览器测试，使用 SQLite 窗口函数|可见 DOM 问答、按图配对、可回溯查询和导出。|

查阅项目已有 PM Skills、Product Engineering 和本机 Playwright 流程，核对 [Webapp Testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) 等可用方法。沿用现有 Python Playwright 测试设施，未安装外部技能包。界面直接扩展原工作台，复用 CSS、对话框、按钮、导航和同一 FastAPI 服务。未引入远程前端资源。权重、上游模型代码和第三方原图不入交付包。
