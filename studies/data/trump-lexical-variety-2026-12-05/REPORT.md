# Trump lexical variety, 2016 to Dec 4 2026, plus filed test s5e56-1 (provisional)

Run: Fri Dec 4 2026, 11:59 PM EST, to Sat Dec 5 2026, about 12:10 AM EST.
- Method locked first: METHOD.md, sha256 c409b034…dcfe, written 11:59 PM EST, before any transcript text was fetched.
- Seed: 20261204.
- Bulky corpus: /tmp/trump-mattr-2016-2026/ (index, transcript cache, samples).

## Corpus
- Source: Roll Call Factbase speaker-labeled transcripts, served by its JSON API. 6,474 Trump records; 2,458 qualifying unscripted docs from 2016 to Dec 4 2026.
- Speaker turns: only turns labeled "Donald Trump".
- Genres:
  - Interviews and gaggles: all of his turns.
  - Press conferences and Remarks/Speech: only his turns after the first reporter question.
- Fallback sources (UCSB, C-SPAN) were NOT run.

## Filed test s5e56-1 (Nov–Dec, 20,000 tokens each, MATTR-500)

| window | MATTR-500 | MTLD | HD-D | days used / available |
|---|---|---|---|---|
| Nov–Dec 2020 | 0.3970 | 44.25 | 0.8553 | 9/12 |
| Nov–Dec 2024 | 0.4033 | 48.14 | 0.8548 | 5/9 |
| Nov 1–Dec 4 2026 | **0.4191** | 49.16 | 0.8623 | 5/21 |

- Result: 2026 is the HIGHEST of the three, not the lowest. The falsifier is met (2026 ≥ 2024 and 2026 ≥ 2020): DONE, provisionally.
- Why provisional: the filed window runs to Dec 31 and resolves Feb 1 2027. Re-run then.
- Robustness checks (not pre-registered):
  - 200 alternative seeds: 2026 came out lowest in 0 of 200 (2026 range 0.402–0.424; 2020 0.395–0.405; 2024 0.392–0.409).
  - Using all Nov–Dec material: 0.4015 / 0.4015 / 0.4140.
  - The row's narrower wording (no interviews; gaggles, press conferences and Q&A only): 0.4001 / 0.4036 / 0.4169. 2020 and 2024 fall short of 20k under that rule (9.6k and 11.4k tokens).
  - Interviews only: 0.4034 / 0.4009 / 0.4116.
  - Digits kept as written instead of <num>: 0.4026 / 0.4059 / 0.4236.

## Wider run (random days of each month, 2,500 tokens per month)
Yearly (concatenated monthly samples): see trump_yearly.csv.

| year | tokens | months | MATTR-500 | MTLD | HD-D |
|---|---|---|---|---|---|
| 2016 | 30000 | 12 | 0.4107 | 45.49 | 0.8604 |
| 2017 | 30000 | 12 | 0.4054 | 48.82 | 0.8548 |
| 2018 | 30000 | 12 | 0.4069 | 51.82 | 0.8585 |
| 2019 | 30000 | 12 | 0.4049 | 49.34 | 0.8617 |
| 2020 | 30000 | 12 | 0.4089 | 49.61 | 0.8638 |
| 2021 | 19876 | 9 | 0.4025 | 45.93 | 0.8515 |
| 2022 | 17753 | 7 | 0.4110 | 51.41 | 0.8589 |
| 2023 | 26566 | 11 | 0.4060 | 47.73 | 0.8583 |
| 2024 | 30000 | 12 | 0.4101 | 49.32 | 0.8642 |
| 2025 | 30000 | 12 | 0.4046 | 50.62 | 0.8617 |
| 2026 | 30000 | 12 | **0.4212** | 53.29 | 0.8662 |

- Slope, monthly MATTR on time: +0.00042 per year (SE 0.00041, R² 0.008, n=123 months). Flat, no measurable narrowing.
- Document-level (n=185 docs of 500+ tokens):
  - Time alone: +0.00055/yr (SE 0.00045), R² 0.008.
  - With genre fixed effects: +0.00064/yr (SE 0.00045).
  - Genre alone explains R² 0.036. Time adds about 0.01. A warehouse-topic share term adds about 0.006.
  - Gaggles score about 0.010 below interviews.
- Year × genre: trump_year_genre.csv. 2026 is the highest year within interviews (0.4173), gaggles (0.4219) and Q&A (0.4229).
- Months not filled (no qualifying Factbase material, out of office): 2021-02, 2021-10, 2021-11, 2022-04, 2022-05, 2022-08, 2022-11, 2023-03.
- Months short of 2,500 tokens: 2021-01 (582), 2021-07 (1,794), 2023-04 (1,566), and 2022-12 (253, too short to score).

## Warehouse-topic control (Claude's, Dec 4 reading)
The lexicon was pre-registered: Nvidia/Huang/chips/TSMC/Lutnick, Epstein/Maxwell, jobs/payroll/unemployment/BLS, and Fed/Powell/Warsh/interest rates.

| window | warehouse tokens | other tokens | MATTR warehouse | MATTR other | gap |
|---|---|---|---|---|---|
| 2020 | 187 | 28,596 | n/a | 0.4014 | n/a (pool under 500) |
| 2024 | 345 | 45,808 | n/a | 0.4013 | n/a |
| 2026 | 7,594 | 74,385 | 0.4040 | 0.4161 | +0.0121 |

- Within 2026, warehouse-topic speech is about 0.012 less varied than his other speech.
- The control cannot be completed: 2020 and 2024 have almost no warehouse-topic speech, so there is no earlier gap to compare against.
- The 2026 gap may simply be how those topics are talked about (repeated names and numbers, and every figure becoming <num>).

## Control speaker (Biden, same API and rules; reference only, not matched)
- Yearly MATTR: 2020 0.4538 (6 months), 2021 0.4522, 2022 0.4464, 2023 0.4510, 2024 0.4615.
- Monthly slope: −0.00002/yr (SE 0.0017). Flat.

## Caveats
- One corpus (Factbase). A change in its transcription or proofreading over time would move every score. All sampled docs are labeled "Proofread".
  Adjacent-word repetition in 2026 (0.0047) is slightly HIGHER than other years (about 0.004), so cleaner 2026 transcripts are not an obvious explanation.
- Factbase coverage is thinner in 2016–2017 and 2021–2023. Monthly samples usually come from one random day, so each month is noisy (SD 0.015).
- Windows span document boundaries inside a sample.
- Topic mix varies by year (2026 is heavy on Nvidia, jobs and Iran), and age and venue all move the scores. The test measures the symptom, not the cause.
  - The result says the measured variety did not narrow. It does not test the carrying-cost mechanism either way, and that mechanism stays THEORY.

## Files (all in /workspace/trump-mattr-2016-2026/)
- Method: METHOD.md, METHOD.sha256
- Tables: filed_test_s5e56-1.csv, trump_monthly.csv, trump_yearly.csv, trump_year_genre.csv, trump_doc_level.csv, warehouse_topic_control.csv, trend_and_decomposition.json, biden_monthly.csv, biden_yearly.csv, biden_year_genre.csv, biden_doc_level.csv
- Robustness checks: sensitivity_filed_windows.json, strict_row_variant.txt
- Scripts: scripts/
- Proposed register row: PROPOSED-ROW-s5e56-1-provisional.jsonl (NOT appended)
