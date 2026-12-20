import sys, json,base64,urllib.request
from pathlib import Path
env,pub,proof=json.load(sys.stdin)
for t in json.loads(Path('server/gui-lab-live/tasks.json').read_text('utf8')):
 blob=base64.b64encode((Path('dist/hosted/web')/t['file']).read_bytes()).decode()
 body=json.dumps(dict(proof=proof,ref=t['digest'],encoded=blob)).encode()
 url=f'https://{env}.api.tcloudbasegateway.com/v1/rdb/rest/rpc/gui_lab_asset'
 req=urllib.request.Request(url,data=body,headers={'Authorization':'Bearer '+pub,'Content-Type':'application/json'})
 try: print(t['id'],json.load(urllib.request.urlopen(req,timeout=20)).get('ok'))
 except Exception as e: print(type(e).__name__,getattr(e,'code',0))
