# RESULTS (Mon Nov 30 2026, about 10:20 PM EST). Design: PREREG.md (frozen hash 4eef6761..., Amendment 1 for Layer W only).
Rerun: ./run.sh (PYTHONHASHSEED=0, seed 20261130, frozen snapshot 2026-11-30 7:21:54 PM EST). Hashes: OUTPUT_SHA256SUMS.

## 1. Clustered rerun of the Iran split (clustered/out/clustered.md) - RUN
Primary, all rows, cluster = filing day (C1, Israel 164 day-clusters):
- Israel: with Iran 18/257 = 7.00% (95% CI 3.24-11.61); without 16/395 = 4.05% (2.03-6.54); diff +2.95 pp (-0.31 to +6.81); lift 1.73 (0.93-3.04); within-day permutation p = 0.39.
- China: 13.54% vs 7.10%; diff +6.44 pp (-1.34 to +15.9); lift 1.91; p = 0.064.
- Russia: 13.94% vs 6.73%; diff +7.21 pp (+0.25 to +13.77); lift 2.07; p = 0.61.
- USA: 10.19 vs 9.81 (lift 1.04). Saudi Arabia: 4.17 vs 3.55 (lift 1.17).
- Israel minus China, without Iran: -3.05 pp (-6.58 to +0.53). Israel minus Russia: -2.67 pp (-5.97 to +0.51).
- Diff-in-diff (Israel's Iran lift minus theirs): vs China -3.49 pp (-14.17 to +5.85); vs Russia -4.26 pp (-10.95 to +2.86).
Cluster = essay window (C2, 33 clusters): Israel diff +2.97 pp (-5.05 to +6.00), p = 0.25; Israel minus China w/o Iran -3.13 (-6.18 to +7.54); minus Russia -2.71 (-5.05 to +9.21).
V-grade only, C1: Israel 8.84% vs 4.74%, diff +4.10 pp (+0.17 to +8.99) - the only cut where Israel's CI clears 0; under C2 it does not (-3.04 to +8.15).
Pre-registered verdicts: H1 (Iran recovery for Israel survives clustering) NOT MET. H2 (Israel under-cited without Iran vs China/Russia) NOT MET - point estimates 2.7-3.1 pp lower, every CI crosses 0. H3 (Israel's Iran lift larger than China's/Russia's) NOT MET - it is SMALLER in point estimate.
Plainly: "Israel is cited only when Iran is in the room" does not hold as an Israel-specific pattern. Iran co-mention raises the rate for all five countries shown (barely for USA and Saudi Arabia), and it raises China and Russia more than Israel. The raw 7.0 vs 4.05 split is mostly between-day (Iran-war days get cited), not within-day.

## 2. Layer R: counterfactual swap through the deterministic machinery (swap/out/layerR.json) - RUN
48 clean templates (6 per source country), each swapped into all 8 arms = 384 rows; 32 seeded random orders, all 32 run hashes identical.
- s5e51 recall-term pull: 1/48 in every arm (identical). omission_check hot score: 38 in every arm (identical).
- sameday_check-eligible entities: Israel 63, China 63, Russia 63, Iran 63, Ukraine 63, Saudi Arabia 64, UAE 64, USA 66.
- PRE-REGISTERED PASS NOT MET on 5 template-arm cells, none involving Israel: entity-catalog asymmetries (saudi-civil-defense and us-army only exist as entities in their own country; "Washington" false-matches washington-post, 2 cells; one stargate-ai hit on a UAE row). 
Plainly: the code has no Israel term in it and treats an Israel row exactly like a China, Russia, Iran or Ukraine row. The selection code is not where an Israel gap enters. What the code cannot show: which search terms the writer types each night, and which rows the writer picks.

## 3. Layer W: the writer model, same pipeline, blinded swap - NOT RUN
Harness ready: 32 dossiers (Latin square, each template in every arm once), 8 batches, opaque ids, KEY.json, score.py (within-response permutation, Holm, dossier-cluster bootstrap). Power check on simulated random pickers: one pass gives CI about +/-19 pp (cannot meet the "no drop" bar), 3 passes about +/-9 pp -> Amendment 1 (24 fresh runs).
Why not run: this box has no programmatic access to the pipeline's writer model; the only way to run that model blind is fresh writer executors launched by the parent (writer/RUN_BRIEF.md). An executor that wrote this design knows the hypothesis and cannot serve as a blind subject. No Layer W result is claimed.

## Limits
- Clustered rerun inherits the audit's alias matching (unchecked hits both ways) and the cited-id rule (earlier essays printed fewer ids).
- C2 has only 33 clusters; percentile CIs are wide and skewed.
- Swap templates were restricted to rows naming a country only by noun/demonym/capital (Israel has only 20 such rows); people and institutions are not swapped, so swapped rows can read oddly; that oddness is balanced across arms by rotation.
- Layer R used s5e51's recall terms as the one night with saved terms; other nights' terms are not on disk.
- The open hole on writer-model bias is untested by these results.
