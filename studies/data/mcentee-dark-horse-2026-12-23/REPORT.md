# McEntee "dark horse" coordination test: random/stratified X sample, Dec 18-23, 2026

Pulled Wed Dec 23, 2026, about 3:00-3:10 PM EST, via the X API (full-archive search, user timelines).
Scope: pattern measurement only. Nothing here names or guesses who is behind any account.
Builds on the Dec 22 reposter test `grokbot-2026-12-22-I-aristocratgrypr-2134691953581158904-dark-horse-edit-bot-pattern-test`, which sampled reposters of two edits. This test samples the phrase itself across six days. Only 26 of the 300 booster accounts (9%) overlap that earlier sample.

## Sample

| Item | Count |
|---|---|
| Raw search pages saved | 47 |
| Unique posts matching `McEntee "dark horse"` (Dec 18 00:00 ET to Dec 23 ~3 PM ET) | 1,112 |
| of which original posts, replies and quotes | 613 |
| of which reposts | 499 (of 80 distinct reposted originals) |
| Unique accounts | 903 |
| Booster accounts (only pro/hype posts) | 300 |
| Critic accounts (only skeptical/mocking/attacking posts) | 430 |
| Neutral accounts (news, clips, explainers, questions) | 165 |
| Mixed (both pro and critical) | 5 |
| @grok / unclear | 3 |
| Random past-post audit (seed 20261223, drawn from the 300 boosters) | 32 |

Stance was coded by hand for all 693 text units (613 posts plus 80 reposted originals). A repost takes the stance of the post it reposts. Labels are in `manual_labels.json`, and the coded posts are in `posts_labeled.csv`.
Posts by stance: pro/hype originals 185, critic originals 211, neutral originals 171, @grok 43. Reposts: critic 278, pro 175, neutral 46. Critics outnumber boosters in this phrase sample, largely because Laura Loomer's "Tulsi Gabbard is [the dark horse]... one big op" post alone accounts for 76 sampled reposts.

Sampling design: the full-archive count for `McEntee "dark horse"` is about 7,600 posts from Dec 16 to Dec 23. The sample is time-stratified, not a census. For each ET day from Dec 18 to Dec 23 I took the newest pages ending at about 12:00 ET, 16:00 ET and 00:00 ET, separately for non-reposts and reposts. Within each slice, X returns posts in reverse-chronological order.

## Account profile comparison

| Measure | Boosters (300) | Critics (430) | Neutral (165) | Dec 22 NBA control (176) | Fisher p, booster vs critic |
|---|---|---|---|---|---|
| Created in 2026 | 107 (36%) | 49 (11%) | 42 (25%) | 17 (10%) | 6.8e-15 |
| Created 2025 or later | 151 (50%) | 83 (19%) | 62 (38%) | 28 (16%) | 1.9e-18 |
| Created since Nov 1, 2026 | 55 (18%) | 3 (1%) | 14 (8%) | 6 (3%) | 1.9e-19 |
| Created Dec 15-23, 2026 | 24 (8%) | 2 (0.5%) | 3 (2%) | 3 (2%) | 3.9e-8 |
| Followers under 100 | 91 (30%) | 61 (14%) | 41 (25%) | 51 (29%) | 1.7e-7 |
| Paid blue check | 138 (46%) | 177 (41%) | 89 (54%) | 27 (15%) | 0.20 (n.s.) |
| Handle contains groyper/McEntee/AF theme | 80 (27%) | 2 (0.5%) | 25 (15%) | 0 (0%) | 1.5e-31 |
| Handle contains "McEntee" | 30 (10%) | 0 | 4 (2%) | 0 | 1.1e-12 |
| Median followers | 338.5 | 884 | 666 | n/a | |
| Median lifetime posts | 3,517.5 | 34,600.5 | 7,470 | n/a | |

Creation month, boosters: Oct 2026 10, Nov 2026 22, Dec 2026 33. Critics: Oct 3, Nov 1, Dec 2.
Booster accounts created Dec 20-22, 2026: 20 (7 on Dec 20, 10 on Dec 21, 3 on Dec 22).
Low follower counts alone do not separate boosters from the NBA control (30% vs 29%). The separation comes from account age, recent creation, and themed handles.

## Themed fan-account batch

34 sampled accounts have "McEntee" in the handle. By creation date:
- Before Nov 2026: 10 (KY4McEntee May 2021, McEnteeNews Jan 2022, McEnteeWarRoom Jul 2024, McEnteeWI Apr 2025, FL4McEntee Jul 2025, JMcEnteeUpdates Aug 2025, VoteJohnMcEntee Oct 2025, TeamMcEntee May 2026, IdahoForMcEntee Jun 2026, MNforMcEntee Sep 2026)
- Nov 9-25, 2026: 4 (DraftMcEntee28 and VoteMcEntee28 on Nov 9, McEntee4Prez Nov 10, McEnteeJHQ Nov 25)
- Dec 13-19: 3 (McEnteeVision Dec 13, NCForMcEntee Dec 17, McEnteeMovement Dec 19)
- Dec 20 01:14 UTC to Dec 22 16:56 UTC: 17 accounts, most of them state or campus pages: NJForMcEntee, CITforMcEntee (Citadel), TNforMcEntee, McEntee28MO, CaliForMcEntee, MIforMcEntee, LAforMcEntee, PA4McEntee, KYforMcEntee, UTMcEntee, McEnteeAZ, Indiana4McEntee, NDforMcEntee, azformcentee, VA4McEntee, Student4McEntee, Mass4McEntee.

