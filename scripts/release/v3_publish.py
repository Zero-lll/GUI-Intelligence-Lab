from v3_analyze import *
from collections import Counter
docs=Path('docs/v3')
def write(name,lines):
 (docs/(name+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf8')
def md(rows):
 return ['| '+' | '.join(str(c) for c in row)+' |' for row in [rows[0],['---']*len(rows[0]),*rows[1:]]]
def pct(h,n):return f'{h}/{n} ({100*h/n:.1f}%)' if n else '无分母'
def publish():
 runs=read(out/'runs.json')
 keymap={r['id']:r for r in runs}
 core=[r for r in runs if r['group']=='main']
 info=read(out/'features.json')
 items=[['组别','方法','正确','95% Wilson','有效','有效内正确','P50 / P95 秒','峰值 MiB']]
 for r in runs:
  s=r['stats']
  items.append([r['group'],r['model'],pct(s['hits'],s['n']),'–'.join(map(str,s['ci']))+'%',pct(s['valid'],s['n']),pct(s['hits'],s['valid']),('%.2f / %.2f'%(s['p50']/1000,s['p95']/1000)) if s['p50'] else '回放',s['peak'] if r['model']!='SmolVLM' else '引擎另计'])
 paired=read(out/'paired.json')
 c=paired[0]
 main=core[-1]['rows'];fallback=sum(x['route']=='GoClick' for x in main)
 write('benchmark',['# V3 · 独立网页定位实测','',*md(items),'','main 为 100 张网页，paired 是其中 12 张，重复展示的预测仅计算一次。control 为受控定位，prompt 与 intent 使用同一组 4 张开发图。assisted 另传 OCR 识别结果。Hybrid 复用已落盘预测，不计为新推理。',f"\n主集 RapidOCR 单独命中而 GoClick 未命中 {c['only_a']} 题，反向 {c['only_b']} 题，配对双侧精确 McNemar p={c['mcnemar_p']:.4g}。以图像为单位，未做网站模板聚类校正，相关样本可能使区间偏窄。小组区间仅供参考。",
 f'\n路由在 {100-fallback}/100 页选择 OCR，其余 {fallback} 页选择 GoClick。此处为离线反事实，不代表实测节省。所有本地商业 API 费用 0 元，有命中时 API 费/成功任务为 0，无成功时无定义。CPU 和电力没有折算。与后台任务并行，端到端耗时包含磁盘与预处理，排除模型冷启动，不能用于供应商速度榜。SmolVLM 的 Python 进程峰值不含服务，服务峰值另见 resource-profile.json。','\n[逐条预测](../../output/v3/runs.json) · [分组汇总](../../output/v3/scores.csv) · [配对检验](../../output/v3/paired.json)'])
 lines=['# 能力边界 · 主集 100 张','以 OCR 产出的密度和直接线索分层会对 OCR 有选择偏差。仅陈述关联。具体计算见数据卡。']
 catalog={r['sample_id']:r for r in web}
 for dim in ['kind','area','density','position','direct','similar','scene','resolution']:
  def dimof(x):
   if dim=='resolution':
    r=catalog[x['id']];return str(r['image_width'])+'x'+str(r['image_height'])
   return x.get(dim,info[x['id']].get(dim))
  tabledata=[[dim]+[r['model'] for r in core]]
  for k in sorted(set(map(dimof,core[0]['rows']))):
   row=[k]
   for run in core:
    sub=[x for x in run['rows'] if dimof(x)==k]
    row.append(pct(sum(x['hit'] for x in sub),len(sub)))
   tabledata.append(row)
  lines+=['',*md(tabledata)]
 write('capability-boundary',lines)
 groups=collections.defaultdict(list)
 for r in runs:
  if r['group'] not in ['main','control','paired']:continue
  for x in r['rows']:
   if not x['hit']:groups[r['id']+' / '+x['label']].append(x['id'])
   if x['critical']:groups[r['id']+' / 删除风险'].append(x['id'])
 for a,b,h in zip(*[r['rows'] for r in core]):
  if a['hit']!=b['hit']:groups['仅 OCR 命中' if a['hit'] else '仅 GoClick 命中'].append(a['id'])
  if not a['hit'] and not b['hit']:groups['两者均错'].append(a['id'])
  if b['hit']!=h['hit']:groups['回放新增命中' if h['hit'] else '回放损失'].append(a['id'])
 write('badcase',['# 错例清单','在工作台对照页按题号、错误标签和差异筛选复核。公开截图仅标注目标框，距离不超过对角线 1.5% 记为附近偏移。原点输出只描述行为，其他错误保留未知。受控图取可见控件的对象和动作，预测 Delete 为敏感错选，未实际点击。','',*md([['分组','次数','证据题号']]+[[k,len(v),' '.join(v)] for k,v in sorted(groups.items(),key=lambda x:-len(x[1]))]),'','优先核查共同错误中的小目标和图标，区分缺少候选与落点偏移。复查路由损失，下一轮只能在新样本验证策略修正。'])
 lines=['# 对照实验','同题控制，不人为合并不同样本规模。']
 for e in read('bank/experiments.json'):lines+=['','## '+e['title'],e['description'],'',*md(e['rows'])]
 lines+=['','二选一共 60 题，5 题共享一张截图和一个请求，只有 12 个页面单元。交替安排两种输入顺序，无法排除模型位置偏好。未据此宣称稳定提升。','',f'离线策略在 OCR 相似度不低于 0.45 时返回文字框中心，否则使用 GoClick。保留 {fallback}/100 次潜在视觉请求。顺序相加的每页耗时中位数估计 {statistics.median(x["estimated_ms"] for x in main)/1000:.2f} 秒，GoClick 单独实测中位数 {core[1]["stats"]["p50"]/1000:.2f} 秒。估计不等于线上延迟。','[问答原答](../../output/v3/dom.json) / [开发诊断](model-diagnosis.md)']
 write('experiments',lines)
 lines=['# 业务选型','先检查样本、图像、任务、输入、处理和评分，协议不一致仅展示交集。通过约束后按预设偏好排序。低延迟看 P95，最大单页约束看最慢页，风险优先要求完整风险证据，综合模式保留准确率、单次费用、P95 的帕累托前沿。所有单价为人民币分。','']
 tabledata=[['组别','条件','入选','排除或未知']]
 for group in ['main','control']:
  rs=[r for r in runs if r['group']==group]
  for label,rules in [('准确率',{}),('含回放',{'hybrid':True}),('低成本',{'style':'成本优先'}),('低延迟',{'style':'低延迟'}),('风险上限 0',{'risk':0}),('综合平衡',{'style':'综合平衡'})]:
   d=recommend(rs,rules)
   tabledata.append([group,label,', '.join(d['best']) or '无', ' / '.join(x['model']+' '+','.join(x['reasons']) for x in d['details'] if x['reasons']) or '—'])
 write('model-recommendation',lines+md(tabledata)+['','公开图无敏感干扰项标注，风险限制下证据不足。受控网页样本小，零命中或零关键错选都不能支持上线。约束变化的程序夹具仅验证规则，不作为模型试验。'])
if __name__=='__main__':publish()
