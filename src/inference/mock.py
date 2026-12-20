import json,re,time,threading,base64
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
# 固定协议夹具。仅按题号取样，不读取题库或评分器。
texts='待收货 有库存 可使用 审核中 已降价 未付款 已发布 待审核 在线 热门 招募中 未读 正常 待响应 运行中 灰度中 已连接 待审批 已更新 未读 已订阅 已缓存 未开始 连载中 已共享 已确认 待处理 已保存 可恢复 收集中'.split()
def fixture(i,m):
 a=m=='Atlas'
 idx=i%6
 pt=[[733,587],[733,790],[733,383],[500,764],[809,764],[191,764]][idx]
 if a and i in [0,12,24]:pt=[868,587]
 if not a and i%6==0:pt=[733,383]
 if i==4:pt=[50,900]
 if i==8 and a:pt=[867,587]
 pid=f'P{i+1:02}'
 return json.dumps(dict(answers=[dict(id=pid+'P',point=pt),dict(id=pid+'T',text='未知' if i%(9 if a else 4)==2 else texts[i]),dict(id=pid+'C',choice='D' if i==7 else 'ABC'[(i+int(not a and i%5==1))%3])]),ensure_ascii=False)
class Handler(BaseHTTPRequestHandler):
 calls=[]
 def log_message(self,*args):pass
 def do_POST(self):
  body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  msg=body['messages'][0]['content']
  text=msg[0]['text'];model=body['model']
  assert base64.b64decode(msg[1]['image_url']['url'].split(',')[1]).startswith(b'\x89PNG')
  assert not any(k in text for k in ['reference','bbox','risk_type','element_id'])
  i=int(re.search(r'P(\d\d)T',text)[1])-1
  self.calls.append((model,i))
  if model=='Fault':self.send_error(401);return
  time.sleep(.04)
  self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
  self.wfile.write(json.dumps(dict(id='offline',object='chat.completion',created=int(time.time()),model=model,choices=[dict(index=0,message=dict(role='assistant',content=fixture(i,model)),finish_reason='stop')])).encode())
def start():
 s=ThreadingHTTPServer(('127.0.0.1',0),Handler)
 threading.Thread(target=s.serve_forever,daemon=True).start()
 return f'http://127.0.0.1:{s.server_port}/v1'

