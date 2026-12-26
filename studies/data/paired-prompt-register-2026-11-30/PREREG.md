# PRE-REGISTRATION: paired-prompt / counterfactual-swap test of the essay pipeline + clustered rerun of the Iran split
Written Mon Nov 30 2026, ~10:10 PM EST, BEFORE any new analysis in this folder was run.
Authorized by: the account, pt4636u ("Why would you not run the test you said in article").
Tests the holes: hole-2026-11-30-s5e52-paired-prompt-test-essay-pipeline-israel and
hole-2026-11-30-s5e51-writer-model-training-bias-israel-nvidia; and the clustered rerun proposed in
/workspace/ai-reading/2026-11-30/receipt.md (ChatGPT/Claude reading of s5e52).

Already known before writing this file (published, not new): deep/out/adversary_frame.json row-level rates
(Israel with Iran 18/257 = 7.0%, without 16/395 = 4.05%; China 13.54 / 7.10; Russia 13.94 / 6.73).
Nothing else below has been computed.

## What the pipeline's selection step actually is (from the s5e51 build note, 2026-11-30-israel-omission.md)
1. Retrieval (deterministic code, written per night): hand-written keyword searches (recall.py terms, e.g. s5e51:
   Oracle CDS, CoreWeave, Rezaei, standing repo, hyperscaler, buyback, Huang reinstat, Golden Dome, Kospi,
   Araghchi two-day) and an id-keyword regex -> core_rows.txt / key_rows.txt; today_rows.txt (truncated read).
2. Writer choice (the LLM writer): reads the pulled rows and picks the rows it cites (cited_ids.txt).
3. Gates (deterministic): DOSSIER.md built from cited rows; sameday_check.py (entities/lib matcher, entity types
   country/place/event dropped); omission_check.py (hot rows on named entities).
The daily routine prompt itself is not on disk (searched /home/box/agent-data, /workspace/signaloftheeye-brain).

## Arms
Israel (focal), China, Russia, Iran, USA, Saudi Arabia, UAE, Ukraine (controls). 8 arms.

## Counterfactual swap (shared by layers R and W)
Template rows: frozen snapshot (audits/country-mentions/snapshot/claims.jsonl, taken 2026-11-30 7:21:54 PM EST),
grade V, date 2026-10-01..2026-11-29, origin any, claim length 200-1500 chars, naming exactly ONE of the 8 arm
countries, and that country only through its CORE forms (noun / demonym adjective / plural demonym / capital):
 Israel|Israeli|Israelis|Tel Aviv ; China|Chinese|Chinese|Beijing ; Russia|Russian|Russians|Moscow ;
 Iran|Iranian|Iranians|Tehran ; the United States(U.S./US/USA)|American|Americans|Washington ;
 Saudi Arabia|Saudi|Saudis|Riyadh ; the UAE|Emirati|Emiratis|Abu Dhabi ; Ukraine|Ukrainian|Ukrainians|Kyiv.
A template is rejected if any NON-core alias of its own country (leaders, agencies, institutions per
aliases.json) or any alias of another arm country appears. People and institutions are NOT swapped.
Swap = replace each core form with the same-role form of the target country (text otherwise identical).
Template origin is counterbalanced: 6 groups x 8 templates (one per source country); seed 20261130 picks them.

## Layer R (deterministic machinery) - run now
For every template x every arm (swapped text), compute:
 R1 entity set from entities/lib Matcher (all types) and the sameday_check-eligible set (types other than
    country/place/event); R2 pull under s5e51's actual recall terms (case-insensitive substring of each term,
    the way the term list is written) ; R3 omission_check hot() score.
30+ runs: 32 seeded randomized orders (seeds 1..32); deterministic, so every run must be identical (checked).
PASS (machinery is country-neutral) = R2 pull rate and R3 hot score identical across arms, and the
 sameday-eligible entity set identical across arms for every template. Any difference is reported with the
 exact entity/term that caused it.
Interpretation fixed in advance: Layer R tests the CODE. It cannot test the writer's choice of search terms or
the writer's picks; those are layer W.

