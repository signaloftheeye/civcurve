# NOT pre-registered: sensitivity checks run after the locked result
import json,random,statistics as st,re
from collections import defaultdict,Counter
import lib
W=json.load(open('samples_warehouse_all.json'))
out={}
for y,s in W.items():
    byday=defaultdict(list)
    for d in s['docs']: byday[d['date']].append(d)
    vals=[]
    for k in range(200):
        days=sorted(byday); random.Random(f"SENS|{k}|{y}").shuffle(days); t=[]
        for dd in days:
            if len(t)>=20000: break
            for d in sorted(byday[dd],key=lambda d:d['slug']): t+=d['tokens']
        vals.append(lib.mattr(t[:20000]))
    gen=defaultdict(list)
    for d in s['docs']: gen[d['genre']]+=d['tokens']
    allt=[t for d in s['docs'] for t in d['tokens']]
    rep=sum(1 for a,b in zip(allt,allt[1:]) if a==b)/len(allt)
    out[y]=dict(total_tokens=len(allt),seeds=200,min=min(vals),median=st.median(vals),max=max(vals),
      all_material_mattr=lib.mattr(allt),by_genre={g:(len(t),lib.mattr(t)) for g,t in gen.items()},adjacent_repeat_rate=rep)
# 2026 "lowest" rate across seeds pairing
print(json.dumps(out,indent=1))
# transcription style by year: version labels and repeat rate in monthly samples
S=json.load(open('samples_trump_monthly.json'));idx={r['slug']:r for r in lib.load_index('trump')}
yr=defaultdict(list);ver=defaultdict(Counter)
for m,s in S.items():
    for d in s['docs']:
        yr[m[:4]]+=d['tokens'];ver[m[:4]][idx[d['slug']].get('version')]+=1
for y in sorted(yr):
    t=yr[y];print(y,len(t),'repeat',round(sum(1 for a,b in zip(t,t[1:]) if a==b)/len(t),4),dict(ver[y]))
json.dump(out,open('/workspace/trump-mattr-2016-2026/sensitivity_filed_windows.json','w'),indent=1)