Many of these bios share the disclaimer template "not affiliated with John McEntee (or his team)". Accounts with "McEntee" in the handle wrote 55 of the 376 posts from booster-cohort accounts (15%).

## Copied text and templates

- The hype text "🚨 THIS IS INSANE! A MASSIVE mob of young men are absolutely SWARMING former Trump advisor John McEntee at AmFest..." was posted by 7 different accounts between Dec 19 02:35 UTC and Dec 20 01:30 UTC. Four of the seven were created Nov 28 to Dec 20, 2026 (StormFoxz, HQMagaleaks, patriot_NWS, Magavoicedm).
- MNforMcEntee and Indiana4McEntee posted the same show promo ("We're gonna have a GREAT show tonight... emergence of the 2028 dark horse candidate John...") 2 minutes apart on Dec 21 (23:09 and 23:12 UTC).
- "the dark horse john mcentee" was posted by 3 accounts within 30 minutes on Dec 22 (23:14-23:43 UTC). "john dark horse mcentee" was posted by JA17Groyp (created Dec 22) and BenjaminGroyper.
- Accounts sharing identical text with another account: 23 among pro/hype originals, 2 among critic originals. The critic duplicates are one repeated "X is great except when abused..." post.
- Template signature: WinterMute2236 (created Feb 2026) ends posts with "McEntee 2028 👀" and opens several with "🐎". It posted 21 seconds before TNforMcEntee (created Dec 20) on Dec 22 at 23:02 UTC. TNforMcEntee uses the parallel "#McEntee2028 / #McEntee28" sign-off. WinterMute2236 has 9 sampled posts and TNforMcEntee 10. This is a style match only, and it does not show common operation.

## Past-post audit: 32 random booster accounts

"Prior" means any post mentioning McEntee before Dec 19, 2026 00:00 ET, checked with a full-archive `from:` search.

| Prior status | Accounts | Share |
|---|---|---|
| Had prior McEntee mentions | 19 | 59% |
| Existed before Dec 19 but had zero prior McEntee mentions | 6 | 19% |
| Account created after Dec 19 (Dec 20-21), so no prior history was possible | 7 | 22% |
| **Zero prior McEntee mentions, total** | **13** | **41%** |

The 19 with prior mentions are mostly established America First / groyper scene accounts. Many are repost-heavy: 76-100% reposts in their pre-Dec 19 window for SpinHere, CharlesCaren3, Bradyboyhehe, leonelr247, truelarp13, JohnRambo1025, f3_karma and Sorazalive. The group also includes the news aggregator MarioNawfal, the UK reply-repost account MariaDB50, and the pro-Israel commentator MaxNordau. Several had mentioned McEntee since November (JohnRambo1025, f3_karma, MarioNawfal and AF_Deplorables from Nov 11-12; leonelr247 from Nov 25).

The 6 with no prior mention: Lamar2flowrs (personal/sports account), abdu (Middle East analyst), coreajosed (created Mar 2026, 0 followers, all reposts), KingaX5King (66 lifetime posts), bobjones2613191 (reply-only), and McEnteeWI (state fan account created Apr 2025, dormant before Dec 19).

The 7 created after Dec 19: MiliCatholic, CodLoggins, Magavoicedm, UTMcEntee, azformcentee, Indiana4McEntee, CITforMcEntee. Four of these are state or campus fan accounts.

No critic comparison audit was run, to stay within the X read budget.

## Verdict

The numbers support organized, coordinated-looking amplification of the pro-McEntee "dark horse" push, mixed with a real base of established scene accounts. They do not support "mostly organic".

- The booster cohort is much younger than both the critics in the same phrase sample and the Dec 22 unrelated control. 36% of boosters were created in 2026, against 11% of critics and 10% of the control. 18% of boosters were created since Nov 1, against 1% of critics.
- 17 McEntee-branded state, campus or fan accounts were created within about 64 hours (Dec 20-22).
- Identical hype text was copied across accounts, several of them days old.
- In the random audit, 41% of sampled boosters had never mentioned McEntee before Dec 19, and 22% did not exist before then.

Limits:
- This is not proof of automation, and no account is labeled a bot.
- New themed fan accounts can be real supporters.
- Stance coding involves judgment on borderline posts.
- The sample is time-stratified, not a census.
- Nothing here identifies operators or funding. Who is behind it stays open.

## Files
- `raw/`: search pages
- `raw_history/`: timelines and prior-mention searches
- `units.tsv`, `manual_labels.json`, `posts_labeled.csv`, `accounts.csv`, `history_audit_subsample.csv`, `stats_tests.txt`
- Scripts: `dump.py`, `units.py`, `build_dataset.py`, `analyze_accounts.py`, `stats_tests.py`, `history_audit.py`
