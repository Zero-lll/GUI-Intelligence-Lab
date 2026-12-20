# v2 · 真实网页定位复验

打开 [真实网页](http://127.0.0.1:8765/#5)。本页只读已归档记录，刷新、筛选和导出都不会触发推理。V1 模拟运行保留在历史记录。网页题只有定位，不把识别题、状态题或关键动作风险加入分母。

## 数据取证
- 采用 [OS-Copilot / ScreenSpot-v2](https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2/tree/5efbb1f1b5463a575f2eb7bc30fe29e49c15f93c) 的 screenspot_web_v2.json 和原图，库元数据标为 Apache-2.0。[原项目 OS-Atlas](https://github.com/OS-Copilot/OS-Atlas) 由 OS-Copilot 发布。感谢上游贡献者。许可条款见 [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)。该标签不保证画面中第三方品牌、网页内容和个人信息可任意再发布。仅本机保留和展示图片，包中不附原图或整页 OCR。导出的子集标注保留来源、原始索引、文件名和框，另增像素换算、预测和判定。
- 候选 [bevaya/ScreenSpot](https://huggingface.co/datasets/bevaya/ScreenSpot) 也标 Apache-2.0，采用不同框格式，未混用。WebClick 候选 API 访问返回 401，未下载。
- 437 条网页记录按 gitlab、shop、forum、tool 原始分组，各抽 text、icon 各 4 条。按 SHA256('lab-v2-'+零基序号) 排序，跳过已选图片，核对 ZIP CRC、图像 SHA256、像素尺寸与边界。分组沿用原标注，部分标签语义较宽，例如 shop 含 GitHub 星标。上游 [问题 #65](https://github.com/OS-Copilot/OS-Atlas/issues/65) 所列重复菜单只入选 W186，两个已报告错框指令均未入选。未经双人逐图审定。使用真实网页基准截图，不是实时访问或操作账户。
- 仅向推理器提供图片和英文指令。输入和评分清单分开，预测文件含推理脚本与输入的组合指纹。目标框用 xywh，换算到 xyxy 左上含、右下不含。复用 EvalScope ScreenSpot-Pro 的 point_in_bbox，在右下像素减一后调用。原图等比例缩放，坐标按 floor(v×(size−1)/1000+0.5) 还原。无有效点计入全量分母。共同有效部分另列。

## 免费模型与限制
- [SmolVLM-256M-Instruct Q8_0](https://huggingface.co/ggml-org/SmolVLM-256M-Instruct-GGUF/tree/main) 标 Apache-2.0，使用 [llama.cpp b13368](https://github.com/ggml-org/llama.cpp/releases/tag/b13368) CPU 版。固定长边上限 1024，单次生成，温度 0，种子 42，语法限定点格式。格式约束会影响输出，语法合法并不表示知道位置。模型没有为本批题目调参。另做了 1 次调试定位、3 次有图无图对照，见 [对照输出](../output/vision-check.json)。
- [RapidOCR 模型许可](https://github.com/RapidAI/RapidOCR/blob/main/python/MODEL_LICENSES.md) 说明 PP-OCRv4 系列采用 Apache-2.0。使用 rapidocr-onnxruntime 1.4.4，检测、方向和识别后，以英文词集合交并比乘置信度选择文本框中心。没有词重叠则放弃。图标题仅探索邻近文字线索，不具备独立图标理解能力。不同于多模态大模型。
- 两路在同机并行，时间含预处理、竞争和本地通信，不能比较服务吞吐。未使用付费 API。记录保存在 .web，原始 OCR 可能包含网页文字，只供本机复核。

## 复现
已有本地环境可直接运行下列命令。独立压缩包先按 README 建立 .lab，用 fetch_web.py 恢复原图即可查看归档，不必重新推理。新机器若重跑推理，另用 uv 建立 Python 3.12 的 .vision，安装 vision-requirements.txt。按下方摘要校验上游发布包，解压到 .weights/llama，两个同名 GGUF 放在 .weights。不要把私有图像传入回环服务。

```powershell
$env:PYTHONUTF8=1
$py='.lab/Scripts/python.exe'
& $py fetch_web.py
# 独立终端启动本机推理，完成后 Ctrl+C
.weights/llama/llama-server.exe -m .weights/SmolVLM-256M-Instruct-Q8_0.gguf --mmproj .weights/mmproj-SmolVLM-256M-Instruct-Q8_0.gguf --host 127.0.0.1 --port 18766 -ngl 0 -c 2048 -t 3 -np 1 --alias SmolVLM-256M
# 回原终端
& $py infer_web.py vlm
.vision/Scripts/python.exe infer_web.py ocr
& $py web_report.py
& $py real_test.py
```
已存在同指纹记录会跳过，独立复跑请使用新目录。报告页更新依赖手动运行 web_report.py。真实基准暂不支持界面一键重跑。要测试其他权重，请使用独立目录，并在归档中明确更新模型标识，避免跨版本缓存。

|工件|SHA256|
|---|---|
|llama-b13368-bin-win-cpu-x64.zip|6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f|
|SmolVLM-256M-Instruct-Q8_0.gguf|2a31195d3769c0b0fd0a4906201666108834848db768af11de1d2cef7cd35e65|
|mmproj-SmolVLM-256M-Instruct-Q8_0.gguf|7e943f7c53f0382a6fc41b6ee0c2def63ba4fded9ab8ed039cc9e2ab905e0edd|
|ch_PP-OCRv4_det_infer.onnx|d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9|
|ch_PP-OCRv4_rec_infer.onnx|48fc40f24f6d2a207a2b1091d3437eb3cc3eb6b676dc3ef9c37384005483683b|
|ch_ppocr_mobile_v2.0_cls_infer.onnx|e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c|

