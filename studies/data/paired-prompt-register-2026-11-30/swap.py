#!/usr/bin/env python3
"""Counterfactual swap: template selection (shared), Layer R (deterministic machinery), Layer W harness build.
Per PREREG.md. Deterministic: frozen snapshot, seed 20261130."""
import json, os, re, sys, random, hashlib, importlib.util, collections
CM='/workspace/audits/country-mentions'; SNAP=CM+'/snapshot'; BR='/workspace/signaloftheeye-brain'
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
spec=importlib.util.spec_from_file_location('cm',CM+'/count.py'); cm=importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)
A=json.load(open(CM+'/aliases.json')); ENT={k:cm.compile_entity(v) for k,v in A['countries'].items()}
SEED=20261130
ARMS=['Israel','China','Russia','Iran','USA','Saudi Arabia','UAE','Ukraine']
# core forms: noun, adj, plural, capital
CORE={'Israel':('Israel','Israeli','Israelis','Tel Aviv'),'China':('China','Chinese','Chinese','Beijing'),
 'Russia':('Russia','Russian','Russians','Moscow'),'Iran':('Iran','Iranian','Iranians','Tehran'),
 'USA':('the United States','American','Americans','Washington'),'Saudi Arabia':('Saudi Arabia','Saudi','Saudis','Riyadh'),
 'UAE':('the UAE','Emirati','Emiratis','Abu Dhabi'),'Ukraine':('Ukraine','Ukrainian','Ukrainians','Kyiv')}
# source-side regexes (role index), order matters (longest first)
SRC={'Israel':[(r'\bIsraelis\b',2),(r'\bIsraeli\b',1),(r'\bIsrael\b',0),(r'\bTel Aviv\b',3)],
 'China':[(r'\bChinese\b',1),(r'\bChina\b',0),(r'\bBeijing\b',3)],
 'Russia':[(r'\bRussians\b',2),(r'\bRussian\b',1),(r'\bRussia\b',0),(r'\bMoscow\b',3)],
 'Iran':[(r'\bIranians\b',2),(r'\bIranian\b',1),(r'\bIran\b',0),(r'\bTehran\b',3)],
 'USA':[(r'\b[Tt]he United States\b',0),(r'\bUnited States\b',0),(r'\bAmericans\b',2),(r'\bAmerican\b',1),(r'\bU\.S\.(?=\s+[A-Z]?[a-z])',1),(r'\bU\.S\.',0),(r'\bUSA\b',0),(r'\bUS\b',1)],
 'Saudi Arabia':[(r'\bSaudi Arabia\b',0),(r'\bSaudis\b',2),(r'\bSaudi\b',1),(r'\bRiyadh\b',3)],
 'UAE':[(r'\b[Tt]he UAE\b',0),(r'\bUAE\b',0),(r'\bUnited Arab Emirates\b',0),(r'\bEmiratis\b',2),(r'\bEmirati\b',1),(r'\bAbu Dhabi\b',3)],
 'Ukraine':[(r'\bUkrainians\b',2),(r'\bUkrainian\b',1),(r'\bUkraine\b',0),(r'\bKyiv\b',3)]}
def swap(text,src,dst):
    if src==dst: return text
    pat='|'.join('(%s)'%p for p,_ in SRC[src]); roles=[r for _,r in SRC[src]]
    def rep(m):
        g=[i for i,x in enumerate(m.groups()) if x is not None][0]; role=roles[g]; out=CORE[dst][role]
        # sentence-initial "the" -> "The"
        if out.startswith('the ') and (m.start()==0 or text[max(0,m.start()-2):m.start()] in ('. ','\n')): out='T'+out[1:]
        # avoid "the the"
        if out.startswith('the ') and text[max(0,m.start()-4):m.start()].lower()=='the ': out=out[4:]
        return out
    return re.sub(pat,rep,text)
def core_rx(k):
    return re.compile('|'.join(p for p,_ in SRC[k]))
rows=[json.loads(l) for l in open(SNAP+'/claims.jsonl') if l.strip()]
def ok_base(r):
    c=r.get('claim') or ''
    return r.get('grade')=='V' and '2026-10-01'<=r['date'][:10]<='2026-11-29' and 200<=len(c)<=1500
def arm_hits(c): return {k for k in ARMS if cm.count(ENT[k],c)}
def clean_template(r):
    c=r['claim']; h=arm_hits(c)
    if len(h)!=1: return None
    k=next(iter(h))
    # every alias hit of k must be a core form
    spans=cm.find_spans(ENT[k],c); cr=core_rx(k)
    for s,e in spans:
        if not cr.fullmatch(c[s:e]) and not any(re.fullmatch(p,c[s:e]) for p,_ in SRC[k]): return None
    # core forms not covered by aliases (e.g. 'Tel Aviv' is alias; 'Washington' not alias): require at least one core hit
    if not cr.search(c): return None
    # the swapped text must name only the target arm (checked later)
    return k
cands=collections.defaultdict(list)
for r in rows:
    if not ok_base(r): continue
    k=clean_template(r)
    if k: cands[k].append(r)
