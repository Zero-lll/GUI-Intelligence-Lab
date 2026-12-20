# 从选题到复核

```mermaid
flowchart LR
 A[公开标注] --> B[检查截图哈希与答案边界]
 B --> C[按场景抽网页和目标]
 C --> D[同题任务队列]
 D --> E[本地推理或缓存]
 E --> F[(SQLite)]
 F --> G[匹配成功运行的共同题]
 G --> H[报告与错例]
```

## 实验记录

默认工作目录为 state。WebClick 分片下载后按 SHA-256 校验，隔离 8 道越界题。ScreenSpot-v2 独立复验集只用于回看。模型只接收截图和问题，判分器将预测坐标映射到原图像素，左上边界计入，右下边界不计入。

相同抽样编号、来源和题库版本下，程序按哈希排序选图，并对页内题号排序。页面得分是其命中题数除以该页题数。先平均同一场景内的页面得分，再对各场景等权平均。完整抽样报告按独立网页假设展示保守的 95% Hoeffding 区间。同站模板可能相关，单模型区间不能直接推断模型差异显著。部分共同题子集存在选择偏差。

## 查询本地任务库

在只读模式打开 state/pro/history.db。下例查看任务快照中的题数、已处理数和运行错误数。attempts 会保留重试过程，不能把事件总行数作为独立题数。

```sql
SELECT id,
       json_extract(snapshot, '$.model') AS model,
       json_extract(snapshot, '$.source') AS source,
       json_extract(snapshot, '$.status') AS status,
       json_extract(snapshot, '$.n') AS planned,
       json_extract(snapshot, '$.done') AS processed,
       json_extract(snapshot, '$.failed') AS failed
FROM jobs
ORDER BY json_extract(snapshot, '$.date') DESC
LIMIT 10;
```

## 验收命令

```powershell
$py = '.lab/Scripts/python.exe'
& $py pro_tests.py
& $py release.py
& $py pro_browser.py ([uri](Resolve-Path dist/pages/index.html).Path).AbsoluteUri
```

完整的本机浏览器用例需要安装 Chrome、恢复公开图像及对应引擎，服务使用 8768 端口。运行 ability_check.py、element_limit_check.py 和 webclick_check.py 核验选题。workbench_check.py 用浏览器内的模拟队列验证自动刷新，不写入任务。scene_check.py 还依赖开发机上保留的自采档案。商业接口测试只使用本机回环。静态包采用内嵌资源和禁止联网的内容安全策略，真实推理与个人历史仅在本机可用。

