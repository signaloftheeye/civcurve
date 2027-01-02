#!/usr/bin/env python3
import json, math, random, datetime
from pathlib import Path
from collections import Counter, defaultdict

OUT = Path("/workspace/simulation-2027")
SIM = json.loads((OUT / "sim_results.json").read_text())

# Import model definitions from run_simulation.py directly
import sys
sys.path.insert(0, str(OUT))
import run_simulation as rs

NODES = rs.NODES
NODE_INDEX = rs.NODE_INDEX
DOMAINS = rs.DOMAINS
DOM_IN_EDGES = rs.DOM_IN_EDGES

# Convert node dates to day-of-year (1..365) in 2027
def doy(date_str):
    dt = datetime.date.fromisoformat(date_str)
    return (dt - datetime.date(2027, 1, 1)).days + 1

def doy_to_date(d):
    dt = datetime.date(2027, 1, 1) + datetime.timedelta(days=int(round(d)) - 1)
    return dt.isoformat()

NODE_DOY = [doy(n["date"]) for n in NODES]

# Core systemic stress pillars (for cascade timing & trigger analysis)
TRIGGER_CANDIDATES = [
    "N01_S6088_S1353_LAW",
    "N03_CHINA_RARE_EARTH_LAPSE",
    "N04_CUBA_WAR_POWERS_VETO",
    "N07_AI_CYBER_IRS_FED_AGENCY",
    "N08_FOMC_JAN27_HIKE",
    "N09_CUBA_KINETIC_JAN31",
    "N14_SPR_BREACHES_252_4M_FLOOR",
    "N17_US_GOV_SHUTDOWN_MAR20",
    "N18_HORMUZ_INSURANCE_CHOKE_Q1",
    "N20_DEBT_LIMIT_XDATE_CRISIS",
    "N23_CREDIT_CRE_BANK_STRESS_Q2",
]
# 6 hard systemic break pillars (excluding routine early policy setups, focusing on macro/kinetic/fiscal/credit breaks)
BREAK_PILLARS = [
    "N09_CUBA_KINETIC_JAN31",
    "N14_SPR_BREACHES_252_4M_FLOOR",
    "N17_US_GOV_SHUTDOWN_MAR20",
    "N18_HORMUZ_INSURANCE_CHOKE_Q1",
    "N20_DEBT_LIMIT_XDATE_CRISIS",
    "N23_CREDIT_CRE_BANK_STRESS_Q2",
    "N29_BOJ_USDJPY_INTERVENTION_BREAK",
    "N31_IRAN_ISRAEL_DIRECT_EXCHANGE_Q3",
    "N32_FED_PIVOT_EMERGENCY_CUT_Q3",
    "N38_SP500_DRAWDOWN_VS_RECORD",
    "N40_C10726_SYSTEM_STRESS_FALSIFIER",
    "N42_UNSCHEDULED_SOVEREIGN_OR_CYBER_BLACKSWAN",
]
BREAK_IDXS = [NODE_INDEX[x] for x in BREAK_PILLARS]

# Attractor chains to measure convergence share
ATTRACTOR_3 = [NODE_INDEX[x] for x in ["N08_FOMC_JAN27_HIKE", "N20_DEBT_LIMIT_XDATE_CRISIS", "N23_CREDIT_CRE_BANK_STRESS_Q2"]]
ATTRACTOR_4 = ATTRACTOR_3 + [NODE_INDEX["N38_SP500_DRAWDOWN_VS_RECORD"]]
ATTRACTOR_5 = ATTRACTOR_4 + [NODE_INDEX["N40_C10726_SYSTEM_STRESS_FALSIFIER"]]
ATTRACTOR_6 = ATTRACTOR_5 + [NODE_INDEX["N14_SPR_BREACHES_252_4M_FLOOR"]]
DEESC_CHAIN = [NODE_INDEX[x] for x in ["N27_RUSSIA_UKRAINE_CEASEFIRE_H1"]]  # peace/de-escalation branch

def pct(arr, q):
    if not arr: return None
    s = sorted(arr)
    idx = min(len(s) - 1, max(0, int(round((len(s) - 1) * q))))
    return s[idx]

