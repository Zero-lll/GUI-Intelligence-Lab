"""Frozen plans are quotes, never requests. Only the v3 English batched arm is deployed."""
import argparse
import json
from pathlib import Path
from hashlib import sha256

labels={'购物来源':'电商购物','论坛来源':'社区论坛','工具来源':'在线工具'}
def read(p):
    return json.loads(Path(p).read_bytes())

def catalog():
    index=read('docs/pro/v36/strata.json')
    pages=read('server/gui-lab-live/pages.json')
    if len(pages)!=585 or len(index)!=585:raise ValueError('page count')
    seen=set()
    for page in pages:
        sha=page['file'][:-5]
        scene,source,kind,w,h,boxes=index[sha]
        if set(boxes)!=set(page['targets']) or seen.intersection(boxes):raise ValueError('target mismatch')
        seen.update(boxes)
        targets=[]
        for k,(l,t,r,b) in boxes.items():
            if not 0<=l<r<=w or not 0<=t<b<=h:raise ValueError('box')
            targets.append(dict(id=k,question=page['targets'][k],box=[l,t,r,b],fine=(r-l)*(b-t)*500<w*h))
        yield dict(scene=scene,source=source,kind=kind,w=w,h=h,sha=sha,targets=targets)
    if len(seen)!=1763:raise ValueError('target count')

def plan(seed=32,n=5,mode='new',size='all',arm='batch',budget=0,scenes=None,repeats=1,translations=None):
    if mode not in ('new','repeat') or arm not in ('batch','single','zh') or size not in ('all','small','normal'):
        raise ValueError('unknown configuration')
    if not all(type(k)==int for k in [seed,n,budget,repeats]) or n<1 or repeats<1 or not 0<=seed<2**32 or budget<0:
        raise ValueError('invalid sampling or budget')
    log=read('docs/pro/requests35.json')
    digests={p['file'][:-5]:p['digest'] for p in read('server/gui-lab-live/pages.json')}
    history={p['sha'] for p in log['pages']}
    pool=list(catalog()) if mode=='new' else [p for p in log['pages'] if p['ordinal']==1]
    def rank(p,key):
        return sha256(f"pages-v1|{seed}|{p['source']}|{key}".encode()).hexdigest()
    strata={}
    for p in pool:
        if mode=='new' and p['sha'] in history:continue
        name=labels.get(p['scene'],p['scene'])
        items=[q for q in p['targets'] if size=='all' or q['fine']==(size=='small')]
        if items:
            if mode=='new':items=sorted(items,key=lambda q:rank(p,q['id']))[:5]
            strata.setdefault(name,[]).append(dict(scene=name,sha=p['sha'],webp=digests[p['sha']],source=p['source'],
                w=p['w'],h=p['h'],targets=items))
    selected=[]
    if scenes is None:scenes=sorted({p['scene'] for p in log['pages']})
    if not scenes or len(set(scenes))!=len(scenes):raise ValueError('empty or duplicate scenes')
    for scene in scenes:
        choices=strata.get(scene,[])
        if len(choices)<n:raise ValueError('insufficient pages: '+scene)
        selected+=sorted(choices,key=lambda p:rank(p,p['sha']))[:n]
    pending=[]
    if arm=='zh':
        for p in selected:
            for q in p['targets']:
                q['english']=q['question']
                q['question']=(translations or {}).get(q['id'])
                if not isinstance(q['question'],str) or not q['question'].strip():pending.append(q['id'])
    fees=[3,1,25,8,25]
    models=[dict(m,unitFen=fees[i],maxTokens=2048 if i==2 else 512,
                 options={} if i==2 else {'enable_thinking':False} if i==1 else {'thinking':{'type':'disabled'}})
            for i,m in enumerate(log['models'])]
    units=sum(len(p['targets']) if arm=='single' else 1 for p in selected)*repeats
    estimate=units*sum(fees)
    text=Path('server/gui-lab-live/pages.js').read_text('utf8')
    prompt=sha256(text[text.index('function buildPrompt'):text.index('function parse')].encode()).hexdigest()
    return dict(seed=seed,mode=mode,size=size,arm=arm,repeats=repeats,perScene=n,pages=selected,models=models,
                calls=units*len(models),reserveFen=estimate,budgetFen=budget,withinBudget=estimate<=budget,
                pendingTranslations=pending,promptHash=prompt,protocol='pages-v1 / v3, 0..999, sorted target IDs',
                independentOf='requests35 only',cache='exclude hits from stability estimates',execution='plan only')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for key,default in dict(seed=32,n=5,repeats=1,budget=0,arm='batch',size='all',mode='new').items():
        ap.add_argument('--'+key,type=type(default),default=default)
    ap.add_argument('--scenes',nargs='+')
    ap.add_argument('--translations',type=read)
    ap.add_argument('--out',type=Path,default=Path('dist/plan36.json'))
    args=vars(ap.parse_args())
    out=args.pop('out')
    result=plan(**args)
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_bytes(json.dumps(result,ensure_ascii=False,indent=2).encode())
    print(result['calls'],'planned requests, reserve (fen)',result['reserveFen'],'no calls sent')
    if not result['withinBudget'] or result['pendingTranslations']:raise SystemExit('blocked: budget or translation review')