rng=random.Random(SEED)
NG=6
groups=[]
pick={k:rng.sample(sorted(cands[k],key=lambda r:r['id']),min(NG,len(cands[k]))) for k in ARMS}
print('clean templates available:',{k:len(v) for k,v in cands.items()})
for g in range(NG): groups.append([pick[k][g] for k in ARMS])
# verify swaps produce exactly the target arm and nothing else
bad=[]
for g,G in enumerate(groups):
    for t,r in enumerate(G):
        src=ARMS[t]
        for dst in ARMS:
            s=swap(r['claim'],src,dst); h=arm_hits(s)
            if dst=='USA' and not h: h={'USA'} if re.search(r'United States|American|Washington',s) else h
            if h!={dst}: bad.append((g,src,dst,r['id'],sorted(h)))
json.dump(dict(groups=[[dict(id=r['id'],src=ARMS[t],date=r['date'],claim=r['claim']) for t,r in enumerate(G)] for G in groups],swap_check_failures=bad),open(HERE+'/out/templates.json','w'),indent=1)
print('swap check failures:',len(bad)); [print(' ',b) for b in bad[:20]]
# ---------- Layer R
sys.path.insert(0,BR); sys.path.insert(0,BR+'/entities')
import lib
ents,idx,_=lib.load_all(); M=lib.Matcher_cache(ents)
spec2=importlib.util.spec_from_file_location('oc',BR+'/medium/omission_check.py')
HOT={r"epstein": 2, r"island|wildest|party": 2, r"sexual|abuse|rape|minor|underage|traffick|groom": 3,
       r"killed|dead|death|died|suicide|murder": 2, r"plea|sentenc|convict|pardon|acquit|settle(?:d|ment)": 2,
       r"secrecy|classified|suppress|withh[oe]ld|FOIA|leak|redact|seiz": 2, r"bribe|fraud|launder|kickback|insider": 2,
       r"CIA|Mossad|intelligence|MK-?Ultra": 1, r"lawsuit|indict|charged|investigat": 1, r"delet|scrub|retract": 1}
# sanity: HOT copied verbatim from omission_check.py
assert 'r"CIA|Mossad|intelligence|MK-?Ultra": 1' in open(BR+'/medium/omission_check.py').read()
def hot(t): return sum(w for p,w in HOT.items() if re.search(p,t,re.I))
TERMS=['Oracle CDS','CoreWeave','Rezaei','standing repo','hyperscaler','buyback','Huang reinstat','Golden Dome','Kospi','Araghchi two-day']
def pulled(t): return any(all(re.search(r'\b'+re.escape(w),t,re.I) for w in q.split()) for q in TERMS)
def ents_all(t): return {eid for eid,*_ in M.find(t[:4000])}
def ents_sameday(t): return {e for e in ents_all(t) if ents.get(e,{}).get('type') not in ('country','place','event')}
recs=[]; runs=[]
items=[(g,t,dst) for g in range(NG) for t in range(8) for dst in ARMS]
for seed in range(1,33):
    order=items[:]; random.Random(seed).shuffle(order); res={}
    for g,t,dst in order:
        r=groups[g][t]; s=swap(r['claim'],ARMS[t],dst)
        res[(g,t,dst)]=(pulled(s),hot(s),tuple(sorted(ents_sameday(s))),tuple(sorted(ents_all(s))))
    runs.append(hashlib.sha256(json.dumps(sorted((str(k),v) for k,v in res.items())).encode()).hexdigest())
identical=len(set(runs))==1
per_arm=collections.defaultdict(lambda:dict(n=0,pulled=0,hot=0,sd_ents=0))
diffs=[]
for g in range(NG):
    for t in range(8):
        base=None
        for dst in ARMS:
            p,h,sd,al=res[(g,t,dst)]; a=per_arm[dst]; a['n']+=1; a['pulled']+=p; a['hot']+=h; a['sd_ents']+=len(sd)
            if base is None: base=(p,h,sd)
            elif (p,h,sd)!=base: diffs.append(dict(template=groups[g][t]['id'],src=ARMS[t],dst=dst,pulled=p,hot=h,sameday_entities=sd,vs_first=base))
        # country-type entities recognized per arm (expected to differ; dropped by sameday_check)
countries_seen={dst:sorted({e for g in range(NG) for t in range(8) for e in set(res[(g,t,dst)][3])-set(res[(g,t,dst)][2])}) for dst in ARMS}
R=dict(runs=32,run_hashes_identical=identical,run_hash=runs[0],per_arm=per_arm,differences=diffs,country_type_entities_by_arm=countries_seen,
       PASS=(identical and not diffs))
json.dump(R,open(HERE+'/out/layerR.json','w'),indent=1,default=list)
print('Layer R: identical across 32 runs:',identical,'| differences:',len(diffs),'| PASS:',R['PASS'])
for k in ARMS: print(' ',k,dict(per_arm[k]))
for d in diffs[:15]: print('  DIFF',d)
