"""V36: reproducible delivery audit. No inference, downloads or state mutations."""
import argparse
import hashlib
import json
import random
from itertools import combinations
from pathlib import Path
from statistics import mean

if __package__:
    from .measure import measure, rows_for
else:
    from measure import measure, rows_for


def paired(rows, left, right, seed=32):
    # Keep all targets on a page together and resample within each scene.
    strata = {}
    for q in rows:
        pages = strata.setdefault(q['scene'], {})
        pages.setdefault(q['page'], []).append(int(q['hits'][left])-int(q['hits'][right]))
    groups = [[mean(v) for v in p.values()] for p in strata.values()]
    n = sum(map(len, groups))
    changes = [x for a in groups for x in a]
    result = dict(pair=[left,right], pages=n, wins=sum(v>0 for v in changes),
                  ties=changes.count(0), losses=sum(v<0 for v in changes),
                  delta=mean(map(mean,groups)) if n else None, interval95=None)
    if n >= 30 and min(map(len,groups)) >= 2:
        rng=random.Random(seed)
        samples=sorted(mean(mean(rng.choices(a,k=len(a))) for a in groups) for _ in range(2000))
        result.update(interval95=[samples[49],samples[1949]], resamples=2000, seed=seed)
    return result


def billing(attempts, hits):
    # Every non-cached attempt, including retries and failures, needs a receipt.
    calls=[a for a in attempts if not a['cached']]
    if not calls or any(not a.get('receipt') or type(a.get('fen'))!=int or a['fen']<0 for a in calls):
        return dict(totalFen=None, perHitFen=None)
    total=sum(a['fen'] for a in calls)
    return dict(totalFen=total,perHitFen=total/hits if hits else None)


def audit(log, d):
    shared={q['page'] for q in d['rows']}
    ledger=[]
    for p in log['pages']:
        targets=list(rows_for(p))
        requests=[]
        for i,r in enumerate(p['results']):
            data=r['data'] or {}
            states={}
            for q in targets:
                code='hit' if q['hits'][i] else 'outside_box'
                if q['invalid'][i]:
                    code='unknown_output' if data else 'unknown_failure'
                states[q['id']]=code
            requests.append(dict(state=r['state'], cached=r['cached'], targets=states,
                                 at=data.get('at'),ms=data.get('ms'),tokens=data.get('tokens')))
        ledger.append(dict(scene=p['scene'],ordinal=p['ordinal'],page=p['sha'],
                           shared=p['sha'] in shared,requests=requests))
    models=range(len(log['models']))
    leave=[]
    for scene in dict.fromkeys(q['scene'] for q in ledger):
        subset=[q for q in d['rows'] if q['scene']!=scene]
        leave.append(dict(scene=scene,n=len(subset),hits=[sum(q['hits'][i] for q in subset) for i in models]))
    return dict(version='requests35 / audit-36',ledger=ledger,leaveOut=leave,
                pairs=[paired(d['rows'],i,j) for i,j in combinations(models,2)],
                cost=[billing([p['requests'][i] for p in ledger],s['primaryHits'])
                      for i,s in enumerate(d['audit']['stats'])],taskMs=None,cacheWaitMs=None)


def verified(folder):
    raw=(folder/'requests35.json').read_bytes()
    log=json.loads(raw)
    d=measure(log)
    if d!=json.loads((folder/'five-models.json').read_bytes()):
        raise ValueError('Replay differs from frozen five-models.json')
    d['review']=audit(log,d)
    d['review']['sha256']=hashlib.sha256(raw).hexdigest()
    d['review']['annotation']=json.loads((folder/'v36/W196.json').read_bytes())
    return d


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=Path('dist/review36'))
    ap.add_argument('--assets', type=Path, help='optional existing Pages checkout with web/')
    a=ap.parse_args()
    from report_sample import build_sample
    web=Path('web/bank/pro.js')
    src=(web if web.exists() else Path('bank/pro.js')).read_text('utf8')
    renderer=src[src.index(' function experiment(root,sets,state,host)'):src.index(' function present(node,groups,drill=false,extra=[])')]
    a.out.mkdir(parents=True,exist_ok=True)
    d=build_sample(a.out,renderer,a.assets,allow_missing=a.assets is None)
    (a.out/'audit.json').write_bytes((json.dumps(d['review'],ensure_ascii=False,indent=2)+'\n').encode())
    print((a.out/'comparison.html').resolve(),len(d['rows']),'targets',len(d['pictures']),'screenshots')
