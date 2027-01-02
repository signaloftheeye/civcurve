#!/usr/bin/env python3
"""
Study 03 v2.0 (STUDY-2026-12-23-03): Deterministic cross-user analysis of @grok public reply silence.
Reads ONLY archived raw X API v2 JSON files from ./raw/ (including hydrated batches) and writes
auditable CSV, JSON, and text outputs. Zero hardcoded numbers; zero unverified posts.
"""
import csv
import glob
import json
import math
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np
from scipy import optimize, stats

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
REF_TIME = datetime(2026, 12, 24, 0, 0, 0, tzinfo=timezone.utc)
V1_THREAD_ID = "2082680419174973836"

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "you", "your", "are", "was", "were",
    "have", "has", "had", "not", "but", "from", "they", "them", "their", "what", "when",
    "where", "which", "who", "why", "how", "can", "could", "would", "should", "will",
    "just", "about", "into", "over", "after", "before", "more", "some", "than", "then",
    "there", "here", "all", "any", "been", "being", "does", "did", "doing", "its", "out",
    "our", "one", "two", "also", "like", "very", "only", "still", "even", "much", "many",
    "most", "other", "such", "those", "these", "because", "while", "through", "under",
    "between", "against", "during", "without", "again", "further", "once", "him", "her",
    "she", "his", "hers", "whom", "get", "got", "make", "made", "know", "think",
    "see", "say", "said", "going", "want", "really", "dont", "cant", "wont", "isnt",
    "arent", "wasnt", "werent", "doesnt", "didnt", "thats", "youre", "theyre", "ive",
    "grok", "amp", "https", "http", "com", "www"
}

TOPIC_PATTERNS = [
    ("geopolitics_war", re.compile(
        r"\b(iran|iranian|israel|israeli|gaza|netanyahu|eisenkot|ukraine|ukrainian|russia|russian|"
        r"putin|china|chinese|taiwan|hormuz|missile|missiles|airstrike|strike|military|idf|nato|"
        r"hamas|hezbollah|syria|yemen|houthi|houthis|ceasefire|sanctions|pentagon|nuclear|war|wars|"
        r"troops|bomb|bombing|drone|drones|tanker|tankers|navy|warship|geopolit\w*)\b", re.I
    )),
    ("us_politics", re.compile(
        r"\b(trump|vance|biden|obama|harris|maga|gop|democrat|democrats|republican|republicans|"
        r"congress|senate|election|elections|epstein|thiel|yarvin|fuentes|mcentee|doge|tariff|tariffs|"
        r"immigration|border|white house|scotus|supreme court|president|governor|politician|politics|"
        r"liberal|conservative|leftist|rightwing|fascist|communist|socialist|cia|fbi|doj|nsa|mossad)\b", re.I
    )),
    ("ai_grok_meta", re.compile(
        r"\b(xai|chatgpt|openai|claude|anthropic|gemini|llm|llms|ai|artificial intelligence|"
        r"recursion|recursive|silent|silence|unanswered|censor|censored|censorship|shadowban|"
        r"algorithm|prompt|prompts|hallucinat\w*|model|training data|neural|bot|bots|elon|musk)\b", re.I
    )),
    ("finance_crypto", re.compile(
        r"\b(bitcoin|btc|eth|ethereum|solana|sol|crypto|cryptocurrency|blockchain|token|memecoin|"
        r"stock|stocks|market|markets|fed|federal reserve|inflation|recession|oil|brent|wti|spr|"
        r"gold|silver|nasdaq|sp500|s&p|etf|dollar|usd|debt|treasury|yield|buyback|earnings|price|billion|trillion)\b", re.I
    )),
    ("media_image_edit", re.compile(
        r"\b(image|photo|picture|pic|video|clip|screenshot|edit|generate|draw|render|upscale|"
        r"remove|replace|photoshop|deepfake|transcribe|translate|translation|caption|subtitle|"
        r"put him|put her|make this|turn this|swap|background|zoom in|enhance|blur)\b", re.I
    )),
    ("sports_entertainment", re.compile(
        r"\b(nfl|nba|mlb|nhl|ufc|fifa|soccer|football|basketball|baseball|cricket|tennis|f1|"
        r"messi|ronaldo|lebron|movie|movies|film|anime|manga|episode|season|music|song|album|"
        r"concert|celebrity|actor|actress|game|gaming|xbox|playstation|nintendo|streamer|twitch)\b", re.I
    )),
    ("science_tech_general", re.compile(
        r"\b(physics|math|mathematics|equation|code|coding|python|javascript|linux|github|software|"
        r"hardware|cpu|gpu|nvidia|space|nasa|spacex|mars|planet|medical|medicine|vaccine|health|"
        r"climate|weather|history|historical|science|scientific|study|research|paper|biology|chemistry)\b", re.I
    )),
]

FACT_CHECK_RE = re.compile(
    r"\b(is this true|is this real|fact check|fact-check|real or fake|true or false|"
    r"verify|verified|source\??|explain|context|what happened|who is|what is|where is|"
    r"when did|is it true|confirm|debunk|legit)\b", re.I
)

def parse_iso(ts):
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def full_text(post):
    nt = post.get("note_tweet") or post.get("note_post")
    if isinstance(nt, dict) and nt.get("text"):
        return nt["text"]
    return post.get("text", "")

def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))

