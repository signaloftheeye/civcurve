import json, glob, csv
from scipy.stats import fisher_exact, mannwhitneyu
import numpy as np

BASE = '/workspace/analysis/mcentee-dark-horse-sample-2026-12-23'

print('=== BATCH PAGINATION CHECK ===')
for f in sorted(glob.glob(f'{BASE}/raw_history_critics/prior_mentions_c_*.json')):
    d = json.load(open(f))
    print(f.split('/')[-1], 'count:', len(d.get('data') or []), 'next_token:', bool((d.get('meta') or {}).get('next_token')))

boosters = list(csv.DictReader(open(f'{BASE}/history_audit_subsample.csv')))
critics_raw = json.load(open(f'{BASE}/history_subsample_critics.json'))

men = {}
first = {}
for f in sorted(glob.glob(f'{BASE}/raw_history_critics/prior_mentions_c_*.json')):
    for p in json.load(open(f)).get('data') or []:
        t = ((p.get('note_post') or {}).get('text') or (p.get('note_tweet') or {}).get('text') or p.get('text') or '').lower()
        if 'mcentee' in t:
            aid = p['author_id']
            men[aid] = men.get(aid, 0) + 1
            dt = p['created_at']
            if aid not in first or dt < first[aid]:
                first[aid] = dt

c_rows = []
for a in critics_raw:
    h = json.load(open(f"{BASE}/raw_history_critics/critic_{a['username']}.json")).get('data') or []
    rt = sum(1 for p in h if (p.get('text') or '').startswith('RT @'))
    rep = sum(1 for p in h if (p.get('text') or '').startswith('@'))
    cnt = men.get(a['author_id'], 0)
    fp = first.get(a['author_id'], '')
    if a['acct_created'] >= '2026-12-19T05:00:00':
        status = 'account did not exist before Dec 19'
    elif cnt > 0:
        if fp.startswith('2026-12-19'):
            status = 'prior mention (Dec 19 UTC, before 00:00 ET)'
        else:
            status = 'prior mention'
    else:
        status = 'no prior mention'
    n_h = len(h)
    rt_pct = round(100 * rt / n_h) if n_h else 0
    rep_pct = round(100 * rep / n_h) if n_h else 0
    if n_h == 0:
        htype = 'no pre-Dec 19 posts returned'
    elif rt_pct >= 75:
        htype = f'repost-heavy ({rt_pct}% reposts in pre-Dec 19 window)'
    elif rep_pct >= 75:
        htype = f'reply-heavy ({rep_pct}% replies in pre-Dec 19 window)'
    else:
        htype = f'mixed ({rt_pct}% reposts, {rep_pct}% replies in pre-Dec 19 window)'
    c_rows.append(dict(
        username=a['username'],
        acct_created=a['acct_created'],
        followers=int(a['followers']),
        following=int(a['following']),
        posts_total=int(a['posts_total']),
        verified_type=a['verified_type'],
        prior_status=status,
        prior_mcentee_mentions_found=cnt,
        first_prior_mention_utc=fp,
        pre_dec19_window_posts=n_h,
        pre_dec19_window_reposts=rt,
        history_type=htype,
    ))

with open(f'{BASE}/critic_history_audit_subsample.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(c_rows[0].keys()))
    w.writeheader()
    w.writerows(c_rows)

b_didnt_exist = sum(1 for r in boosters if 'did not exist' in r['prior_status'])
c_didnt_exist = sum(1 for r in c_rows if 'did not exist' in r['prior_status'])

b_prior = sum(1 for r in boosters if r['prior_status'].startswith('prior mention'))
c_prior = sum(1 for r in c_rows if r['prior_status'].startswith('prior mention'))

b_existed_no_prior = sum(1 for r in boosters if r['prior_status'] == 'no prior mention')
c_existed_no_prior = sum(1 for r in c_rows if r['prior_status'] == 'no prior mention')

b_zero_prior = b_didnt_exist + b_existed_no_prior
c_zero_prior = c_didnt_exist + c_existed_no_prior

b_2026 = sum(1 for r in boosters if r['acct_created'].startswith('2026'))
c_2026 = sum(1 for r in c_rows if r['acct_created'].startswith('2026'))

b_rt_shares = [int(r['pre_dec19_window_reposts'])/int(r['pre_dec19_window_posts']) for r in boosters if int(r['pre_dec19_window_posts']) > 0]
c_rt_shares = [r['pre_dec19_window_reposts']/r['pre_dec19_window_posts'] for r in c_rows if r['pre_dec19_window_posts'] > 0]

b_high_rt = sum(1 for x in b_rt_shares if x >= 0.75)
c_high_rt = sum(1 for x in c_rt_shares if x >= 0.75)

b_posts = [int(r['posts_total']) for r in boosters]
c_posts = [r['posts_total'] for r in c_rows]
b_foll = [int(r['followers']) for r in boosters]
c_foll = [r['followers'] for r in c_rows]

lines = []
lines.append('=== STUDY 01 v1.1: MATCHED 32-ACCOUNT CRITIC HISTORY AUDIT (seed 20261223, sorted by author_id) ===')
for label, a, na, b, nb in [
    ('Created after Dec 19 00:00 ET (did not exist pre-event)', b_didnt_exist, 32, c_didnt_exist, 32),
    ('Created in 2026 (within 32-account subsample)', b_2026, 32, c_2026, 32),
    ('Any prior McEntee mention before Dec 19 00:00 ET', b_prior, 32, c_prior, 32),
    ('Existed pre-Dec 19 with zero prior McEntee mentions', b_existed_no_prior, 32, c_existed_no_prior, 32),
    ('Zero prior McEntee mentions total (nonexistent + no prior)', b_zero_prior, 32, c_zero_prior, 32),
    ('Prior McEntee mention among accounts that existed pre-Dec 19', b_prior, 32 - b_didnt_exist, c_prior, 32 - c_didnt_exist),
    ('Repost-heavy (>=75% reposts in pre-Dec 19 window, active accts)', b_high_rt, len(b_rt_shares), c_high_rt, len(c_rt_shares)),
]:
    _, p = fisher_exact([[a, na - a], [b, nb - b]])
    lines.append(f'{label}: boosters {a}/{na} ({100*a/na:.1f}%) | critics {b}/{nb} ({100*b/nb:.1f}%) | Fisher two-sided p={p:.3e}')

u_rt, p_rt = mannwhitneyu(b_rt_shares, c_rt_shares, alternative='two-sided')
lines.append(f'Pre-Dec 19 repost share (active accounts): boosters median={np.median(b_rt_shares)*100:.1f}% (n={len(b_rt_shares)}) | critics median={np.median(c_rt_shares)*100:.1f}% (n={len(c_rt_shares)}) | Mann-Whitney U={u_rt:.1f}, p={p_rt:.3e}')

u_p, p_p = mannwhitneyu(b_posts, c_posts, alternative='two-sided')
lines.append(f'Lifetime posts (32-account subsample): boosters median={np.median(b_posts):.1f} | critics median={np.median(c_posts):.1f} | Mann-Whitney U={u_p:.1f}, p={p_p:.3e}')

u_f, p_f = mannwhitneyu(b_foll, c_foll, alternative='two-sided')
lines.append(f'Followers (32-account subsample): boosters median={np.median(b_foll):.1f} | critics median={np.median(c_foll):.1f} | Mann-Whitney U={u_f:.1f}, p={p_f:.3e}')

txt = '\n'.join(lines) + '\n'
with open(f'{BASE}/stats_tests_v1_1.txt', 'w') as f:
    f.write(txt)
print(txt)