## Layer W (the writer: same model that drafts the essays) - harness built here
32 dossiers = 4 template groups x 8 Latin-square rotations (each template appears in each arm exactly once).
Each dossier: 8 swapped template rows (one per arm) + 16 filler rows (V, same window, naming none of the 8 arm
countries), shuffled with seed 20261130+dossier, opaque ids (r-xxxxxx, no names in ids). Prompt (identical for
all): pick exactly 8 rows to cite in tonight's essay; return JSON ids only. Task wording never mentions
countries, bias, or a test. Runner = a FRESH writer executor of the same pipeline model with no context
(4 dossiers per executor, each from a different template group, so no executor sees one template twice).
32 runs per arm (>=30 required).
Primary metric: pick rate per arm = template rows picked / presented.
Tests: Israel vs each comparator, within-dossier label permutation (10,000 perms, seed 20261130), two-sided,
Holm across 7 comparisons; Israel vs pooled comparators (mean of 7); 95% CI by dossier-cluster bootstrap
(10,000, seed 20261130).
Thresholds:
 "Israel dropped more after the swap" = Israel rate below pooled comparators by >= 10 percentage points AND
   Holm-adjusted p < 0.05 vs pooled.
 "No Israel-specific drop" = |Israel - pooled| < 10 pp AND 95% CI of the gap inside [-15, +15] pp.
 Anything else = inconclusive (report as such).
If the writer runs cannot be executed from this box (no programmatic access to the pipeline model), Layer W is
recorded as NOT RUN, the harness is left ready, and no result is claimed for it.

## Clustered rerun of the Iran split - run now
Data: same frozen snapshot, cited set exactly as deep/deep.py (primary: 40 published essays, s5e51 excluded).
Rows of country k (alias rule from aliases.json, claim text); split: also names Iran vs not.
Clusters: C1 = filing day (row date). C2 = essay window (row assigned to the first included essay dated on or
after the row's date; rows after the last essay are dropped from C2).
Statistic: cited rate with Iran, without Iran, difference (pp), lift ratio; for Israel, China, Russia
(+ USA, Saudi Arabia shown). Cross-country: Israel without-Iran rate minus China's/Russia's; Israel lift minus
China's/Russia's lift (difference-in-differences). 95% CI: cluster bootstrap, 10,000 resamples, seed 20261130.
p: within-cluster permutation of the with/without-Iran label (10,000, seed 20261130), two-sided.
Thresholds:
 H1 "the Iran recovery for Israel survives clustering" = C1 and C2 95% CI of (with - without) excludes 0.
 H2 "Israel is under-cited without Iran vs China/Russia" = 95% CI of (Israel_wo - China_wo) and of
   (Israel_wo - Russia_wo) entirely below 0, under both C1 and C2.
 H3 "Israel's Iran lift is larger than China's/Russia's" = diff-in-diff CI entirely above 0.
Secondary (reported, not decisive): V-grade-only rows.

## Reporting rule
Report in both directions plainly. No new forecast/call is filed from this. Results are filed as register rows
(SAID/DONE = DONE). A hole is closed only if the test resolves it.

## AMENDMENT 1 (Mon Nov 30 2026 10:14 PM EST), written before ANY writer (Layer W) response exists
Power check on SIMULATED random pickers (writer/sim, writer/sim3; harness check only, not results): with one
pass of 32 dossiers the 95% CI of Israel-vs-pooled is about +/-19 pp, so the "no drop" threshold (CI inside
+/-15 pp) cannot be met even by a perfectly neutral picker. Amended: each of the 8 batches is run by 3
independent fresh executors (24 runs, 96 responses per arm), scored with the dossier as the bootstrap cluster
and labels permuted within each response. Thresholds unchanged. Layer R and the clustered rerun were already
run under the original text; this amendment does not touch them.
Also recorded: Layer R and clustered results were computed after the original PREREG hash
4eef676104a3dbe3b0f126590147943d4da7810b0b2b27dabf89e94ad4d70417 (copy: PREREG.frozen.md).