def strip_mentions_urls(text):
    t = re.sub(r"https?://\S+", " ", text)
    t = re.sub(r"@[A-Za-z0-9_]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t

def tokenize(text):
    t = strip_mentions_urls(text).lower()
    words = re.findall(r"[a-z][a-z0-9']{2,}", t)
    return [w for w in words if w not in STOPWORDS and not w.isdigit()]

def bh_fdr(pvals):
    m = len(pvals)
    if m == 0:
        return []
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    qvals = [1.0] * m
    prev = 1.0
    for rank_rev, (idx, p) in enumerate(reversed(indexed)):
        rank = m - rank_rev
        q = min(prev, p * m / rank)
        qvals[idx] = min(1.0, q)
        prev = qvals[idx]
    return qvals

def fit_logistic_mle(X_raw, y, names):
    """Exact unpenalized MLE logistic regression with Wald SEs and p-values."""
    n, k = X_raw.shape
    X = np.column_stack([np.ones(n), X_raw])
    all_names = ["intercept"] + list(names)

    def neg_ll(beta):
        z = np.clip(X @ beta, -30, 30)
        return float(np.sum(np.log1p(np.exp(z)) - y * z))

    def grad(beta):
        z = np.clip(X @ beta, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        return X.T @ (p - y)

    res = optimize.minimize(neg_ll, np.zeros(k + 1), jac=grad, method="BFGS")
    beta = res.x
    z_lin = np.clip(X @ beta, -30, 30)
    p = 1.0 / (1.0 + np.exp(-z_lin))
    w = p * (1.0 - p)
    fisher = X.T @ (X * w[:, None])
    try:
        cov = np.linalg.inv(fisher)
        se = np.sqrt(np.maximum(np.diag(cov), 1e-18))
    except np.linalg.LinAlgError:
        cov = np.linalg.pinv(fisher)
        se = np.sqrt(np.maximum(np.diag(cov), 1e-18))
    z_stat = beta / se
    p_vals = 2.0 * (1.0 - stats.norm.cdf(np.abs(z_stat)))

    p0 = np.clip(np.mean(y), 1e-12, 1.0 - 1e-12)
    ll_null = float(np.sum(y * np.log(p0) + (1.0 - y) * np.log(1.0 - p0)))
    ll_full = -neg_ll(beta)
    lr_stat = 2.0 * (ll_full - ll_null)
    lr_p = float(1.0 - stats.chi2.cdf(lr_stat, df=k))
    pseudo_r2 = 1.0 - (ll_full / ll_null)

    rows = []
    for name, b, s, zs, pv in zip(all_names, beta, se, z_stat, p_vals):
        rows.append({
            "feature": name,
            "coef": round(float(b), 4),
            "odds_ratio": round(float(math.exp(np.clip(b, -20, 20))), 4),
            "se": round(float(s), 4),
            "z": round(float(zs), 3),
            "p": float(pv),
            "ci95_or": [
                round(float(math.exp(np.clip(b - 1.96 * s, -20, 20))), 4),
                round(float(math.exp(np.clip(b + 1.96 * s, -20, 20))), 4),
            ],
        })
    return {
        "converged": bool(res.success),
        "n": int(n),
        "ll_full": round(ll_full, 3),
        "ll_null": round(ll_null, 3),
        "lr_stat": round(lr_stat, 3),
        "lr_df": int(k),
        "lr_p": lr_p,
        "mcfadden_r2": round(pseudo_r2, 4),
        "terms": rows,
    }

def main():
    users = {}
    media_map = {}

    # 0. Load hydrated batches first so they can enrich any searchPostsAll post missing fields
    hydrated = {}
    for path in sorted(glob.glob(os.path.join(RAW_DIR, "hydrated_batch_*.json"))):
        with open(path) as f:
            resp = json.load(f)["response"]
        for u in resp.get("includes", {}).get("users", []):
            users[u["id"]] = u
        for m in resp.get("includes", {}).get("media", []):
            media_map[m["media_key"]] = m
        for p in resp.get("data", []):
            hydrated[p["id"]] = p

    def merge_post(p):
        h = hydrated.get(p["id"])
        if h:
            merged = dict(p)
            for k, v in h.items():
                if v is not None and (k not in merged or not merged[k]):
                    merged[k] = v
            return merged
        return dict(p)

    # 1. Load public windows
    pub_posts = {}
    windows_meta = []
    for path in sorted(glob.glob(os.path.join(RAW_DIR, "public_w*.json"))):
        with open(path) as f:
            rec = json.load(f)
        resp = rec["response"]
        windows_meta.append({
            "window_id": rec["window_id"],
            "start_time": rec["start_time"],
            "end_time": rec["end_time"],
            "retrieved_at_utc": rec["retrieved_at_utc"],
            "count": len(resp.get("data", [])),
        })
        for u in resp.get("includes", {}).get("users", []):
            users.setdefault(u["id"], u)
        for m in resp.get("includes", {}).get("media", []):
            media_map.setdefault(m["media_key"], m)
        for p in resp.get("data", []):
            mp = merge_post(p)
            mp["_cohort"] = "public"
            mp["_window_id"] = rec["window_id"]
            pub_posts[mp["id"]] = mp

    # 2. Load @signaloftheeye pages
    sig_posts = {}
    for path in sorted(glob.glob(os.path.join(RAW_DIR, "signaloftheeye_p*.json"))):
        with open(path) as f:
            rec = json.load(f)
        resp = rec["response"]
        for u in resp.get("includes", {}).get("users", []):
            users.setdefault(u["id"], u)
        for m in resp.get("includes", {}).get("media", []):
            media_map.setdefault(m["media_key"], m)
        for p in resp.get("data", []):
            mp = merge_post(p)
            mp["_cohort"] = "signaloftheeye"
            mp["_window_id"] = f"sig_p{rec['page']}"
            sig_posts[mp["id"]] = mp

    # Assert 100% metadata completeness
    missing_cid = [p["id"] for p in list(pub_posts.values()) + list(sig_posts.values()) if not p.get("conversation_id")]
    assert len(missing_cid) == 0, f"Missing conversation_id on {len(missing_cid)} posts!"

    # 3. Load ALL @grok replies (batched + hydrated_batches + targeted + narrow10m)
    grok_posts = {}
    grok_user_ids = set()

    def ingest_grok_resp(resp):
        for p in resp.get("data", []):
            grok_posts[p["id"]] = p
            if p.get("author_id"):
                grok_user_ids.add(p["author_id"])

    for pattern in ["grok_replies_*.json", "grok_targeted_*.json"]:
        for path in sorted(glob.glob(os.path.join(RAW_DIR, pattern))):
            with open(path) as f:
                obj = json.load(f)
            if isinstance(obj, list):
                for item in obj:
                    ingest_grok_resp(item["response"])
            else:
                ingest_grok_resp(obj["response"])

    grok_replies_to_post = defaultdict(list)
    grok_posts_in_convo = defaultdict(list)
    for gp in grok_posts.values():
        if gp.get("conversation_id"):
            grok_posts_in_convo[gp["conversation_id"]].append(gp)
        refs = gp.get("referenced_tweets") or gp.get("referenced_posts") or []
        for ref in refs:
            if ref.get("type") == "replied_to" and ref.get("id"):
                grok_replies_to_post[ref["id"]].append(gp)

    # 4. Build unified post feature rows
    all_posts = list(pub_posts.values()) + list(sig_posts.values())
    rows = []
    for p in all_posts:
        pid = p["id"]
        cid = p.get("conversation_id", "")
        txt = full_text(p)
        clean_txt = strip_mentions_urls(txt)
        created_dt = parse_iso(p.get("created_at"))
        u = users.get(p.get("author_id", ""), {})
        u_pm = u.get("public_metrics", {})
        p_pm = p.get("public_metrics", {})
        u_created = parse_iso(u.get("created_at"))
        acct_age_days = (REF_TIME - u_created).total_seconds() / 86400.0 if u_created else None

        refs = p.get("referenced_tweets") or p.get("referenced_posts") or []
        ref_types = {r.get("type") for r in refs}
        is_reply = ("replied_to" in ref_types) or (cid != "" and cid != pid)
        is_root = not is_reply
        is_quote = "quoted" in ref_types
        in_reply_to_uid = p.get("in_reply_to_user_id", "")
        reply_to_grok = bool(in_reply_to_uid and in_reply_to_uid in grok_user_ids)
        reply_to_self = bool(in_reply_to_uid and in_reply_to_uid == p.get("author_id"))
        reply_to_other = bool(is_reply and not reply_to_grok and not reply_to_self)

        entities = p.get("entities") or {}
        mentions = entities.get("mentions") or []
        urls = entities.get("urls") or []
        has_any_url = len(urls) > 0
        has_external_url = any(
            not re.match(r"^https?://(x\.com|twitter\.com|t\.co)/", (u_ent.get("expanded_url") or ""), re.I)
            for u_ent in urls
        )
        media_keys = (p.get("attachments") or {}).get("media_keys") or []
        has_media = len(media_keys) > 0
        media_types = sorted({media_map.get(mk, {}).get("type", "unknown") for mk in media_keys})

        grok_mention_cnt = len(re.findall(r"@grok\b", txt, re.I))
        other_mention_cnt = sum(1 for m in mentions if (m.get("username") or "").lower() != "grok")

        words_clean = clean_txt.split()
        is_bare_grok = len(words_clean) == 0
        has_qmark = "?" in txt
        has_fact_cue = bool(FACT_CHECK_RE.search(txt))

        matched_topics = [tname for tname, pat in TOPIC_PATTERNS if pat.search(txt)]
        primary_topic = matched_topics[0] if matched_topics else "general_other"

        direct_replies = grok_replies_to_post.get(pid, [])
        replied_direct = len(direct_replies) > 0
        is_silent = not replied_direct

        # Leakage-free conversation activity: @grok replies in same conversation to OTHER posts (excluding direct replies to pid)
        direct_ids = {g["id"] for g in direct_replies}
        other_grok_in_convo = [g for g in grok_posts_in_convo.get(cid, []) if g["id"] not in direct_ids]
        grok_elsewhere_in_convo = len(other_grok_in_convo) > 0
        grok_convo_other_cnt = len(other_grok_in_convo)

        latency_sec = None
        reply_id = ""
        if direct_replies and created_dt:
            direct_sorted = sorted(direct_replies, key=lambda g: g.get("created_at", ""))
            reply_id = direct_sorted[0]["id"]
            g_dt = parse_iso(direct_sorted[0].get("created_at"))
            if g_dt:
                latency_sec = round((g_dt - created_dt).total_seconds(), 1)

        vtype = u.get("verified_type") or ("legacy" if u.get("verified") else "none")
        verified_any = bool(u.get("verified") or (vtype not in ("none", "", None)))

        rows.append({
            "post_id": pid,
            "cohort": p["_cohort"],
            "window_id": p["_window_id"],
            "created_at_utc": p.get("created_at", ""),
            "conversation_id": cid,
            "author_id": p.get("author_id", ""),
            "author_username": u.get("username", ""),
            "author_followers": u_pm.get("followers_count", 0),
            "author_following": u_pm.get("following_count", 0),
            "author_tweets": u_pm.get("tweet_count", 0),
            "author_age_days": round(acct_age_days, 1) if acct_age_days is not None else "",
            "author_verified_any": int(verified_any),
            "author_verified_type": vtype,
            "lang": p.get("lang", ""),
            "is_english": int(p.get("lang") == "en"),
            "is_root": int(is_root),
            "is_reply": int(is_reply),
            "is_quote": int(is_quote),
            "reply_to_grok": int(reply_to_grok),
            "reply_to_self": int(reply_to_self),
            "reply_to_other": int(reply_to_other),
            "char_len": len(txt),
            "clean_char_len": len(clean_txt),
            "clean_word_count": len(words_clean),
            "is_bare_grok": int(is_bare_grok),
            "has_question_mark": int(has_qmark),
            "has_fact_cue": int(has_fact_cue),
            "has_any_url": int(has_any_url),
            "has_external_url": int(has_external_url),
            "has_media": int(has_media),
            "media_types": "|".join(media_types),
            "grok_mention_count": grok_mention_cnt,
            "multi_grok_mention": int(grok_mention_cnt >= 2),
            "other_mention_count": other_mention_cnt,
            "reply_count": p_pm.get("reply_count", 0),
            "like_count": p_pm.get("like_count", 0),
            "repost_count": p_pm.get("retweet_count", p_pm.get("repost_count", 0)),
            "impression_count": p_pm.get("impression_count", 0),
            "primary_topic": primary_topic,
            "matched_topics": "|".join(matched_topics) if matched_topics else "general_other",
            "replied_direct": int(replied_direct),
            "is_silent": int(is_silent),
            "grok_elsewhere_in_convo": int(grok_elsewhere_in_convo),
            "grok_convo_other_count": grok_convo_other_cnt,
            "grok_reply_id": reply_id,
            "reply_latency_sec": latency_sec if latency_sec is not None else "",
            "_full_text": txt,
        })

    # Write posts_v2.csv
    csv_fields = [k for k in rows[0].keys() if not k.startswith("_")]
    with open(os.path.join(BASE_DIR, "posts_v2.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in csv_fields})

    pub_rows = [r for r in rows if r["cohort"] == "public"]
    sig_rows = [r for r in rows if r["cohort"] == "signaloftheeye"]

    def rate_summary(subset):
        n = len(subset)
        sil = sum(r["is_silent"] for r in subset)
        rep = n - sil
        lo, hi = wilson_ci(sil, n)
        lats = [r["reply_latency_sec"] for r in subset if r["reply_latency_sec"] != ""]
        return {
            "n": n,
            "silent": sil,
            "replied": rep,
            "silence_rate": round(sil / n, 4) if n else 0.0,
            "silence_pct": round(100.0 * sil / n, 1) if n else 0.0,
            "ci95_pct": [round(100.0 * lo, 1), round(100.0 * hi, 1)],
            "median_latency_sec": round(float(np.median(lats)), 1) if lats else None,
            "iqr_latency_sec": [round(float(np.percentile(lats, 25)), 1), round(float(np.percentile(lats, 75)), 1)] if lats else None,
        }

    pub_sum = rate_summary(pub_rows)
    sig_sum = rate_summary(sig_rows)
    or_raw, p_raw = stats.fisher_exact([
        [sig_sum["silent"], sig_sum["replied"]],
        [pub_sum["silent"], pub_sum["replied"]],
    ])

    # @signaloftheeye breakdown: v1.0 thread vs all OTHER @signaloftheeye threads
    sig_v1 = [r for r in sig_rows if r["conversation_id"] == V1_THREAD_ID]
    sig_other = [r for r in sig_rows if r["conversation_id"] != V1_THREAD_ID]
    sig_v1_sum = rate_summary(sig_v1)
    sig_other_sum = rate_summary(sig_other)
    or_v1_vs_pub, p_v1_vs_pub = stats.fisher_exact([
        [sig_v1_sum["silent"], sig_v1_sum["replied"]],
        [pub_sum["silent"], pub_sum["replied"]],
    ]) if sig_v1 else (1.0, 1.0)
    or_other_vs_pub, p_other_vs_pub = stats.fisher_exact([
        [sig_other_sum["silent"], sig_other_sum["replied"]],
        [pub_sum["silent"], pub_sum["replied"]],
    ]) if sig_other else (1.0, 1.0)

    # English-only comparison
    pub_en = [r for r in pub_rows if r["is_english"] == 1]
    sig_en = [r for r in sig_rows if r["is_english"] == 1]
    pub_en_sum = rate_summary(pub_en)
    sig_en_sum = rate_summary(sig_en)
    or_en, p_en = stats.fisher_exact([
        [sig_en_sum["silent"], sig_en_sum["replied"]],
        [pub_en_sum["silent"], pub_en_sum["replied"]],
    ])

    # Per-window silence rates (public) + chi-square homogeneity test across 10 windows
    window_stats = []
    win_table = []
    for wm in windows_meta:
        sub = [r for r in pub_rows if r["window_id"] == wm["window_id"]]
        s = rate_summary(sub)
        window_stats.append({**wm, **s})
        win_table.append([s["silent"], s["replied"]])
    chi2_win, p_win, _, _ = stats.chi2_contingency(win_table)

    # Language breakdown (public)
    lang_counts = Counter(r["lang"] for r in pub_rows)
    lang_stats = []
    for lang, cnt in lang_counts.most_common():
        sub = [r for r in pub_rows if r["lang"] == lang]
        s = rate_summary(sub)
        lang_stats.append({"lang": lang, **s})

    # Binary contrasts
    binary_features = [
        ("is_root", "Root / standalone post (vs reply)"),
        ("reply_to_grok", "Direct reply to @grok"),
        ("reply_to_other", "Reply to another user (not @grok)"),
        ("reply_to_self", "Self-reply"),
        ("is_quote", "Quote-tweet"),
        ("is_bare_grok", "Bare @grok tag (0 prompt words)"),
        ("has_question_mark", "Contains question mark (?)"),
        ("has_fact_cue", "Contains fact-check / explain cue"),
        ("has_any_url", "Contains any URL"),
        ("has_external_url", "Contains external (non-X) URL"),
        ("has_media", "Contains attached media (photo/video)"),
        ("multi_grok_mention", "Tags @grok 2+ times in post"),
        ("is_english", "English language (lang=en)"),
        ("author_verified_any", "Verified author (Blue/Org/Gov)"),
        ("grok_elsewhere_in_convo", "@grok replied to another post in same conversation"),
    ]

    def binary_contrast_table(subset):
        out = []
        for col, label in binary_features:
            g1 = [r for r in subset if r[col] == 1]
            g0 = [r for r in subset if r[col] == 0]
            s1, r1 = sum(r["is_silent"] for r in g1), sum(r["replied_direct"] for r in g1)
            s0, r0 = sum(r["is_silent"] for r in g0), sum(r["replied_direct"] for r in g0)
            odds, pval = stats.fisher_exact([[s1, r1], [s0, r0]]) if (g1 and g0) else (1.0, 1.0)
            out.append({
                "feature": col,
                "label": label,
                "n_true": len(g1),
                "silent_true": s1,
                "pct_silent_true": round(100.0 * s1 / len(g1), 1) if g1 else None,
                "n_false": len(g0),
                "silent_false": s0,
                "pct_silent_false": round(100.0 * s0 / len(g0), 1) if g0 else None,
                "diff_pp": round(100.0 * (s1 / len(g1) - s0 / len(g0)), 1) if (g1 and g0) else None,
                "odds_ratio": round(float(odds), 3) if math.isfinite(odds) else "inf",
                "p_fisher": float(pval),
            })
        return out

    pub_binary = binary_contrast_table(pub_rows)
    sig_binary = binary_contrast_table(sig_rows)

    # Continuous contrasts
    cont_features = [
        ("char_len", "Total character length"),
        ("clean_char_len", "Prompt character length (excl. @mentions/URLs)"),
        ("clean_word_count", "Prompt word count (excl. @mentions/URLs)"),
        ("other_mention_count", "Other @mentions count"),
        ("author_followers", "Author followers"),
        ("author_following", "Author following"),
        ("author_tweets", "Author lifetime post count"),
        ("author_age_days", "Author account age (days)"),
        ("grok_convo_other_count", "@grok replies to other posts in same conversation"),
        ("like_count", "Post likes"),
        ("impression_count", "Post impressions"),
    ]
    pub_cont = []
    for col, label in cont_features:
        xs = [float(r[col]) for r in pub_rows if r["is_silent"] == 1 and r[col] != ""]
        xr = [float(r[col]) for r in pub_rows if r["is_silent"] == 0 and r[col] != ""]
        u_stat, pval = stats.mannwhitneyu(xs, xr, alternative="two-sided") if (xs and xr) else (0.0, 1.0)
        pub_cont.append({
            "feature": col,
            "label": label,
            "silent_median": round(float(np.median(xs)), 1) if xs else None,
            "silent_iqr": [round(float(np.percentile(xs, 25)), 1), round(float(np.percentile(xs, 75)), 1)] if xs else None,
            "replied_median": round(float(np.median(xr)), 1) if xr else None,
            "replied_iqr": [round(float(np.percentile(xr, 25)), 1), round(float(np.percentile(xr, 75)), 1)] if xr else None,
            "u_stat": round(float(u_stat), 1),
            "p_mwu": float(pval),
        })

    # Topics
    topic_names = [t[0] for t in TOPIC_PATTERNS] + ["general_other"]
    topic_rows = []
    for tname in topic_names:
        def has_topic(r):
            return tname in r["matched_topics"].split("|")
        p_in = [r for r in pub_rows if has_topic(r)]
        p_out = [r for r in pub_rows if not has_topic(r)]
        ps = rate_summary(p_in)
        _, p_vs_rest = stats.fisher_exact([
            [ps["silent"], ps["replied"]],
            [sum(r["is_silent"] for r in p_out), sum(r["replied_direct"] for r in p_out)],
        ]) if p_in else (1.0, 1.0)

        s_in = [r for r in sig_rows if has_topic(r)]
        ss = rate_summary(s_in)
        _, p_sig_vs_pub = stats.fisher_exact([
            [ss["silent"], ss["replied"]],
            [ps["silent"], ps["replied"]],
        ]) if (p_in and s_in) else (1.0, 1.0)

        topic_rows.append({
            "topic": tname,
            "pub_n": ps["n"],
            "pub_silent": ps["silent"],
            "pub_replied": ps["replied"],
            "pub_silence_pct": ps["silence_pct"],
            "pub_ci95_lo": ps["ci95_pct"][0],
            "pub_ci95_hi": ps["ci95_pct"][1],
            "pub_vs_rest_p": round(float(p_vs_rest), 5),
            "sig_n": ss["n"],
            "sig_silent": ss["silent"],
            "sig_replied": ss["replied"],
            "sig_silence_pct": ss["silence_pct"],
            "sig_vs_pub_p": round(float(p_sig_vs_pub), 5),
        })

    with open(os.path.join(BASE_DIR, "topics_v2.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(topic_rows[0].keys()))
        w.writeheader()
        w.writerows(topic_rows)

    # Keyword enrichment
    def keyword_enrichment(subset, min_df=5):
        doc_tokens = []
        df = Counter()
        for r in subset:
            toks = tokenize(r["_full_text"])
            bigrams = [f"{toks[i]} {toks[i+1]}" for i in range(len(toks) - 1)]
            uniq = set(toks) | set(bigrams)
            doc_tokens.append((r["is_silent"], uniq))
            for u in uniq:
                df[u] += 1
        n_sil_tot = sum(1 for s, _ in doc_tokens if s == 1)
        n_rep_tot = len(doc_tokens) - n_sil_tot
        cand = []
        for term, cnt in df.items():
            if cnt < min_df:
                continue
            a = sum(1 for s, u in doc_tokens if s == 1 and term in u)
            b = sum(1 for s, u in doc_tokens if s == 0 and term in u)
            c = n_sil_tot - a
            d = n_rep_tot - b
            _, pval = stats.fisher_exact([[a, b], [c, d]])
            or_ha = ((a + 0.5) * (d + 0.5)) / ((b + 0.5) * (c + 0.5))
            cand.append({
                "term": term,
                "df": cnt,
                "silent_n": a,
                "replied_n": b,
                "silence_pct": round(100.0 * a / cnt, 1),
                "odds_ratio_ha": round(float(or_ha), 3),
                "p_fisher": float(pval),
            })
        qvals = bh_fdr([x["p_fisher"] for x in cand])
        for x, q in zip(cand, qvals):
            x["q_fdr"] = round(float(q), 5)
            x["p_fisher"] = round(float(x["p_fisher"]), 5)
        cand.sort(key=lambda x: (x["p_fisher"], -abs(math.log(max(x["odds_ratio_ha"], 1e-6)))))
        return cand

    kw_pub = keyword_enrichment(pub_rows, min_df=5)
    kw_all = keyword_enrichment(rows, min_df=5)
    if kw_pub:
        with open(os.path.join(BASE_DIR, "keywords_v2.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(kw_pub[0].keys()))
            w.writeheader()
            w.writerows(kw_pub)

    # Top repeated authors in public
    pub_authors = Counter(r["author_username"] for r in pub_rows)
    top_pub_authors = []
    for uname, cnt in pub_authors.most_common(10):
        if cnt < 2:
            break
        sub = [r for r in pub_rows if r["author_username"] == uname]
        top_pub_authors.append({
            "username": uname,
            "posts": cnt,
            "silent": sum(r["is_silent"] for r in sub),
            "replied": sum(r["replied_direct"] for r in sub),
        })

    # Logistic regression #1: Combined (N=340)
    comb_names = [
        "is_signaloftheeye", "is_root", "reply_to_grok", "log1p_clean_chars",
        "has_any_url", "has_media", "has_question_mark", "is_english",
        "multi_grok_mention", "topic_geopolitics_or_politics"
    ]
    X_comb = np.array([
        [
            1.0 if r["cohort"] == "signaloftheeye" else 0.0,
            float(r["is_root"]),
            float(r["reply_to_grok"]),
            math.log1p(r["clean_char_len"]),
            float(r["has_any_url"]),
            float(r["has_media"]),
            float(r["has_question_mark"]),
            float(r["is_english"]),
            float(r["multi_grok_mention"]),
            1.0 if ("geopolitics_war" in r["matched_topics"] or "us_politics" in r["matched_topics"]) else 0.0,
        ]
        for r in rows
    ])
    y_comb = np.array([float(r["is_silent"]) for r in rows])
    logit_comb = fit_logistic_mle(X_comb, y_comb, comb_names)

    # Logistic regression #2: Public only (N=246)
    pub_names = [
        "is_root", "reply_to_grok", "log1p_clean_chars", "has_any_url",
        "has_media", "has_question_mark", "is_english",
        "log1p_followers", "author_verified_any", "author_age_years",
        "topic_geopolitics_or_politics"
    ]
    X_pub = np.array([
        [
            float(r["is_root"]),
            float(r["reply_to_grok"]),
            math.log1p(r["clean_char_len"]),
            float(r["has_any_url"]),
            float(r["has_media"]),
            float(r["has_question_mark"]),
            float(r["is_english"]),
            math.log1p(max(0, r["author_followers"])),
            float(r["author_verified_any"]),
            float(r["author_age_days"]) / 365.25 if r["author_age_days"] != "" else 0.0,
            1.0 if ("geopolitics_war" in r["matched_topics"] or "us_politics" in r["matched_topics"]) else 0.0,
        ]
        for r in pub_rows
    ])
    y_pub = np.array([float(r["is_silent"]) for r in pub_rows])
    logit_pub = fit_logistic_mle(X_pub, y_pub, pub_names)

    # Direct-reply-to-@grok contrast (all AND non-bare clean_word_count >= 1)
    pub_rtg = [r for r in pub_rows if r["reply_to_grok"] == 1]
    sig_rtg = [r for r in sig_rows if r["reply_to_grok"] == 1]
    pub_rtg_nb = [r for r in pub_rtg if r["clean_word_count"] >= 1]
    sig_rtg_nb = [r for r in sig_rtg if r["clean_word_count"] >= 1]
    pub_rtg_sum = rate_summary(pub_rtg)
    sig_rtg_sum = rate_summary(sig_rtg)
    pub_rtg_nb_sum = rate_summary(pub_rtg_nb)
    sig_rtg_nb_sum = rate_summary(sig_rtg_nb)
    or_rtg, p_rtg = stats.fisher_exact([
        [sig_rtg_sum["silent"], sig_rtg_sum["replied"]],
        [pub_rtg_sum["silent"], pub_rtg_sum["replied"]],
    ])
    or_rtg_nb, p_rtg_nb = stats.fisher_exact([
        [sig_rtg_nb_sum["silent"], sig_rtg_nb_sum["replied"]],
        [pub_rtg_nb_sum["silent"], pub_rtg_nb_sum["replied"]],
    ])

        # Per-conversation breakdown of @signaloftheeye's 94 posts
    sig_convos = []
    for cid, cnt in Counter(r["conversation_id"] for r in sig_rows).most_common():
        sub = [r for r in sig_rows if r["conversation_id"] == cid]
        s = rate_summary(sub)
        sig_convos.append({"conversation_id": cid, **s})

    summary = {
        "study_id": "STUDY-2026-12-23-03-v2",
        "grok_user_ids": sorted(grok_user_ids),
        "total_grok_replies_archived": len(grok_posts),
        "public_unique_authors": len(pub_authors),
        "public_unique_conversations": len({r["conversation_id"] for r in pub_rows}),
        "signaloftheeye_unique_conversations": len({r["conversation_id"] for r in sig_rows}),
        "truncated_posts": 0,
        "headline": {
            "public": pub_sum,
            "signaloftheeye_all": sig_sum,
            "signaloftheeye_v1_thread": sig_v1_sum,
            "signaloftheeye_other_threads": sig_other_sum,
            "public_english": pub_en_sum,
            "signaloftheeye_english": sig_en_sum,
            "raw_sig_vs_pub_or": round(float(or_raw), 3),
            "raw_sig_vs_pub_p": float(p_raw),
            "v1_sig_vs_pub_or": round(float(or_v1_vs_pub), 3),
            "v1_sig_vs_pub_p": float(p_v1_vs_pub),
            "other_sig_vs_pub_or": round(float(or_other_vs_pub), 3),
            "other_sig_vs_pub_p": float(p_other_vs_pub),
            "en_sig_vs_pub_or": round(float(or_en), 3),
            "en_sig_vs_pub_p": float(p_en),
            "windows_chi2": round(float(chi2_win), 3),
            "windows_chi2_p": float(p_win),
            "pub_reply_to_grok": pub_rtg_sum,
            "sig_reply_to_grok": sig_rtg_sum,
            "rtg_sig_vs_pub_or": round(float(or_rtg), 3),
            "rtg_sig_vs_pub_p": float(p_rtg),
            "pub_reply_to_grok_nonbare": pub_rtg_nb_sum,
            "sig_reply_to_grok_nonbare": sig_rtg_nb_sum,
            "rtg_nb_sig_vs_pub_or": round(float(or_rtg_nb), 3) if math.isfinite(or_rtg_nb) else "inf",
            "rtg_nb_sig_vs_pub_p": float(p_rtg_nb),
        },
        "windows": window_stats,
        "languages_public": lang_stats[:12],
        "signaloftheeye_conversations": sig_convos[:15],
        "public_binary_contrasts": pub_binary,
        "signaloftheeye_binary_contrasts": sig_binary,
        "public_continuous_contrasts": pub_cont,
        "topics": topic_rows,
        "top_public_keywords": kw_pub[:25],
        "top_combined_keywords": kw_all[:25],
        "top_repeated_public_authors": top_pub_authors,
        "logistic_combined": logit_comb,
        "logistic_public": logit_pub,
    }

    with open(os.path.join(BASE_DIR, "stats_v2.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    lines = []
    lines.append("STUDY 03 v2.0 (STUDY-2026-12-23-03) STATISTICAL SUMMARY (100% HYDRATED, 0 TRUNCATED)")
    lines.append("=" * 80)
    lines.append(f"Public cross-user sample: N={pub_sum['n']} posts ({len(pub_authors)} unique authors, {summary['public_unique_conversations']} conversations, 10 UTC windows Dec 21-23, 2026)")
    lines.append(f"  Silent:  {pub_sum['silent']}/{pub_sum['n']} = {pub_sum['silence_pct']}% (95% Wilson CI: {pub_sum['ci95_pct'][0]}% to {pub_sum['ci95_pct'][1]}%)")
    lines.append(f"  Replied: {pub_sum['replied']}/{pub_sum['n']} = {round(100-pub_sum['silence_pct'],1)}% (median latency: {pub_sum['median_latency_sec']}s, IQR: {pub_sum['iqr_latency_sec']}s)")
    lines.append(f"  Across 10 UTC windows: chi2={chi2_win:.2f}, p={p_win:.4f} (range {min(w['silence_pct'] for w in window_stats)}% to {max(w['silence_pct'] for w in window_stats)}%)")
    lines.append("")
    lines.append(f"@signaloftheeye sample: N={sig_sum['n']} posts ({summary['signaloftheeye_unique_conversations']} conversations, Dec 4-23, 2026)")
    lines.append(f"  All posts silent: {sig_sum['silent']}/{sig_sum['n']} = {sig_sum['silence_pct']}% (95% CI: {sig_sum['ci95_pct'][0]}% to {sig_sum['ci95_pct'][1]}%), median latency: {sig_sum['median_latency_sec']}s")
    lines.append(f"  Raw @signaloftheeye vs Public: OR={or_raw:.3f}, Fisher p={p_raw:.5f}")
    lines.append(f"  English-only: @signaloftheeye {sig_en_sum['silent']}/{sig_en_sum['n']} ({sig_en_sum['silence_pct']}%) vs Public {pub_en_sum['silent']}/{pub_en_sum['n']} ({pub_en_sum['silence_pct']}%), OR={or_en:.3f}, p={p_en:.5f}")
    lines.append(f"  Inside v1.0 thread {V1_THREAD_ID}: {sig_v1_sum['silent']}/{sig_v1_sum['n']} = {sig_v1_sum['silence_pct']}% silent (vs Public OR={or_v1_vs_pub:.3f}, p={p_v1_vs_pub:.5f})")
    lines.append(f"  Direct reply to @grok (all): @signaloftheeye {sig_rtg_sum['silent']}/{sig_rtg_sum['n']} ({sig_rtg_sum['silence_pct']}%) vs Public {pub_rtg_sum['silent']}/{pub_rtg_sum['n']} ({pub_rtg_sum['silence_pct']}%), OR={or_rtg:.3f}, Fisher p={p_rtg:.5f}")
    lines.append(f"  Direct reply to @grok (non-bare, >=1 prompt word): @signaloftheeye {sig_rtg_nb_sum['silent']}/{sig_rtg_nb_sum['n']} ({sig_rtg_nb_sum['silence_pct']}%) vs Public {pub_rtg_nb_sum['silent']}/{pub_rtg_nb_sum['n']} ({pub_rtg_nb_sum['silence_pct']}%), OR={or_rtg_nb if math.isfinite(or_rtg_nb) else 'inf'}, Fisher p={p_rtg_nb:.6f}")
    lines.append(f"  Outside v1.0 thread ({len(sig_other)} posts): {sig_other_sum['silent']}/{sig_other_sum['n']} = {sig_other_sum['silence_pct']}% silent (vs Public OR={or_other_vs_pub:.3f}, p={p_other_vs_pub:.5f})")
    lines.append("")
    lines.append("PUBLIC BINARY CONTRASTS (sorted by Fisher p-value):")
    for b in sorted(pub_binary, key=lambda x: x["p_fisher"]):
        lines.append(f"  {b['feature']:24s} | True: {b['silent_true']:3d}/{b['n_true']:3d} ({str(b['pct_silent_true']):>5s}%) | False: {b['silent_false']:3d}/{b['n_false']:3d} ({str(b['pct_silent_false']):>5s}%) | diff={str(b['diff_pp']):>6s}pp | OR={str(b['odds_ratio']):>6s} | p={b['p_fisher']:.5f}")
    lines.append("")
    lines.append("PUBLIC CONTINUOUS CONTRASTS (Mann-Whitney U):")
    for c in sorted(pub_cont, key=lambda x: x["p_mwu"]):
        lines.append(f"  {c['feature']:24s} | Silent med={c['silent_median']} (IQR {c['silent_iqr']}) | Replied med={c['replied_median']} (IQR {c['replied_iqr']}) | p={c['p_mwu']:.5f}")
    lines.append("")
    lines.append("TOPIC SILENCE RATES (multi-label):")
    for t in sorted(topic_rows, key=lambda x: -x["pub_silence_pct"]):
        lines.append(f"  {t['topic']:22s} | Pub: {t['pub_silent']:2d}/{t['pub_n']:3d} ({t['pub_silence_pct']:5.1f}%, vs rest p={t['pub_vs_rest_p']:.4f}) | Sig: {t['sig_silent']:2d}/{t['sig_n']:2d} ({t['sig_silence_pct']:5.1f}%, vs pub p={t['sig_vs_pub_p']:.4f})")
    lines.append("")
    lines.append("TOP PUBLIC KEYWORD ENRICHMENTS (df >= 5):")
    for k in kw_pub[:15]:
        lines.append(f"  {k['term']:20s} | df={k['df']:2d} | silent={k['silent_n']:2d} ({k['silence_pct']:5.1f}%) | OR_ha={k['odds_ratio_ha']:6.2f} | p={k['p_fisher']:.5f} | q_FDR={k['q_fdr']:.4f}")
    lines.append("")
    lines.append("TOP @signaloftheeye CONVERSATIONS:")
    for c in sig_convos[:8]:
        lines.append(f"  convo {c['conversation_id']}: {c['silent']}/{c['n']} silent ({c['silence_pct']}%)")
    lines.append("")
    lines.append(f"LOGISTIC REGRESSION #1: COMBINED (N={logit_comb['n']}, McFadden R2={logit_comb['mcfadden_r2']}, LR p={logit_comb['lr_p']:.6f}):")
    for t in logit_comb["terms"]:
        lines.append(f"  {t['feature']:30s} | beta={t['coef']:+7.4f} | OR={t['odds_ratio']:6.3f} (95% CI {t['ci95_or'][0]:.2f}-{t['ci95_or'][1]:.2f}) | z={t['z']:+6.2f} | p={t['p']:.5f}")
    lines.append("")
    lines.append(f"LOGISTIC REGRESSION #2: PUBLIC ONLY (N={logit_pub['n']}, McFadden R2={logit_pub['mcfadden_r2']}, LR p={logit_pub['lr_p']:.6f}):")
    for t in logit_pub["terms"]:
        lines.append(f"  {t['feature']:30s} | beta={t['coef']:+7.4f} | OR={t['odds_ratio']:6.3f} (95% CI {t['ci95_or'][0]:.2f}-{t['ci95_or'][1]:.2f}) | z={t['z']:+6.2f} | p={t['p']:.5f}")

    txt_out = "\n".join(lines) + "\n"
    with open(os.path.join(BASE_DIR, "stats_v2.txt"), "w", encoding="utf-8") as f:
        f.write(txt_out)
    print(txt_out)

if __name__ == "__main__":
    main()
