# Pre-registered method: Trump lexical-variety test, 2016 to Dec 4 2026

Written Fri Dec 4 2026, before any transcript text was downloaded or scored.
Only the Factbase index metadata (date, record type, speaker word counts from the index) had been read at that point.
This file's sha256 is logged in METHOD.sha256 at lock time. Any later change gets a dated AMENDMENT section below, never a silent edit.

## Seed
SEED = 20261204
RNG = Python 3 `random.Random(f"{SEED}|{key}")`, where key is a month ("2018-07"), a filed-test window ("FILED-2020"), or a control key ("BIDEN|2022-03").

## Corpus
- Source: the Roll Call Factbase transcript API (rollcall.com/api/factbase/transcripts, person=trump), which serves speaker-labeled, timestamped transcripts.
  Fallbacks (UCSB, whitehouse.gov, rev.com, C-SPAN) are used only if Factbase lacks a month entirely. Any use is logged.
- Speaker: only segments whose speaker label is exactly "Donald Trump". All other speakers are dropped.
- Genres that qualify (Factbase record_type):
  - Interview: all Trump turns.
  - Press Gaggle: all Trump turns.
  - Press Conference, Press Briefing: only Trump turns after the first "Question" turn (drops prepared opening statements).
  - Remarks, Speech: only if the index shows a "Question" speaker. Then only Trump turns after the first Question turn, logged as genre "Q&A (from Remarks/Speech)".
  - Excluded: Vlog, Weekly Address, Op-Ed, Position Paper, Official Document, Convention, Debate, Deposition/Testimony, B-Roll, Other, and Remarks or Speech with no Question turn (presumed prompter or prepared).
    Rallies are Speech/Remarks on Factbase and are not separately marked off-prompter, so they are excluded unless they contain a Q&A portion.
- Qualifying document: a qualifying genre, date from 2016-01-01 through 2026-12-04, and at least 50 Trump words in the index.
- Qualifying day: a calendar date with at least one qualifying document.

## Monthly sampling (wider run)
For each month from 2016-01 through 2026-12 (Dec 2026 through the 4th only):
1. List the qualifying days in that month, sorted ascending.
2. Shuffle them with RNG key = the month.
3. Walk the shuffled days. For each day, take every qualifying document from that day, sorted by document_id. Extract the Trump tokens (rules above), and append them in that order.
4. Stop once the month has at least 2,500 tokens. The month's sample is the first 2,500 tokens in pick order.
5. If all the days are used up first, the month keeps everything it has, and the shortfall is recorded.
   - Months with fewer than 500 tokens get no MATTR (NA) and are listed as unfilled.
6. Day choice depends only on the RNG and the index. No score is seen while choosing.

Yearly sample = the concatenation of that year's monthly samples (at most 12 x 2,500 tokens).

## Filed test, s5e56-1 (resolved exactly as filed, provisionally)
- Windows: Nov 1–Dec 31 2020; Nov 1–Dec 31 2024; Nov 1–Dec 4 2026. The 2026 window is cut at today. The filed resolution is Feb 1 2027 with the full window, so this run is PROVISIONAL.
- Each window uses the same qualifying-day rule. Days are shuffled with RNG key "FILED-<year>" and walked until at least 20,000 tokens, then truncated to the first 20,000.
  If a window has fewer than 20,000 tokens, all of it is used and the shortfall is recorded.
- Score: MATTR-500 on that sample.
- Prediction: 2026 is lowest. Falsifier: MATTR(2026) >= MATTR(2020) or MATTR(2026) >= MATTR(2024).
  Ties are compared at 4 decimals.

## Tokenizer (identical for every year and speaker)
1. Unicode NFKC. Curly quotes and apostrophes become ASCII ' . Lowercase.
2. Remove bracketed or parenthesised stage text: [...] and (...).
3. "--", en dash and em dash become spaces. "..." becomes a space.
4. Numbers: any run of digits with internal , . : / and an optional leading $ or trailing % becomes the single token "<num>".
   Spelled-out numbers stay as words.
5. Tokens = regex `<num>|[a-z]+(?:['-][a-z]+)*`. A word-internal apostrophe or single hyphen keeps the word as one token ("it's", "bi-partisan").
   Everything else is a separator. Leading and trailing apostrophes are dropped.
6. Disfluencies and repeated words are kept as transcribed (they are part of unscripted speech). Transcription style is a confound and is noted.

## Metrics
- Primary: MATTR with a 500-token window, step 1 (Covington and McFall 2010). The mean TTR over all 500-token windows of the token sequence. Windows may span document boundaries inside a sample.
- Secondary:
  - MTLD, factor threshold 0.72, mean of forward and backward passes, partial factor credited (McCarthy and Jarvis 2010).
  - HD-D, sample size 42 (the expected TTR contribution under hypergeometric draws, McCarthy and Jarvis 2007).

## Confounds and controls
- Report results by year, by month, and by genre (pooled per year).
- Trend: OLS slope of monthly MATTR on decimal year, 2016–2026.
- Genre/time decomposition: per-document MATTR for selected documents with at least 500 tokens, regressed on decimal year.
  The model is run with and without genre fixed effects, comparing the slope and R². A topic share term is added the same way.
- Warehouse-topic control (Claude's control from the Dec 4 reading), using all qualifying Nov–Dec material in 2020, 2024 and 2026 (not just the 20k sample):
  - A Trump turn is "warehouse" if it, or the Question turn just before it, matches this pre-registered lexicon (case-insensitive, word-boundary):
    nvidia, huang, jensen, semiconductor(s), chip(s), tsmc, lutnick, epstein, ghislaine, maxwell, jobs report, jobs number(s), unemployment, payroll(s), nonfarm, bureau of labor, bls, federal reserve, fed, powell, warsh, interest rate(s).
  - All other Trump turns are "other".
  - MATTR-500 is computed for each pool, and gap = MATTR(other) − MATTR(warehouse), per window.
  - Direction (Claude's): a clearly larger 2026 gap moves toward the essay. An equal or reversed gap moves substantially against the mechanism. A pool under 1,000 tokens is reported but flagged as too small.
  - The tagger is a fixed keyword lexicon applied without seeing any score ("blind").
- Control speaker: Joe Biden from the same Factbase API (person=biden), using the same genres, tokenizer and monthly rule with keys "BIDEN|<month>", for whatever years Factbase covers.
  This is an age and genre reference only, not a matched control.
- Interpretation rule: a lower score shows narrower measured vocabulary in the sampled speech, not its cause.
  Age, venue, topic, transcription style and corpus coverage can all move it. The mechanism (carrying cost of lies) stays THEORY.
  The numeric result is graded only against the filed prediction.
