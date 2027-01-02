import json,random,sys,re
from collections import defaultdict
import lib
person=sys.argv[1]
WH=re.compile(r"\b(nvidia|huang|jensen|semiconductors?|chips?|tsmc|lutnick|epstein|ghislaine|maxwell|jobs report|jobs numbers?|unemployment|payrolls?|nonfarm|bureau of labor|bls|federal reserve|fed|powell|warsh|interest rates?)\b",re.I)
def doc_tokens(r):
    out=[];wh=[];prevq=''
    for k,tx in lib.turns(person,r):
        if k=='Q': prevq=tx; continue
        if k=='O': continue
        tk=lib.tokenize(tx); w=bool(WH.search(tx) or WH.search(prevq))
        out+=tk; wh+=[w]*len(tk); prevq=''
    return out,wh
Q=lib.qualifying(person)
byday=defaultdict(list)
for r in Q: byday[r['date']].append(r)
def draw(key,days,budget):
    days=sorted(days); random.Random(f"{lib.SEED}|{key}").shuffle(days)
    toks=[];docs=[];used=[]
    for d in days:
        if len(toks)>=budget: break
        used.append(d)
        for r in sorted(byday[d],key=lambda r:r['document_id']):
            t,w=doc_tokens(r)
            docs.append(dict(slug=r['slug'],date=d,genre=lib.genre(r),type=r.get('record_type'),title=r.get('record_title'),ntok=len(t),tokens=t,wh=w))
            toks+=t
    return dict(key=key,days_available=len(days),days_used=used,ntok_raw=len(toks),docs=docs,budget=budget)
res={}
pref='' if person=='trump' else 'BIDEN|'
months=sorted({d[:7] for d in byday})
for m in months:
    res[m]=draw(pref+m,[d for d in byday if d[:7]==m],2500)
    print(m,res[m]['ntok_raw'],len(res[m]['days_used']),'/',res[m]['days_available'],flush=True)
json.dump(res,open(f'{lib.BASE}/samples_{person}_monthly.json','w'))
if person=='trump':
    F={}
    for y,end in (('2020','2020-12-31'),('2024','2024-12-31'),('2026','2026-12-04')):
        F[y]=draw('FILED-'+y,[d for d in byday if f'{y}-11-01'<=d<=end],20000)
        print('FILED',y,F[y]['ntok_raw'],flush=True)
    json.dump(F,open(f'{lib.BASE}/samples_filed.json','w'))
    W={}
    for y,end in (('2020','2020-12-31'),('2024','2024-12-31'),('2026','2026-12-04')):
        W[y]=draw('WAREHOUSE-ALL-'+y,[d for d in byday if f'{y}-11-01'<=d<=end],10**9)
        print('WH-all',y,W[y]['ntok_raw'],flush=True)
    json.dump(W,open(f'{lib.BASE}/samples_warehouse_all.json','w'))
print('done')