def analyze_convergence(n_paths, model="M0", density_mult=1.0, seed=99):
    rng = random.Random(seed)
    n_nodes = len(NODES)
    base_logits = [rs.node_base_logit(n, model, density_mult, 0.0045, 0.28) for n in NODES]
    parents = [[(NODE_INDEX[pid], w) for pid, w in n["coupled_from"]] for n in NODES]
    node_doms = [n["domain"] for n in NODES]
    node_pols = [n["polarity"] for n in NODES]

    c3 = c4 = c5 = c6 = c_soft = c_kinetic_macro = 0
    first_break_counts = Counter()
    trigger_to_3rd_days = []
    onset_3rd_doy = []
    onset_5th_doy = []
    break_to_pivot_days = []
    # Also compute Shannon entropy over the 8-node signature (256 possible states)
    SIG_IDS = [
        "N08_FOMC_JAN27_HIKE", "N09_CUBA_KINETIC_JAN31", "N14_SPR_BREACHES_252_4M_FLOOR",
        "N17_US_GOV_SHUTDOWN_MAR20", "N20_DEBT_LIMIT_XDATE_CRISIS", "N23_CREDIT_CRE_BANK_STRESS_Q2",
        "N27_RUSSIA_UKRAINE_CEASEFIRE_H1", "N40_C10726_SYSTEM_STRESS_FALSIFIER"
    ]
    sig_idxs = [NODE_INDEX[x] for x in SIG_IDS]
    sig_counts = Counter()

    idx_pivot = NODE_INDEX["N32_FED_PIVOT_EMERGENCY_CUT_Q3"]
    idx_credit = NODE_INDEX["N23_CREDIT_CRE_BANK_STRESS_Q2"]
    idx_hormuz = NODE_INDEX["N18_HORMUZ_INSURANCE_CHOKE_Q1"]
    idx_cuba = NODE_INDEX["N09_CUBA_KINETIC_JAN31"]
    idx_iran = NODE_INDEX["N31_IRAN_ISRAEL_DIRECT_EXCHANGE_Q3"]

    for _ in range(n_paths):
        outcomes = [0] * n_nodes
        dom_stress = {d: 0.0 for d in DOMAINS}
        for i in range(n_nodes):
            l = base_logits[i]
            for pi, w in parents[i]:
                l += (1.15 * w) if outcomes[pi] else (-0.25 * w)
            d = node_doms[i]
            dom_push = sum(dom_stress[sd] * sign * st * 0.14 for sd, sign, st in DOM_IN_EDGES[d])
            if node_pols[i] == "stress_escalation": l += dom_push
            elif node_pols[i] == "status_quo_hold": l -= dom_push * 0.7
            elif node_pols[i] == "break_correction": l += dom_push * 0.35
            hit = 1 if rng.random() < rs.sigmoid(l) else 0
            outcomes[i] = hit
            if hit:
                if node_pols[i] == "stress_escalation": dom_stress[d] = min(3.0, dom_stress[d] + 0.65)
                elif node_pols[i] == "break_correction": dom_stress[d] = max(-1.5, dom_stress[d] - 0.30)
            else:
                if node_pols[i] == "stress_escalation": dom_stress[d] = max(-1.0, dom_stress[d] - 0.10)

        sig_counts[tuple(outcomes[x] for x in sig_idxs)] += 1
        if all(outcomes[x] for x in ATTRACTOR_3): c3 += 1
        if all(outcomes[x] for x in ATTRACTOR_4): c4 += 1
        if all(outcomes[x] for x in ATTRACTOR_5): c5 += 1
        if all(outcomes[x] for x in ATTRACTOR_6): c6 += 1

        # Fired break pillars in chronological order
        fired = [(NODE_DOY[bi], NODES[bi]["id"]) for bi in BREAK_IDXS if outcomes[bi]]
        fired.sort()
        if len(fired) <= 2:
            c_soft += 1
        if len(fired) >= 3:
            first_break_counts[fired[0][1]] += 1
            onset_3rd_doy.append(fired[2][0])
            trigger_to_3rd_days.append(fired[2][0] - fired[0][0])
        if len(fired) >= 5:
            onset_5th_doy.append(fired[4][0])
        if outcomes[idx_credit] and outcomes[idx_pivot]:
            break_to_pivot_days.append(NODE_DOY[idx_pivot] - NODE_DOY[idx_credit])
        if (outcomes[idx_hormuz] or outcomes[idx_cuba] or outcomes[idx_iran]) and outcomes[idx_credit]:
            c_kinetic_macro += 1

    # Shannon entropy (bits, max = 8.0 for 256 states)
    H = -sum((v / n_paths) * math.log2(v / n_paths) for v in sig_counts.values())
    top10_share = sum(v for _, v in sig_counts.most_common(10)) / n_paths

    return {
        "n_paths": n_paths,
        "attractor_3_share": round(c3 / n_paths, 4),
        "attractor_4_share": round(c4 / n_paths, 4),
        "attractor_5_share": round(c5 / n_paths, 4),
        "attractor_6_share": round(c6 / n_paths, 4),
        "soft_hold_le2_breaks_share": round(c_soft / n_paths, 4),
        "kinetic_plus_credit_overlap": round(c_kinetic_macro / n_paths, 4),
        "signature_entropy_bits": round(H, 3),
        "top10_paths_share": round(top10_share, 4),
        "top_triggers": [(k, round(v / max(1, sum(first_break_counts.values())), 4)) for k, v in first_break_counts.most_common(5)],
        "onset_3rd_break_median": doy_to_date(pct(onset_3rd_doy, 0.50)),
        "onset_3rd_break_p10": doy_to_date(pct(onset_3rd_doy, 0.10)),
        "onset_3rd_break_p90": doy_to_date(pct(onset_3rd_doy, 0.90)),
        "onset_5th_break_median": doy_to_date(pct(onset_5th_doy, 0.50)),
        "onset_5th_break_p10": doy_to_date(pct(onset_5th_doy, 0.10)),
        "onset_5th_break_p90": doy_to_date(pct(onset_5th_doy, 0.90)),
        "cascade_days_1st_to_3rd_median": pct(trigger_to_3rd_days, 0.50),
        "cascade_days_1st_to_3rd_p10": pct(trigger_to_3rd_days, 0.10),
        "cascade_days_1st_to_3rd_p90": pct(trigger_to_3rd_days, 0.90),
    }

