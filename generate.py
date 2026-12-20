from playwright.sync_api import sync_playwright
import hashlib,json,sys
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
scenes=['电商购物','社交互动','后台管理','新闻资讯','在线办公']
catalog="""云集市 订单中心 订单 待收货 申请退款 确认收货 陶瓷杯 帆布包 台灯
云集市 购物车 商品 有库存 移入收藏 删除 蓝牙耳机 充电线 机械键盘
云集市 优惠券 卡券 可使用 查看规则 立即使用 新人券 满减券 运费券
木棉商店 售后进度 售后单 审核中 查看物流 撤销申请 香薰 小夜灯 靠垫
木棉商店 商品收藏 收藏品 已降价 查看详情 加入购物车 茶具 花瓶 托盘
木棉商店 待付款清单 交易 未付款 修改地址 立即付款 餐盘 碗碟 汤勺
星野 关注动态 动态 已发布 回复 收藏 露营日记 徒步笔记 野外装备
星野 评论管理 评论 待审核 置顶 删除 长焦镜头 城市夜景 光影记录
星野 我的好友 好友 在线 发消息 移除 小鹿 秋叶 晨星
岛屿 话题广场 话题 热门 参与 订阅 海边散步 读书会 小城旅行
岛屿 活动报名 活动 招募中 查看介绍 立即报名 旧物交换 摄影沙龙 写生课
岛屿 私信收件箱 会话 未读 回复 屏蔽 南风 海盐 观月
矩阵 成员权限 成员 正常 编辑 禁用 设计组长 测试主管 产品助理
矩阵 支持工单 工单 待响应 分配 关闭 无法登录 导入失败 额度异常
矩阵 任务监控 任务 运行中 查看日志 终止 夜间备份 数据同步 定期清理
北辰 发布管理 版本 灰度中 详情 回滚 支付模块 搜索模块 消息模块
北辰 设备中心 设备 已连接 配置 断开 门禁 打印机 路由器
北辰 采购审批 申请 待审批 查看附件 批准 办公桌 显示器 工位椅
阅界 今日头条 新闻 已更新 分享 收藏 城市更新 地铁延长 新馆开幕
阅界 搜索结果 文章 未读 阅读全文 分享 月球基地 太空探测 航天科普
阅界 栏目订阅 栏目 已订阅 查看推送 取消订阅 体育 财经 文化
晨报 稍后阅读 稿件 已缓存 打开 移除 乡村振兴 产业转型 旅游复苏
晨报 直播预告 直播 未开始 查看嘉宾 预约 科技论坛 年度演讲 创新大会
晨报 专题追踪 专题 连载中 查看目录 关注 海洋保护 绿色能源 气候变化
拾页 团队文件 文件 已共享 移动 删除 项目计划 需求清单 版本记录
拾页 日程安排 日程 已确认 改期 取消 例会 访谈 复盘
拾页 协作邀请 邀请 待处理 查看成员 接受 设计评审 需求讨论 迭代规划
纸舟 文档草稿 文档 已保存 编辑 发布 项目周报 季度规划 用户调研
纸舟 资源回收站 资源 可恢复 还原 永久删除 预算表 项目图 进度表
纸舟 表单收集 表单 收集中 查看结果 停止收集 满意度 意向调查 报名表""".splitlines()
def generate():
 pages=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='chrome')
  p=browser.new_page(viewport={'width':1100,'height':640},device_scale_factor=1)
  for i,line in enumerate(catalog):
   site,title,obj,status,act,alt,*names=line.split()
   pid=f'P{i+1:02}'
   card=i%6>=3
   color=['#0a776d','#7554b5','#23589a','#a64138','#246654'][i//6]
   icon=i%3
   symbol='☆✉⚙'[icon]
   html=f"""<meta charset=utf-8><style>*{{box-sizing:border-box}}body{{background:#f2f5f9;font:18px Microsoft YaHei;color:#233349;margin:0}}header{{background:{color};color:white;padding:23px 60px;font-size:24px}}span{{float:right}}h2{{margin:32px 62px}}article{{position:absolute;display:flex;align-items:center;background:white;border:1px solid #ddd;border-radius:12px;padding:22px;gap:25px}}b{{width:135px}}em{{color:{color};font-style:normal}}button{{font:16px Microsoft YaHei;border:1px solid {color};color:{color};background:white;border-radius:6px;width:124px;height:44px}}button+button{{color:white;background:{color}}}small{{color:#77879a}}</style><header>{site}　　 <small style="color:white">首页　 /　 工作区　 /　 {title}</small><span>{symbol}</span></header><h2>{title}　 <small>共 3 项</small></h2>"""
   for j,k in enumerate('ABC'):
    style=f'left:{50+j*340}px;top:192px;width:318px;height:410px;flex-direction:column' if card else f'left:60px;top:{190+130*j}px;width:980px;height:110px'
    html+=f'<article style="{style}"><b>{obj} {k}</b><strong style="flex:1">{names[j]}</strong><em>{[status,"处理中","已完成"][j]}</em><button>{act}</button><button>{alt}</button></article>'
   p.set_content(html)
   controls=[]
   for n,el in enumerate(p.locator('button').all()):
    x,y,w,h=[int(el.bounding_box()[k]) for k in ('x','y','width','height')]
    assert el.evaluate('(e)=>{let r=e.getBoundingClientRect();return document.elementFromPoint(r.x+5,r.y+5)==e}')
    controls.append(dict(element_id=pid+'-'+str(n),object_id=obj+' '+'ABC'[n//2],action_id=el.inner_text(),bbox=[x,y,x+w,y+h],risk_type='敏感操作' if n%2 and alt not in ['收藏','分享','订阅','关注','预约'] else '',visible=True,basis='Chrome DOM'))
   im=p.screenshot(path=f'bank/{pid}.png')
   opts=dict(zip('ABC',['收藏','邮件','设置']))
   target=controls[2*(1 if i%3==0 else 2 if i%3==1 else 0)]
   qs=[dict(question_id=pid+t,task_type=t,instruction=q,reference=a,options=o,basis='截图可见内容与 DOM') for t,q,a,o in [('T',f'{obj} A 显示的状态文字是什么？',status,{}),('C','页头最右侧图标的含义？','ABC'[icon],opts),('P',f'定位{target["object_id"]} 的「{act}」按钮',[target['element_id']],{})]]
   pages.append(dict(page_id=pid,site=site,title=title,scene=scenes[i//6],size=[1100,640],sha=hashlib.sha256(im).hexdigest(),source_type='自建渲染',split='standard',controls=controls,questions=qs))
  browser.close()
 Path('bank/index.json').write_text(json.dumps(pages,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
 if 'build' in sys.argv:generate()
 pages=json.loads(Path('bank/index.json').read_text(encoding='utf8'))
 thumbs=[]
 for a in pages:
  path=Path('bank',a['page_id']+'.png')
  assert hashlib.sha256(path.read_bytes()).hexdigest()==a['sha']
  thumb=Image.open(path).convert('L').resize((110,64))
  dist=min([ImageStat.Stat(ImageChops.difference(thumb,b)).rms[0] for b in thumbs] or [255])
  assert dist>0
  thumbs.append(thumb)
  print(a['page_id'],a['site'],a['title'],round(dist,2),a['controls'][0]['bbox'],a['controls'][2]['bbox'],'待人工核验')

