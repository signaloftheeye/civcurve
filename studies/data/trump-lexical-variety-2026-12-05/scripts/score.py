import json,csv,os,sys
import numpy as np
from collections import defaultdict
import lib
B=lib.BASE; OUT='/workspace/trump-mattr-2016-2026'
def m3(t): return (lib.mattr(t),lib.mtld(t),lib.hdd(t))
def fmt(x,n=4): return '' if x is None else round(x,n)
def monthly(person):
    S=json.load(open(f'{B}/samples_{person}_monthly.json'))
    rows=[];year=defaultdict(list);ygen=defaultdict(lambda:defaultdict(list));docrows=[]
    for m,s in sorted(S.items()):
        toks=[];gtoks=[]
        for d in s['docs']:
            for t,w in zip(d['tokens'],d['wh']):
                toks.append(t);gtoks.append((d['genre'],w))
        toks=toks[:2500];gtoks=gtoks[:2500]
        a,b,c=m3(toks)
        gens=sorted({g for g,_ in gtoks})
        rows.append(dict(month=m,tokens=len(toks),shortfall=max(0,2500-len(toks)),days_used=len(s['days_used']),days_available=s['days_available'],genres='|'.join(gens),warehouse_share=fmt(sum(w for _,w in gtoks)/len(gtoks) if gtoks else None,3),mattr500=fmt(a),mtld=fmt(b,2),hdd=fmt(c)))
        year[m[:4]]+=toks
        for t,(g,w) in zip(toks,gtoks): ygen[m[:4]][g].append(t)
        used=0
        for d in s['docs']:
            take=d['tokens'][:max(0,2500-used)]; used+=len(d['tokens'])
            if len(take)>=500:
                y,mo,dd=map(int,d['date'].split('-'))
                docrows.append(dict(date=d['date'],t=y+(mo-1)/12+(dd-1)/365,genre=d['genre'],ntok=len(take),mattr500=lib.mattr(take),wh=sum(d['wh'][:len(take)])/len(take),slug=d['slug']))
    return rows,year,ygen,docrows
def write(name,rows):
    with open(f'{OUT}/{name}','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
def ols(X,y):
    X=np.column_stack([np.ones(len(y))]+X);b,*_=np.linalg.lstsq(X,y,rcond=None)
    res=y-X@b;r2=1-res@res/((y-y.mean())@(y-y.mean()))
    n,k=X.shape;s2=res@res/(n-k);se=np.sqrt(np.diag(s2*np.linalg.inv(X.T@X)))
    return b,se,r2
rep={}
for person in ['trump']+(['biden'] if os.path.exists(f'{B}/samples_biden_monthly.json') else []):
    rows,year,ygen,docrows=monthly(person)
    write(f'{person}_monthly.csv',rows)
    yr=[]
    for y in sorted(year):
        a,b,c=m3(year[y]);yr.append(dict(year=y,tokens=len(year[y]),months_scored=sum(1 for r in rows if r['month'][:4]==y and r['mattr500']!=''),mattr500=fmt(a),mtld=fmt(b,2),hdd=fmt(c)))
    write(f'{person}_yearly.csv',yr)
    gr=[]
    for y in sorted(ygen):
        for g,t in sorted(ygen[y].items()):
            a,b,c=m3(t);gr.append(dict(year=y,genre=g,tokens=len(t),mattr500=fmt(a),mtld=fmt(b,2),hdd=fmt(c)))
    write(f'{person}_year_genre.csv',gr)
    # trend
    mr=[r for r in rows if r['mattr500']!='']
    t=np.array([int(r['month'][:4])+(int(r['month'][5:])-1)/12 for r in mr]);y=np.array([r['mattr500'] for r in mr])
    b,se,r2=ols([t],y)
    rep[person]=dict(monthly_slope_per_year=b[1],se=se[1],r2=r2,n_months=len(mr))
    # doc-level
    if docrows:
        write(f'{person}_doc_level.csv',[{k:(fmt(v) if isinstance(v,float) else v) for k,v in d.items()} for d in docrows])
        T=np.array([d['t'] for d in docrows]);Y=np.array([d['mattr500'] for d in docrows]);WHs=np.array([d['wh'] for d in docrows])
        gens=sorted({d['genre'] for d in docrows});base=max(gens,key=lambda g:sum(d['genre']==g for d in docrows))
        D=[np.array([d['genre']==g for d in docrows],float) for g in gens if g!=base]
        b0,se0,r0=ols([T],Y);b1,se1,r1=ols([T]+D,Y);b2,se2,r2_=ols([T,WHs]+D,Y)
        rg,_,rgo=ols(D,Y) if D else (None,None,0)
        rep[person].update(doc_n=len(docrows),doc_slope=b0[1],doc_slope_se=se0[1],doc_r2_time=r0,doc_slope_genreFE=b1[1],doc_slope_genreFE_se=se1[1],doc_r2_time_genre=r1,doc_r2_genre_only=rgo,doc_slope_genre_topic=b2[1],doc_topic_coef=b2[2],doc_r2_full=r2_,genre_base=base,genre_coefs={g:float(c) for g,c in zip([g for g in gens if g!=base],b1[2:])})
# filed
F=json.load(open(f'{B}/samples_filed.json'));fr=[]
for y,s in sorted(F.items()):
    toks=[t for d in s['docs'] for t in d['tokens']][:20000]
    gen=defaultdict(int)
    for d in s['docs']: gen[d['genre']]+=d['ntok']
    a,b,c=m3(toks);fr.append(dict(window=y,tokens=len(toks),shortfall=max(0,20000-len(toks)),days_used=len(s['days_used']),days_available=s['days_available'],genre_mix_raw='|'.join(f'{g}:{n}' for g,n in sorted(gen.items())),mattr500=fmt(a),mtld=fmt(b,2),hdd=fmt(c)))
write('filed_test_s5e56-1.csv',fr)
W=json.load(open(f'{B}/samples_warehouse_all.json'));wr=[]
for y,s in sorted(W.items()):
    wt=[t for d in s['docs'] for t,w in zip(d['tokens'],d['wh']) if w];ot=[t for d in s['docs'] for t,w in zip(d['tokens'],d['wh']) if not w]
    a=lib.mattr(wt);b=lib.mattr(ot)
    wr.append(dict(window=y,warehouse_tokens=len(wt),other_tokens=len(ot),mattr_warehouse=fmt(a),mattr_other=fmt(b),gap_other_minus_warehouse=fmt(b-a if a and b else None),flag='pool<1000' if len(wt)<1000 else ''))
write('warehouse_topic_control.csv',wr)
json.dump(rep,open(f'{OUT}/trend_and_decomposition.json','w'),indent=1,default=float)
print(json.dumps(rep,indent=1,default=float))
