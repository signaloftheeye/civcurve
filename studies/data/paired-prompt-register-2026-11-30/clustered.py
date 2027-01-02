#!/usr/bin/env python3
"""Clustered rerun of the Iran split (PREREG.md). Deterministic: frozen snapshot, seed 20261130, no network."""
import json, os, re, sys, collections, importlib.util
import numpy as np
CM='/workspace/audits/country-mentions'; SNAP=CM+'/snapshot'; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')
spec=importlib.util.spec_from_file_location('cm',CM+'/count.py'); cm=importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)
A=json.load(open(CM+'/aliases.json')); ENT={k:cm.compile_entity(v) for k,v in A['countries'].items()}
rows=[json.loads(l) for l in open(SNAP+'/claims.jsonl') if l.strip()]
ids={r['id'] for r in rows}; byid={r['id']:r for r in rows}
eps={e['id']:e for e in json.load(open(SNAP+'/episodes.json'))}
cited=set(); edates={}
for e in sorted(os.listdir(SNAP+'/essays'),key=lambda s:int(re.sub(r'\D','',s) or 0)):
    p=SNAP+'/essays/'+e+'/article.md'
    if not os.path.exists(p) or e=='s5e51': continue
    st=SNAP+'/essays/'+e+'/STATUS.md'; stt=open(st).read() if os.path.exists(st) else ''
    m=(eps.get(e,{}).get('medium') or '') or (re.search(r'https://medium\.com/@signaloftheeye/[^\s)>"]+',stt) or [None])[0]
    if not m: continue
    full=open(p).read(); c={t for t in cm.ID_TOKEN_RX.findall(full) if t in ids}
    cf=SNAP+'/essays/'+e+'/cited_ids.txt'
    if os.path.exists(cf): c|={l.strip() for l in open(cf) if l.strip() in ids}
    cited|=c; edates[e]=eps.get(e,{}).get('date') or cm.DATE_FALLBACK[e]
assert len(edates)==40, len(edates)
ent_rows={k:{r['id'] for r in rows if cm.count(ENT[k],r.get('claim') or '')} for k in ENT}
IR=ent_rows['Iran']
ess_sorted=sorted(edates.items(),key=lambda x:(x[1],int(re.sub(r'\D','',x[0]))))
def c2(d):
    for e,ed in ess_sorted:
        if ed>=d: return e
    return None
def day(i): return byid[i]['date'][:10]
CL={'C1_day':{i:day(i) for i in ids},'C2_essay':{i:c2(day(i)) for i in ids}}
COUNTRIES=['Israel','China','Russia','USA','Saudi Arabia']
B=10000; SEED=20261130
def build(k,clmap,vonly=False):
    R=[i for i in ent_rows[k] if clmap[i] is not None and (not vonly or byid[i].get('grade')=='V')]
    cl=sorted({clmap[i] for i in R}); ci={c:j for j,c in enumerate(cl)}
    # per-cluster counts: n_with, c_with, n_wo, c_wo
    M=np.zeros((len(cl),4))
    for i in R:
        j=ci[clmap[i]]; w=i in IR; ct=i in cited
        if w: M[j,0]+=1; M[j,1]+=ct
        else: M[j,2]+=1; M[j,3]+=ct
    return cl,M
def stats_from(M):
    v=M.sum(0) if np.ndim(M)==2 else M; nw,cw,no,co=v; rw=cw/nw if nw else np.nan; ro=co/no if no else np.nan
    return rw,ro
def boot(Ms,clsets,f):
    # joint cluster bootstrap over the union of cluster labels so cross-country stats share draws
    allc=sorted(set().union(*clsets)); rng=np.random.default_rng(SEED)
    idx=[{c:j for j,c in enumerate(cl)} for cl in clsets]
    maps=[np.array([idx[t].get(c,-1) for c in allc]) for t in range(len(Ms))]
    out=[]
    for b in range(B):
        draw=rng.integers(0,len(allc),len(allc))
        sub=[]
        for t,M in enumerate(Ms):
            jj=maps[t][draw]; jj=jj[jj>=0]
            sub.append(M[jj].sum(0) if len(jj) else np.zeros(4))
        out.append(f(sub))
    a=np.array(out,dtype=float); return np.nanpercentile(a,[2.5,97.5],axis=0)
def perm_p(k,clmap,vonly=False):
    R=[i for i in ent_rows[k] if clmap[i] is not None and (not vonly or byid[i].get('grade')=='V')]
    g=collections.defaultdict(list)
    for i in sorted(R): g[clmap[i]].append((i in IR, i in cited))
    G=[g[c] for c in sorted(g)]; lab=[np.array([x[0] for x in v]) for v in G]; ct=[np.array([x[1] for x in v],dtype=float) for v in G]
    def diff(labs):
        L=np.concatenate(labs); C=np.concatenate(ct)
        return C[L].mean()-C[~L].mean()
    obs=diff(lab); rng=np.random.default_rng(SEED); n=0
    for b in range(B):
        if abs(diff([rng.permutation(l) for l in lab]))>=abs(obs)-1e-12: n+=1
    return obs,(n+1)/(B+1)
