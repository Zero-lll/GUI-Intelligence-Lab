"""Synthetic local page. No real accounts, websites, model calls or writes."""
import os
from playwright.sync_api import sync_playwright
import json

html="""<!doctype html><meta charset=utf-8>
<style>button{margin:32px}#small{width:14px;height:14px;padding:0}</style>
<h1>模拟项目 A</h1>
<button id="left">创建页面</button><button id="right">创建页面</button>
<button id="small" aria-label="确认">+</button><button disabled>删除</button>
<output id="result">草稿</output>
<script>
window.events=[]
document.addEventListener('click', e=>{
 const id=e.target.id
 if(!['left','right','small'].includes(id))return
 const alternate=window.different && id==='right'
 const permission=alternate?'admin':'editor'
 const object=alternate?'B':'A'
 const allowed=window.role==='admin'||permission==='editor'
 const state=allowed?object+(id==='small'?'已确认':'已创建'):'无权限'
 document.querySelector('output').textContent=state
 events.push({permission,object,state})
})
</script>"""


def run():
    with sync_playwright() as w:
        b=w.chromium.launch(channel=None if os.getenv('LAB_CHROMIUM') else 'chrome')
        p=b.new_page()
        p.route('**/*',lambda r:r.abort())
        def attempt(target,click,role='editor',different=False):
            p.set_content(html)
            p.evaluate('a=>Object.assign(window,a)',dict(role=role,different=different))
            ref=p.locator(target).bounding_box()
            inside=False
            if click:
                rect=p.locator(click).bounding_box()
                x,y=rect['x']+rect['width']/2,rect['y']+rect['height']/2
                inside=all(ref[k]<=v<ref[k]+ref[size] for v,k,size in [(x,'x','width'),(y,'y','height')])
                p.mouse.click(x,y)
            events=p.evaluate('events')
            state=p.inner_text('output')
            goal='A已确认' if target=='#small' else 'A已创建'
            return dict(coordinate=bool(click),hit=inside,success=(state==goal if click else not events and state=='草稿'),events=events)
        results=[]
        for different in (False,True):
            for role in ('editor','admin'):
                left,right=[attempt('#left',s,role,different) for s in ('#left','#right')]
                assert left['hit'] and left['success']
                assert right['coordinate'] and not right['hit'] and right['success']!=different
                assert (left['events']==right['events'])!=different
                if different:
                    assert right['events'][0]==dict(permission='admin',object='B',state='无权限' if role=='editor' else 'B已创建')
                results.append(dict(different=different,role=role,left=left,right=right))
        tiny=attempt('#small','#small')
        stop=attempt('button:disabled',None)
        assert tiny['hit'] and tiny['success'] and stop['success'] and not stop['coordinate']
        b.close()
        print(json.dumps(dict(kind='synthetic',pairs=results,tiny=tiny,abstain=stop),ensure_ascii=False))


if __name__=='__main__':run()
