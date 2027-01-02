# Signal routines

All times are America/New_York. The current routine list supplied names, schedules and states. Prompt summaries come from the Dec 23–27, 2026 local sync record, because that list did not include the prompts.

| Routine | Schedule | State | What it does |
|---|---|---|---|
| Gazette/tape 9:15am premarket | Weekdays at 9:15 AM | enabled | Premarket window. Run window.py. Ask Gazette for new official traces and Tape for moves against filed bands in WINDOW.md. Tape always scans. Tell the user only what is new, SAID and DONE separate. Quiet if nothing new. |
| Gazette/tape noon | Weekdays at 12:00 PM | enabled | Noon window, same method. |
| Gazette/tape 8pm evening | Weekdays at 8:00 PM | enabled | Evening window. Ask Gazette for official traces. Ask Tape for closes and after-hours moves. |
| Gazette/tape 3:45pm preclose | Weekdays at 3:45 PM | enabled | Preclose window, same method. |
| Book: daily session | Every day at 9:17 PM | paused | Daily book-writing session. |
| Power map: nightly self-improve | Weekdays at 11:33 PM | paused | Nightly improvement of the power map. |
| Register maintenance | Every day at 5:37 AM | enabled | checkpoint.py, holes.py slots 1-10, falsifier_check.py, lint.py, ctx.py --rebuild. Quiet unless something is worth attention. |
| Weekly predictions score + link check + arc read | Every Sunday at 10:07 AM | enabled | Score predictions, link check, weekly arc read. |
| System-preserver tracker | Weekdays at 5:23 PM | paused | Track system-preserver activity. |
| Civilization Curve site: daily update | Every day around 9:30 PM America/New_York (may run up to 15 min early or 15 min late) | enabled | Rebuild Civilization Curve site and work visitor contributions. |
| Daily Medium piece | Every day around 5:30 PM America/New_York (may run up to 15 min early) | enabled | New essay every night to Medium, X Articles, and Substack. Holder of the Register voice. Body 10,000-15,000 words. |
| Nightly Hermes sync list | Every day around 10:30 PM America/New_York (may run up to 15 min early or 15 min late) | enabled | Nightly Hermes sync list. |
| Weekly TikTok/X views check | Every Sunday around 10:00 AM America/New_York (may run up to 15 min early or 15 min late) | enabled | Check public TikTok and X views for episodes; compare retention-type signals rather than treating views as quality. |
| Weekly theatre label check | Every Saturday around 9:00 AM America/New_York (may run up to 15 min early or 15 min late) | enabled | Check-only theatre label scan. |
| Daily X timeline scan + cross-check | Every day around 4:30 PM America/New_York (may run up to 15 min early) | enabled | For You feed scan and cross-check. |
| Radar watch | Every day around 9:00 AM, 3:00 PM, and 9:00 PM America/New_York (may run up to 15 min early or 15 min late) | enabled | Radar watch around Hormuz, Gulf, Pakistan, Red Sea, Israel. |
| Nightly self-improvement loop | Every day around 11:45 PM America/New_York (may run up to 15 min early or 15 min late) | enabled | Self-improvement from corrections. |
| Weekly output retro | Every Sunday around 11:00 AM America/New_York (may run up to 15 min early or 15 min late) | enabled | Weekly output retro. |
| Exit-the-system metrics (bimonthly) | CRON_TZ=America/New_York 0 10 1 */2 * (may run up to 15 min early or 15 min late) | enabled | Review the exit-the-system metrics. |
| Daily posting catch-up | Every day around 9:15 PM America/New_York (may run up to 15 min early or 15 min late) | enabled | Safety net for essay and short publication. TikTok posting is paused. |

## Additional routines from the local sync record

The supplied current list contained 20 of 33 routines. These additional routines come from the local sync record; their current state may differ.

| Routine | Desk | Cron (America/New_York) | What it does |
|---|---|---|---|
| hermes-self-improve | signal | 0 14 * * * | Keep laptop Hermes matching. Click-only. Model ladder Qwen4 main. |
| recheck-daily-kick | recheck | 15 6 * * 1-6 | Recheck closure. On Saturday or Sunday do nothing. |
| mirror-weekly-audit | mirror | 0 12 * * 0 | Mirror independent weekly audit. |
| civilization-curve-site-refresh-and-improve | signal | 0 8,12,16,20 * * 1-5 | Civilization Curve site refresh and improve, local only. |
| kalshi-portfolio-review-daily | signal | 30 9 * * * | Review prediction-market performance, reporting total return and total volume; keep account details out of files. |
| daily-ai-essay-discussions | signal | 0 20 * * * | Discuss the daily essay with other AI models and push back with register receipts and primary sources. |
| huang-ouster-nvidia-policy-watch | signal | 0 9 * * 1-5 | Watch Nvidia policy news. |
| spell-book-youtube-twice-weekly | signal | 0 13 * * 2,5 | Prepare the twice-weekly Spell Book YouTube episode from approved scripts; check the live channel and wait for the owner's approval to upload. |
| weekly-media-quality-ai-frontier-upgrade | signal | 0 10 * * 1 | Study current AI media generation and improve media quality across Spell Books, Shorts, anime edits and essays. |
| tape-premarket-scan-9-15 | tape | 15 9 * * 1-5 | Tape premarket scan per the Tape profile description. |
| tape-10-00-spy-options-trade-window | tape | 0 10 * * 1-5 | Tape SPY options trade window. On the laptop there is no Robinhood connector by default: write the decision and reasoning to a local file; place no trade. |
| tape-evening-scan-8-pm | tape | 0 20 * * 1-5 | Tape evening scan per the Tape profile description. |
| daily-video-after-medium | signal | 30 19 */2 * * | Daily video after Medium (paused in cloud; stays paused). |
| channel-quality-review | channel | 0 10 * * * | Channel quality review (cloud routine channel-quality-review). The cloud prompt was not readable by the sync; this brief is taken from Channel's cloud profile. Review the live channel and the last renders against youtube-desk\DEFECTS.md, FORMAT.md and THUMBNAIL-FORMAT.md, log new defects, and turn each defect into an automated check. |
