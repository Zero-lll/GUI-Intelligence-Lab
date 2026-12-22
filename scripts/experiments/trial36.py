"""Append anonymous paired observations outside source control; never accept free text."""
import argparse
import json
from pathlib import Path
from statistics import median


def summarize(records):
    stats={}
    for role in ['product','algorithm']:
        pairs={}
        for r in records:
            if r['role']!=role:continue
            pair=pairs.setdefault(r['session'],{})
            if r['view'] in pair:raise ValueError('duplicate observation')
            pair[r['view']]=r
        complete=[p for p in pairs.values() if len(p)==2]
        stats[role]=dict(pairs=len(complete),incomplete=len(pairs)-len(complete))
        for view in ['old','new']:
            values=[p[view] for p in complete]
            stats[role][view]=dict(medianSeconds=median(v['seconds'] for v in values) if values else None,
                **{k:sum(v[k] for v in values) for k in ['denominator','review','reasons','completed']})
    return stats


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--sample',action='store_true')
    ap.add_argument('--record',nargs=8,metavar=('NUMBER','ROLE','VIEW','SECONDS','DENOM','REVIEW','REASONS','DONE'))
    args=ap.parse_args()
    file=Path('dist/trial36/human.jsonl')
    if args.sample:
        if args.record:ap.error('sample is read-only')
        rows=[dict(session=i,role=role,view=view,seconds=60+i,denominator=1,review=i,reasons=0,completed=i)
              for i,role in enumerate(['product','algorithm']) for view in ['old','new']]
    else:
        rows=[json.loads(line) for line in file.read_text('utf8').splitlines()] if file.exists() else []
        if args.record:
            session,role,view,seconds,*values=args.record
            if (not session.isdecimal() or len(session)>4 or role not in ['product','algorithm']
                or view not in ['old','new'] or not 0<int(seconds)<=7200 or not set(values)<=set('01')):
                ap.error('anonymous session 1–4 digits, role, view, seconds, four binary flags')
            row=dict(session=int(session),role=role,view=view,seconds=int(seconds),
                     **dict(zip(['denominator','review','reasons','completed'],map(int,values))))
            rows.append(row)
            summarize(rows)
            file.parent.mkdir(parents=True,exist_ok=True)
            with file.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(dict(source='synthetic' if args.sample else 'human',result=summarize(rows)),ensure_ascii=False))