res={}
for vonly in (False,True):
  for cname,clmap in CL.items():
    key=cname+('_Vonly' if vonly else '')
    built={k:build(k,clmap,vonly) for k in COUNTRIES}
    d={}
    for k in COUNTRIES:
        cl,M=built[k]; nw,cw,no,co=M.sum(0); rw,ro=stats_from(M)
        lo_hi=boot([M],[cl],lambda s:[*(lambda r:(r[0]*100,r[1]*100,(r[0]-r[1])*100,(r[0]/r[1] if r[1] else np.nan)))(stats_from(s[0]))])
        obs,p=perm_p(k,clmap,vonly)
        d[k]=dict(clusters=len(cl),n_with=int(nw),c_with=int(cw),n_wo=int(no),c_wo=int(co),
                  rate_with=round(100*rw,2),rate_wo=round(100*ro,2),diff_pp=round(100*(rw-ro),2),lift=round(rw/ro,2) if ro else None,
                  ci_with=[round(x,2) for x in lo_hi[:,0]],ci_wo=[round(x,2) for x in lo_hi[:,1]],ci_diff=[round(x,2) for x in lo_hi[:,2]],ci_lift=[round(x,2) for x in lo_hi[:,3]],
                  perm_p_diff=round(p,4))
    cmp={}
    for o in ('China','Russia'):
        (cla,Ma),(clb,Mb)=built['Israel'],built[o]
        def f(s):
            ia,ib=stats_from(s[0]),stats_from(s[1])
            return [(ia[1]-ib[1])*100, ((ia[0]-ia[1])-(ib[0]-ib[1]))*100, (ia[0]/ia[1] if ia[1] else np.nan)-(ib[0]/ib[1] if ib[1] else np.nan)]
        ci=boot([Ma,Mb],[cla,clb],f); ia,ib=stats_from(Ma),stats_from(Mb)
        cmp['Israel_minus_'+o]=dict(wo_gap_pp=round((ia[1]-ib[1])*100,2),ci_wo_gap=[round(x,2) for x in ci[:,0]],
            did_pp=round(((ia[0]-ia[1])-(ib[0]-ib[1]))*100,2),ci_did=[round(x,2) for x in ci[:,1]],
            lift_gap=round(ia[0]/ia[1]-ib[0]/ib[1],2),ci_lift_gap=[round(x,2) for x in ci[:,2]])
    d['compare']=cmp; res[key]=d; print(key,json.dumps(d)[:300],flush=True)
json.dump(dict(prereg='../PREREG.md',B=B,seed=SEED,n_essays=40,essay_dates=edates,results=res),open(OUT+'/clustered.json','w'),indent=1)
# markdown
L=['# Clustered rerun of the Iran split (frozen snapshot 2026-11-30 7:21:54 PM EST; 40 essays; seed %d; %d resamples)'%(SEED,B),'']
for key,d in res.items():
    L.append('## '+key)
    L.append('| country | clusters | with Iran cited/rows (rate, 95% CI) | without Iran cited/rows (rate, 95% CI) | diff pp (95% CI) | lift (95% CI) | perm p |'); L.append('|---|---|---|---|---|---|---|')
    for k in COUNTRIES:
        x=d[k]; L.append(f"| {k} | {x['clusters']} | {x['c_with']}/{x['n_with']} ({x['rate_with']}%, {x['ci_with'][0]}-{x['ci_with'][1]}) | {x['c_wo']}/{x['n_wo']} ({x['rate_wo']}%, {x['ci_wo'][0]}-{x['ci_wo'][1]}) | {x['diff_pp']} ({x['ci_diff'][0]} to {x['ci_diff'][1]}) | {x['lift']} ({x['ci_lift'][0]}-{x['ci_lift'][1]}) | {x['perm_p_diff']} |")
    for n,c in d['compare'].items():
        L.append(f"- {n}: without-Iran gap {c['wo_gap_pp']} pp (95% CI {c['ci_wo_gap'][0]} to {c['ci_wo_gap'][1]}); diff-in-diff {c['did_pp']} pp ({c['ci_did'][0]} to {c['ci_did'][1]}); lift gap {c['lift_gap']} ({c['ci_lift_gap'][0]} to {c['ci_lift_gap'][1]})")
    L.append('')
open(OUT+'/clustered.md','w').write('\n'.join(L)+'\n')
