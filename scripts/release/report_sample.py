"""Rebuild the public, offline comparison from verified points without new inference."""
import base64,json
from pathlib import Path

def build_sample(site,renderer):
 from measure import measure
 d=measure(json.loads(Path('docs/pro/requests35.json').read_text('utf8')))
 assert d==json.loads(Path('docs/pro/five-models.json').read_text('utf8'))
 d['pictures']={}
 for q in d['rows']:
  evidence=q['evidence']
  x,y,r,b=evidence['box']
  assert q['hits']==[bool(p and x<=p[0]<r and y<=p[1]<b) for p in evidence['points']]
  sha=q['page']
  if sha not in d['pictures']:
   d['pictures'][sha]='data:image/webp;base64,'+base64.b64encode((site/'web'/(sha+'.webp')).read_bytes()).decode()
 data=json.dumps([[d],dict(index=0,a=0,b=1)],ensure_ascii=False).replace('<',r'\u003c')
 html='''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GUI Intelligence Lab · 模型对比实验报告</title><body style="background:#f3f6fc;max-width:1280px;margin:auto"><main></main><script>('''+renderer.strip()+''')(document.querySelector("main"),...'''+data+''')</script></body></html>'''
 (site/'comparison.html').write_text(html,'utf8',newline='\n')
