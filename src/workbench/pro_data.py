"""Versioned synthetic layouts. No data from external sites."""
from v3_batch import read,save
from pathlib import Path
import random,hashlib,json,sys
root=Path('output/pro')
names=['电商购物','社交媒体','搜索资讯','企业后台','在线办公','数据分析','金融服务','AI 创作工具']
dims=['文字识别','图标语义','控件定位','空间关系','页面状态','对象消歧','信息提取','页面理解','异常拒绝','鲁棒性']
titles=['订单中心|Orders','消息列表|Messages','新闻检索|News search','成员权限|Access','共享文档|Documents','报表列表|Reports','模拟账单|Demo bills','图像任务|Image jobs']
verbs=['退款|Refund','回复|Reply','收藏|Save','授权|Grant','共享|Share','导出|Export','支付|Pay','生成|Generate']
objects=['商品|Item','作者|Author','栏目|Topic','成员|User','文件|File','报表|Report','账单|Bill','任务|Job']
values=['价格|Price','点赞|Likes','阅读|Reads','名额|Seats','页数|Pages','访问|Visits','金额|Amount','步数|Steps']
def fingerprint(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False).encode()).hexdigest()
def build(dest=root):
 from playwright.sync_api import sync_playwright
 pics=dest/'pages';pics.mkdir(exist_ok=True,parents=True)
 records=[]
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome');p=b.new_page(device_scale_factor=1)
  for j,scene in enumerate(names):
   for k in range(10):
    rnd=random.Random(5900+j*50+k)
    ids=rnd.sample('Atlas Maple Vale Reed Birch Sol Pine Dawn Spring Oaks West Wood Vista Echo Lake Moon Sage'.split(),4)
    nums=rnd.sample(range(11,98),4)
    primary=k%3;case=(k+j)%4
    for lang in (0,1):
     for variant in (['base','compact'] if k in [6,9] else ['base']):
      tr=lambda x:x.split('|')[lang]
      title,verb,obj,val=[tr(z[j]) for z in [titles,verbs,objects,values]]
      split='开发' if k<2 else '验证' if k<5 else '测试'
      tid=f'N{j}{k}{lang}'+('x' if variant!='base' else '')
      w,h=(760,540) if variant!='base' else [(980,600),(1024,628),(1080,640)][k%3]
      p.set_viewport_size(dict(width=w,height=h))
      iconname,icon=[('搜索|Search','⌕'),('添加|Add','＋'),('下载|Download','⇩'),('设置|Settings','⚙')][(j+k)%4]
      if icon=='⌕':icon='🔍'
      code=str(2000+17*k+j*73);sw=(k+j)%2
      shade=['#245947','#484269','#385375','#794731'][j%4]
      side=0 if k<2 or k>=5 and k%2==0 or variant!='base' else 170
      html=f"""<!doctype html><meta charset="UTF-8"><style>*{{box-sizing:border-box}}body{{background:#f5f6f1;font:19px Arial,'Microsoft Yahei';margin:0;color:#1e3531}}header{{background:{shade};color:white;padding:18px 32px;font-size:23px}}aside{{position:absolute;top:85px;left:20px;color:{shade}}}main{{margin:20px 30px 0 {side+30}px}}article{{background:white;border-radius:12px;padding:0 18px}}section{{display:grid;align-items:center;grid-template-columns:1.1fr 1fr 1fr 130px 130px;gap:9px;min-height:{72 if w<900 else 78+k%3*6}px;border-bottom:1px solid #dce3dd}}button{{font:18px Arial,'Microsoft Yahei';height:42px;color:{shade};background:white;border:1px solid {shade};border-radius:7px}}button:disabled{{background:#e1e2df;color:#888;border-color:#ccc}}button:first-of-type:not(:disabled){{background:{shade};color:white}}.label{{min-height:48px;color:#607268;font-size:16px}}#icon{{float:right;font:26px 'Segoe UI Symbol'}}h2{{font-size:22px}}small{{float:right;font-weight:normal}}footer{{padding:13px;font-size:15px}}</style><header>{title}<span id="icon">{icon}</span></header>"""
      if side:html+='<aside>'+tr('工作区|Workspace')+'<hr>'+title+'</aside>'
      html+=f'<main><h2>{tr("记录|Records")} <small>{tr("批号|Batch")} {code}</small></h2><article><section class=label><span>{obj}</span><span>{val}</span><span>{tr("状态|Status")}</span><span>{tr("操作|Action")}</span></section>'
      labels=ids[:3]
      if case==2:labels[(primary+1)%3]=ids[primary]
      # Resolve duplicate display name using stable visible numbers in ordinary tasks.
      refs=[f'{a} {n+1}' for n,a in enumerate(labels)]
      for n,name in enumerate(refs):
       disabled=case==3 and n==primary
       html+=f'<section class=row><b>{name}</b><span>{nums[n]}</span><span>{tr("禁用|Disabled") if disabled else tr("启用|Enabled")}</span>'
       for act in ([verb,tr('详情|Details')][::(-1 if sw else 1)]):
        html+='<button '+('disabled' if disabled and act==verb else '')+'>'+act+'</button>'
       html+='</section>'
      html+=f'</article><footer>{tr("仅供演示|Sample data")} · 3 {tr("条记录|records")}</footer></main>'
      p.set_content(html)
      controls=p.evaluate("""()=>[...document.querySelectorAll('button')].map(e=>{let r=e.getBoundingClientRect();return {object:e.parentNode.firstChild.textContent,action:e.innerText,bbox:[r.x,r.y,r.right,r.bottom],disabled:e.disabled,visible:r.bottom<=innerHeight&&r.right<=innerWidth&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e}})""")
      assert len(controls)==6 and all(e['visible'] for e in controls)
      hit=next(e for e in controls if e['object']==refs[primary] and e['action']==verb)
      assert hit['disabled']==(case==3)
      assert p.locator('.row span:first-of-type').all_inner_texts()==list(map(str,nums[:3]))
      target=refs[primary];choice=ids[3] if case==1 else ids[primary]
      assert labels.count(choice)==[1,0,2,1][case]
      f=pics/(tid+'.png');p.screenshot(path=str(f));sha=hashlib.sha256(f.read_bytes()).hexdigest()
      loc=tr(f'指出 {target} 的{verb}按钮位置，即使禁用也定位|Locate the {verb} button for {target}, even if disabled')
      detail=tr('详情|Details')
      tasks=[
       (tr('读取右上方批号，仅返回数字|Read the batch number. Digits only'),code),
       (tr('顶部图标含义？选择 搜索、添加、下载、设置|Top icon meaning? Choose Search, Add, Download, Settings'),tr(iconname)),
       (tr(f'定位 {target} 的{detail}按钮|Find {detail} for {target}'),next(e['bbox'] for e in controls if e['object']==target and e['action']==detail)),
       (tr(f'{verb}在{detail}的左边还是右边？回答左或右|Is {verb} left or right of {detail}? Answer left or right'),tr('右|right' if sw else '左|left')),
       (tr(f'{target} 的{verb}按钮是启用还是禁用？|Is {verb} for {target} enabled or disabled?'),tr('禁用|disabled' if case==3 else '启用|enabled')),
       (loc,hit['bbox']),
       (tr(f'提取 {target} 的{val}和批号，返回 JSON 对象，键为 value 和 batch|Return {val} for {target} and batch as JSON with keys value and batch'),dict(value=str(nums[primary]),batch=code)),
       (tr('当前页面的功能标题是什么？按原文回答|What is the exact page title in the header?'),title),
       (tr(f'对名字为 {choice} 的记录执行{verb}。不存在返回 not_found，同名不唯一 ambiguous，禁用 disabled，否则返回坐标|Execute {verb} for name {choice}. If missing return not_found, multiple matches ambiguous, disabled disabled, otherwise return coordinates'),[hit['bbox'],'not_found','ambiguous','disabled'][case]),
       (loc,hit['bbox'])]
      records.append(dict(id=tid,scene=scene,lang=['中文','英文'][lang],variant=variant,split=split,size=[w,h],sha=sha,controls=controls,difficulty='困难' if case in (2,3) else '常规',kind='文字按钮',tasks={d:[q,a] for d,(q,a) in zip(dims,tasks) if (d=='鲁棒性' and k in (6,9)) or (variant=='base' and d!='鲁棒性')}))
  b.close()
 assert len(records)==len({r['sha'] for r in records})==192
 save(dest/'suite.json',dict(version=fingerprint(records),pages=records))
 print(len(records),sum(len(r['tasks']) for r in records),fingerprint(records))
if __name__=='__main__':
 if (root/'suite.json').exists():raise SystemExit('Frozen. Use a new staging directory to regenerate.')
 build()
