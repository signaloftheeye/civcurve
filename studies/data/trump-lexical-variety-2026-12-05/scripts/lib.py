import json,glob,os,re,random,subprocess,time,unicodedata,math
from collections import Counter
SEED=20261204
BASE='/tmp/trump-mattr-2016-2026'
FULL={'Interview','interview','Press Gaggle'}
AFTERQ={'Press Conference','Press Briefing'}
QAONLY={'Remarks','Speech'}
SPK={'trump':'Donald Trump','biden':'Joe Biden'}
def load_index(person):
    d='idx' if person=='trump' else 'idx_biden'
    rows=[]
    for f in sorted(glob.glob(f'{BASE}/{d}/*.json')): rows+=json.load(open(f)).get('data',[])
    seen=set();out=[]
    for r in rows:
        if r['slug'] in seen: continue
        seen.add(r['slug']);out.append(r)
    return out
def spk_words(r,name):
    return sum((s.get('speaker_words') or 0) for s in ((r.get('document') or {}).get('speakers') or []) if s.get('speaker')==name)
def has_q(r):
    return any(s.get('speaker')=='Question' for s in ((r.get('document') or {}).get('speakers') or []))
def genre(r):
    t=r.get('record_type')
    if t in FULL: return 'Interview' if t.lower()=='interview' else t
    if t in AFTERQ: return t
    if t in QAONLY and has_q(r): return 'Q&A (from Remarks/Speech)'
    return None
def qualifying(person,start='2016-01-01',end='2026-12-04'):
    name=SPK[person]
    return [r for r in load_index(person) if genre(r) and start<=r['date']<=end and spk_words(r,name)>=50]
def fetch(person,slug):
    f=f'{BASE}/tx/{person}--{slug}.json'
    if os.path.exists(f): return json.load(open(f))
    for t in range(5):
        r=subprocess.run(['curl','-s','-A','Mozilla/5.0',f'https://rollcall.com/api/factbase/transcripts?person={person}&slug={__import__('urllib.parse').parse.quote(slug)}&speaker_flag=1'],capture_output=True)
        try: d=json.loads(r.stdout); break
        except Exception: time.sleep(3)
    else: raise RuntimeError(slug)
    json.dump(d,open(f,'w')); time.sleep(0.2); return d
def turns(person,r):
    """return list of (speaker,text) and the trump-turn filter applied"""
    d=fetch(person,r['slug']); segs=sorted(d.get('data',[]),key=lambda s:s.get('sequence') or 0)
    name=SPK[person]; g=genre(r)
    started = g in ('Interview','Press Gaggle')
    out=[];prevq=''
    for s in segs:
        sp=s.get('speaker'); tx=s.get('text') or ''
        if sp=='Question':
            started=True; prevq=tx; out.append(('Q',tx)); continue
        if sp==name and started: out.append(('T',tx))
        elif sp!=name: out.append(('O',tx))
    return out
NUM=re.compile(r"\$?\d[\d,.:/]*%?")
TOK=re.compile(r"<num>|[a-z]+(?:['-][a-z]+)*")
def tokenize(t):
    t=unicodedata.normalize('NFKC',t).replace('\u2019',"'").replace('\u2018',"'").lower()
    t=re.sub(r'\[[^\]]*\]|\([^)]*\)',' ',t)
    t=t.replace('--',' ').replace('\u2013',' ').replace('\u2014',' ').replace('...',' ').replace('\u2026',' ')
    t=NUM.sub(' <num> ',t)
    return TOK.findall(t)
def mattr(tok,w=500):
    n=len(tok)
    if n<w: return None
    c=Counter(tok[:w]); s=len(c); tot=s
    for i in range(w,n):
        a=tok[i]; b=tok[i-w]
        c[a]+=1
        if c[a]==1: s+=1
        c[b]-=1
        if c[b]==0: s-=1; del c[b]
        tot+=s
    return tot/(n-w+1)/w
def _mtld_pass(tok,th=0.72):
    f=0.0; types=set(); cnt=0
    for x in tok:
        cnt+=1; types.add(x)
        if len(types)/cnt<=th: f+=1; types=set(); cnt=0
    if cnt>0:
        ttr=len(types)/cnt
        f+= (1-ttr)/(1-th) if ttr<1 else 0
    return len(tok)/f if f>0 else None
def mtld(tok):
    if len(tok)<100: return None
    a=_mtld_pass(tok); b=_mtld_pass(tok[::-1])
    return (a+b)/2 if a and b else None
def hdd(tok,n=42):
    N=len(tok)
    if N<n: return None
    c=Counter(tok); s=0.0
    lc=lambda a,b: math.lgamma(a+1)-math.lgamma(b+1)-math.lgamma(a-b+1)
    tot=lc(N,n)
    for k in c.values():
        if N-k<n: p0=0.0
        else: p0=math.exp(lc(N-k,n)-tot)
        s+=(1-p0)/n
    return s