conv = {
    "M0_baseline": analyze_convergence(100000, "M0", 1.0, 202701),
    "M1_low": analyze_convergence(50000, "M1", 0.5, 202703),
    "M1_current": analyze_convergence(100000, "M1", 1.0, 202702),
    "M1_high": analyze_convergence(50000, "M1", 1.75, 202704),
}

(OUT / "convergence_results.json").write_text(json.dumps(conv, indent=2))
for k, v in conv.items():
    print(f"=== {k} ===")
    print(f"  Attractor-3 (Hike->Debt->Credit): {v['attractor_3_share']*100:.1f}% | Attractor-4 (+S&P-15%): {v['attractor_4_share']*100:.1f}% | Attractor-5 (+C:10726): {v['attractor_5_share']*100:.1f}% | Attractor-6 (+SPR): {v['attractor_6_share']*100:.1f}%")
    print(f"  Soft-hold (<=2 breaks): {v['soft_hold_le2_breaks_share']*100:.2f}% | Kinetic+Credit overlap: {v['kinetic_plus_credit_overlap']*100:.1f}% | Entropy: {v['signature_entropy_bits']} bits (of 8.0) | Top-10 share: {v['top10_paths_share']*100:.1f}%")
    print(f"  3rd break onset: median {v['onset_3rd_break_median']} (P10 {v['onset_3rd_break_p10']} .. P90 {v['onset_3rd_break_p90']}) | 5th break median: {v['onset_5th_break_median']} (P10 {v['onset_5th_break_p10']} .. P90 {v['onset_5th_break_p90']})")
    print(f"  Cascade speed (1st->3rd break): median {v['cascade_days_1st_to_3rd_median']} days (P10 {v['cascade_days_1st_to_3rd_p10']}d .. P90 {v['cascade_days_1st_to_3rd_p90']}d)")
    print(f"  Top triggers: {v['top_triggers']}")
