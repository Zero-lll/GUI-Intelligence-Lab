"""Offline replay of the five-model public benchmark. No network or credentials."""
import json
from pathlib import Path
from statistics import mean, median
from math import floor, ceil


def rows_for(page):
    w, h = page['w'], page['h']
    results = [r['data'] or {} for r in page['results']]
    for q in page['targets']:
        points, hits = [], []
        l, t, r, b = q['box']
        assert 0 <= l < r <= w and 0 <= t < b <= h
        for result in results:
            raw = result.get('points', {}).get(q['id'])
            point = [min(dim-1, floor(v*dim/1000)) for dim,v in zip((w,h),raw)] if raw else None
            points.append(point)
            hits.append(bool(point and l <= point[0] < r and t <= point[1] < b))
        yield dict(id=q['id'], page=page['sha'], scene=page['scene'], site=page['source'],
                   kind={'text':'文字控件','icon':'图标'}.get(page['kind'],page['kind']),
                   area='小目标' if q['fine'] else '普通目标', target=q['question'], hits=hits,
                   invalid=[p is None for p in points],
                   times=[floor(d.get('ms',0)/len(page['targets'])+.5) for d in results],
                   pageMs=[d.get('ms') for d in results], tokens=[d.get('tokens') for d in results],
                   evidence=dict(q=q['question'], size=[w,h], box=q['box'], points=points))


def measure(log):
    pages, models = log['pages'], log['models']
    initial = [p for p in pages if p['ordinal']==1]
    assert len({p['scene'] for p in initial})==len(initial)==7 and len(models)==5
    assert len({p['sha'] for p in pages})==len(pages)
    for p in pages:
        assert len(p['results'])==len(models)
        assert all(r['state'] in ('done','failed') and bool(r['data'])==(r['state']=='done') for r in p['results'])
    common = []
    for p in initial:
        choices = sorted((a for a in pages if a['scene']==p['scene']), key=lambda a:a['ordinal'])
        valid = next((a for a in choices if all(v['data'] for v in a['results'])),None)
        if valid: common.append(valid)
    groups = [list(rows_for(p)) for p in common]
    rows = sum(groups, [])
    primary = [q for p in initial for q in rows_for(p)]
    def hit(qs,i):return sum(q['hits'][i] for q in qs)
    stats, meta = [], []
    for i,m in enumerate(models):
        selected = [p['results'][i] for p in common]
        calls = [r['data'] for r in selected]
        elapsed = sorted(r['ms'] for r in calls)
        tok = sum(d['tokens'] for d in calls) if all(d['tokens'] for d in calls) else None
        correct = hit(rows,i)
        small = [q for q in rows if q['area']=='小目标']
        stats.append(dict(model=m['name'], hits=correct, total=len(rows),
          macro=round(100*mean(hit(g,i)/len(g) for g in groups),2),
          perfect=sum(hit(g,i)==len(g) for g in groups), pages=len(common),
          valid=sum(not q['invalid'][i] for q in rows), smallHits=hit(small,i), smallN=len(small),
          p50ms=median(elapsed), p90ms=elapsed[ceil(.9*len(elapsed))-1], tokens=tok,
          tokensPerHit=round(tok/correct,1) if tok and correct else None,
          primaryDone=sum(p['results'][i]['state']=='done' for p in initial),
          primaryHits=hit(primary,i), primaryN=len(primary),
          failed=[p['scene']+' #'+str(p['ordinal']) for p in pages if not p['results'][i]['data']]))
        meta.append(dict(**m,rev=m['id'],date=max(c['at'] for c in calls),
                         cache=sum(r['cached'] for r in selected),regions=0))
    audit=dict(attempts=len(pages)*len(models),cached=sum(r['cached'] for p in pages for r in p['results']),
               originalPages=len(initial),supplement=[p['scene'] for p in pages if p['ordinal']>1],
               used=[p['scene'] for p in common if p['ordinal']>1],stats=stats)
    note=f"首轮 7 页，另测 {len(audit['supplement'])} 页。共同集每场景取首张全员完成页，补入{'、'.join(audit['used'])}。首轮失败保留在交付指标。"
    return dict(title=f"五模型选型 · {len(common)} 场景 · {len(rows)} 题",rows=rows,models=meta,
                task='控件定位',type='CloseAI · 同页多目标',pageSeed=log['seed'],
                finger='cloud-v3 · 32 · first complete per scene',subsetNote=note,audit=audit)


if __name__=='__main__':
    folder=Path('docs/pro')
    d=measure(json.loads((folder/'requests35.json').read_text('utf8')))
    (folder/'five-models.json').write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(d['audit'],ensure_ascii=False))
