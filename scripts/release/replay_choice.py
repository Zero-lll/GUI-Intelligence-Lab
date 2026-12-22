"""Independently check the archived report's export. Never executes a model."""
import json
from pathlib import Path
from statistics import mean
from math import isclose, isfinite
if __package__:
    from .review import verified
else:
    from review import verified


def replay(record):
    d=verified(Path('docs/pro'))
    review=d['review']
    if record['sha256']!=review['sha256'] or record['rows']!=d['rows'] or record['ledger']!=review['ledger'] or record['leaveOut']!=review['leaveOut']:
        raise ValueError('archive or sample mismatch')
    weights=record['weights']
    if set(weights)!={q['scene'] for q in d['rows']} or not sum(weights.values()):
        raise ValueError('invalid strata')
    if any(type(x) not in (int,float) or x<0 or not isfinite(x) for x in [*weights.values(),record['min'],record['wait'],record['penalty']]):
        raise ValueError('invalid configuration')
    ranking=[]
    for i,s in enumerate(d['audit']['stats']):
        accept=(record['budget'] is None and s['p50ms']<=record['wait']*1000
                and 100*s['primaryDone']/d['audit']['originalPages']>=record['complete']
                and 100*s['primaryHits']/s['primaryN']>=record['min'])
        def weighted(q):
            return 1 if q['hits'][i] else -1 if q['invalid'][i] else -record['penalty']
        # The archived common set contains exactly one page in each scene.
        utility=sum(w*mean(weighted(q) for q in d['rows'] if q['scene']==scene)
                    for scene,w in weights.items())/sum(weights.values())
        ranking.append((not accept,-utility,s['p50ms'],s['tokens']/s['hits'],i))
    ranking.sort()
    if len(record['ranking'])!=len(ranking):raise ValueError('incomplete ranking')
    for row, (blocked,loss,ms,tokens,i) in zip(record['ranking'],ranking):
        s=d['audit']['stats'][i]
        expected=dict(id=d['models'][i]['id'],primary=s['primaryHits'],completed=s['primaryDone'],
                      hits=s['hits'],n=s['total'],valid=s['valid'],p50=ms,p90=s['p90ms'])
        if (any(row[k]!=v for k,v in expected.items()) or bool(row['reasons'])!=blocked
            or not isclose(row['utility'],-loss,abs_tol=1e-10) or not isclose(row['tokenPerHit'],tokens)):
            raise ValueError('ranking or score mismatch')
    result=[d['models'][r[-1]]['name'] for r in ranking if not r[0]][:2]
    if result!=record['picks']:raise ValueError('candidate mismatch')
    return result


if __name__=='__main__':
    import sys
    print(replay(json.loads(Path(sys.argv[1]).read_bytes())))
