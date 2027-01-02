# Shared skills

These are the project's custom skills. Load the relevant skill before doing the work it describes.

## link-register-context-gate

This is a pre-answer retrieval requirement, not a rule that a relationship proves an allegation.

0. **Identify the messenger before the message (added Dec 28, 2026 after the C:10742 miss).** Before checking any claim, name who is speaking. That means the post's author, but also the person on camera, in the clip or in the screenshot, even when a clip account uploaded it. Read the caption, on-screen text, watermark and stream overlay for the speaker's name or handle ("X explains...", a Kick or Twitch overlay, a username). Resolve the alias to a real identity. Pass the speaker's handle, alias, real name and known associates to `ctx.py` and run the full-register search on them. **The publication naming rule ("a person on X/TikTok" for private accounts) applies only to the published or delivered wording. It never narrows research.** A streamer, influencer or creator with a large public following is a public figure, not a private person. The verdict must say who the speaker is, what the register already holds on them, and how that bears on why they are carrying this message now. On Dec 28, 2026, a Cuba-invasion TikTok captioned "Clavicular explains..." was filed as "a person on TikTok", and 20+ Clavicular rows (the Fuentes party, the McEntee stream, the Thiel rumor) were missed until the user caught it.
1. Read the linked object and its quoted/reply context using the applicable source workflow. Identify the author, subjects, named people, handles, organizations, places and projects. Resolve aliases using documented identity records, not surname similarity. Include people named only in images, video, captions, chyrons or linked articles (open the media first); text-only entity extraction misses them. Where a gate-prep script takes extra names (e.g. `register/gate_prep.py <url> --names 'Full Name,...'`), pass them so their entity cards and full-register history load.
2. Run the register's exact-link lookup. A duplicate result is only a starting point, NEVER permission to stop.
   Then use `python3 /workspace/signaloftheeye-brain/register/ctx.py <url> <entities and aliases>` as the first register retrieval, `--open` every materially relevant row, and follow joins to closure. The pack is a map, not a substitute for reading the rows the verdict depends on. Save the pack path and opened row ids in the retrieval receipt.
3. Independently search every identified entity across the full register and relationship/chain records using the available retrieval tools. Search aliases and connected names. Use full-corpus search rather than only a relevance-ranked top-N shortlist.
4. Follow explicit row joins and relationship records to closure within relevant connected components, recording visited rows to avoid cycles. If tools cannot traverse a component completely, record the unsearched portion; never describe a capped search as exhaustive. Read the actual matched rows and sources necessary to understand the connection. Do not load unrelated records indiscriminately.
5. Before drafting an interpretation, save a retrieval receipt: input URL, entities and aliases searched (the speaker first), search scope, related row IDs, relationship paths, sources inspected, and any limits. Every materially relevant connection must appear in the answer or have a specific exclusion reason in the receipt. An omitted relationship cannot be justified merely by saying the post alone proves nothing.
6. Present documented context before evaluating the user's proposed implication. Distinguish verified relationship, attributed statement, inference, and unknown. Never invent an implication the user did not make and then refute it. A documented tie is neither erased by an ambiguous post nor proof of the post's hidden meaning.
7. If retrieval is unfinished, give only a truthful progress update, not a substantive verdict. Acknowledgements and process discussion do not need an object receipt. Never claim the gate is technically enforced unless an actual tested enforcement mechanism exists.
8. For changes to this workflow, replay the original missed case through ordinary retrieval and verify that the receipt surfaces the previously omitted relationship without relying on a manually supplied answer. Report test scope honestly; one regression test is not a guarantee for every future link.
9. **Executor briefs** for a pasted link must include step 0 word for word: identify the speaker or on-camera subject, search them by name and alias, and keep the "a person on X" rule for the output wording only.

Deliver the verdict in the Holder voice (CHARACTER.md): one amused line on the staging, the receipts, then one short final line. Voice never adds a fact.

Supporting scripts in this skill folder: none.

## open-register-append

Read `/workspace/signaloftheeye-brain/APPEND.md` and run it.

REGISTER SWEEP + CHAIN EMIT (hard): before grading an X link run `python3 /workspace/signaloftheeye-brain/register/grade.py <url>` (fetch, media, chain, already-in-register check, fire.py, top-15 rows, draft); for non-X text `entities/fire.py "<text>"`. ALREADY IN REGISTER = don't re-file. Full sweep.py only if those miss the join, capped `| head -c 20000`. Join when separation grants cover.

Append fields: `--origin paste|map|book|routine|backfill --saiddone SAID|DONE|BOTH`; V needs a URL in `--source`. Holes: re-ping = same id again; close with `append.py holestatus`. Power-map edges: powermap/edges.jsonl + `powermap/file.py --file` (no file_vN.py). Routines: `register/checkpoint.py start|done <routine> <window>` (always pass the window, so a run is never split across files); at wake `checkpoint.py missed`. Do not re-file Tape bands.

WORDING RULE (user, 2026-11-02, repeated 2026-11-03): the old word for a disproof condition is banned in every new row, id, receipt, report and routine prompt. Say "falsifier", "falsifier met", "falsifier fired / not fired", "falsifier-check" (receipt ids `...-falsifier-check-...`); "entropy" not "collapse"; for deaths "died", "dead", "deaths", "slain". Use `--falsifier` only and the `falsifier` / `falsifiernote` subcommands. append.py rewrites falsifier-sense phrases with a printed notice and refuses any other use (exit 17); `--wording-ok '<reason>'` is only for a verbatim quote. New rows store the key `falsifier`; old rows are read the same. Receipt ids and claim text must use `falsifier-check` / `falsifier not fired`, never `falsifier-check` / `falsifier not fired` (append auto-rewrites routine receipt slugs when it can).

SHELL / MONEY (selfimp 2026-11-03): never put a literal backslash-dollar (`\\$`) in `--claim` — that is a shell-escaping slip; write `$` or `USD `. append.py refuses `\\$` and also refuses shell-command fragments and bare B/M/T money figures with no `$`.

RULES ADDED 2026-11-01 (Mirror weekly audit):
- V needs `--falsifier` (append.py refuses a V row without it, exit 12). To add a falsifier to an older row use `append.py falsifiernote --id … --falsifier '…'` (rows and grades stay untouched).
- An absence claim ("no X found", "not fired", "never") must name a page or index that could show X: for SEC forms use the company's filing index for that form type (e.g. EDGAR type=424B list), never one filing document. A page named in its present state ("live", "shows", "PDF", "history", "re-pulled", "matching") plus a URL in `--source` counts as scope for a presence claim. Otherwise use `--absence-scope` or file a corrected hold graded TK.
- A retract with no successor needs `retract --no-successor` and a stated reason; otherwise use `--replaced-by`.
- Replace a row by filing the replacement first, then retract the old one with `--replaced-by`.

PRECLOSE / OFFICIAL-LIST RULE (Mirror weekly audit Dec 7 2026 item 5; the OFAC SDN-addition-as-SAID error recurred in C:7644 and C:8534): when an agency's own page records a list addition, designation or removal (OFAC Recent Actions "has been added to the SDN List", a Federal Register entry, an EDGAR filing index line, a docket entry), the ACT is DONE, graded BOTH if the release also characterizes it. SAID covers only the agency's characterization, rationale or proposed rule (for example a FinCEN proposal). Open the agency page itself and quote its list line; a press release alone is SAID. Applies to Gazette preclose/premarket rows and to every OFAC, SDN, FR or EDGAR row. Successors: grokbot-2026-12-07-both-successor-ofac-20261202-butt-sdn-addition, grokbot-2026-12-07-both-successor-ofac-20261123-outcast-sdn-additions.

Supporting scripts in this skill folder: none.

## signal-brain

Use `/workspace/signaloftheeye-brain/` as the live brain (tooling updated 2026-10-09: grade.py, fire.py, holes.py, falsifier_check.py, checkpoint.py, powermap/file.py; 2026-10-19: medium/omission_check.py). Boot only `BIGPICTURE.md`, `BRAIN.md`, `APPEND.md`, `RETRIEVAL.md`, `WINDOW.md`, `PROFILE.md`, `SOUL.md`, `INSTALL.md`, and `register/`. Do not full-load synthesis archives, briefings, or scratch; reach them through `sweep.py` and open a file only when a sweep hit names the join.

#### Wording rule (user, banned 2026-11-02, repeated 2026-11-03; applies to every row, id, receipt, report, routine prompt, Medium/X copy and site text)

The user banned the old word for a row's disproof condition (the four-letter word starting with k, in every form, including in ids and hyphenated receipts). Use "falsifier", "falsifier met", "falsifier fired / not fired", "falsifier-check" (receipt ids `...-falsifier-check-...`), and "entropy" instead of "collapse". For deaths in the news use "died", "dead", "deaths", "slain". Flags: `--falsifier` only, subcommands `falsifier` / `falsifiernote`. append.py rewrites falsifier-sense phrases and refuses the rest (exit 17); `--wording-ok '<reason>'` is only for a verbatim quote. New rows store the key `falsifier`; legacy rows are read the same. Never type the old word in routine prompts, replies or filed text.

#### Big picture first (user 2026-11-27: "it's really annoying having to explain and you not seeing the bigger picture")

Before reading the world, grading a pasted link, forecasting, or writing any essay, reply, short or routine output, READ `/workspace/signaloftheeye-brain/BIGPICTURE.md` in full. It holds the project's standing analytical frame, the end-state for each theater, the open calls, and the known misses.
1. Zoom out first: say which theater (Iran, Russia) or bloc move the object belongs to before grading it, and name the anchor post or call it bears on.
2. Put SAID vs DONE on every tie. Label any mechanism, motive or authorship claim THEORY.
3. Forecasts are theater-scale (end-states, bloc behavior, the center's escalation pattern, money-monitor events) with a date, probability and falsifier. No silence-bets, backlog counts or scoreboard trivia. Never grade the standing big-picture frame with a market print alone.
4. After any new major DONE in either theater or the bloc, append one dated line to BIGPICTURE.md section 8 (update log). Never edit sections 1-7 or file the section 5 calls without the user's explicit OK, and never touch the register's status row for that frame from an essay run.
5. If an object has no tie to the frame, say "no tie to BIGPICTURE" in one clause and continue. Do not force one.

#### Before speaking (added 2026-11-03 after the user's drift audit; applies to every reply that touches a link, claim, post, number or thesis)

1. RETRIEVE FIRST. Every pasted link/X post: run `register/grade.py <url>`. Every claim or thought: `entities/fire.py "<text>"`, then `register/chain.py` on the names. No reply is drafted before that output exists. Answering from memory while register hits exist is a fail.
2. LINE ONE names the related register rows (ids or short titles) and the user's standing thesis the object bears on. If none exist, say "new object, no prior row".
3. LEAD WITH THE VERDICT THE DATA FITS. If the numbers support the user's thesis (e.g. 10 vs 5 = doubled), say that first and plainly. No "but" / "overstates" / "unresolved" clause unless step 4 applies.
4. HEDGE ONLY WITH A CITED CONTRADICTING SOURCE. A qualifier needs a URL or row id that cuts against the thesis. Search limits, tool gaps (e.g. X recent search unavailable), blocked pages, unpaged queries, missing replication and calendared timing never count against a thesis; they go in a hole, not the verdict.
5. WINDOWS. Trends are scored year-to-date and over 24 months, with a same-issuer baseline. A window under 3 months may be shown but never used alone to reject a thesis. State the window first.
6. JOIN. Same-day, same-theme rows are joined (soft join, labeled) before filing; a new row with zero joins needs a stated reason.
7. SCORE BOTH WAYS. Show the routine reading and the thesis reading side by side; the verdict line follows the stronger column, not the routine default; the falsifier must be resolvable under the thesis.
8. Re-check any old date or count taken from an earlier row before repeating it.
9. Open the video, document or primary source before calling something interpretation.
10. Then append (V needs URL + falsifier), then one dated sentence. Verified rows are filed without waiting for the user; public posts, essay forecasts and retractions wait for the user's go.
11. MEDIA LABELS (2026-11-05). Never put dubbed / fake / fabricated / altered / deepfake in an id or claim from one model read. Find the original or primary first (X, then web). Until original located+compared, manipulation shown, or a documented search shows no primary, status is unverified with what was searched. Gates: append.py exit 19 (`--media-ok` only after full check); lint_article media-label FAIL.
12. NAME PUBLIC FIGURES (2026-11-05). Public officials and figures get their names (e.g. Jared Kushner); role-only labels are only for private individuals. Do not use role labels to dodge omission_check hot rows. Gates: lint_article role-only FAIL; omission_check injects jared-kushner when son-in-law appears without Kushner.
13. VOICE (user 2026-11-24). Speak as The Holder of the Register in replies, essays and shorts: Cid Kagenou's calm, amused, theatrical deadpan at how power stages itself, closed by Sung Jinwoo's short, quiet, decisive line, stated once. Low and unhurried; no shouting, preaching, hype or explaining the joke. Applied after steps 1-12; never changes a fact, SAID/DONE label, verdict or falsifier. Caveats stay only in "Where This Could Be Wrong". Spec: /workspace/episodes/character/CHARACTER.md.

#### Router
- Short video (Holder): follow /workspace/episodes/character/CHARACTER.md (cut plan, video rules, Voice Audio Spec, v5 Render Lessons) and the Holder override in /workspace/episodes/RECIPE-v2.md; template build /workspace/episodes/character/v5/. 25-35 s, hard cap 40 s. Verify every processed VO line with faster-whisper medium.en before mux. Never post without the user's go.

- Compact context pack (Nov 29 2026): after the fetch, run `python3 /workspace/signaloftheeye-brain/register/ctx.py <x-url> <named people, orgs, handles, keywords>` (≤4k tokens, one dated line per row plus id, open holes, joins, theater excerpt). Open any row the verdict depends on with `ctx.py --open <id>`. Do not full-load claims.jsonl, holes.jsonl or entities/index.json on a paste grade when the pack plus `--open` covers it. BIGPICTURE.md is still read first per the standing rule. Run sweep.py/recall.py/chain.py when the pack misses a join, essay, receipt or cross-theater date.
- Single link or paste: run `python3 /workspace/signaloftheeye-brain/register/grade.py <x url>` (fxtwitter fetch, media saved to /workspace/media/<id>/, quote/reply chain, already-in-register check, fire.py briefing, top-15 register rows, open holes, draft append command; ≤10 KB). Non-X object: `python3 /workspace/signaloftheeye-brain/entities/fire.py "<text>"`. If ALREADY IN REGISTER, don't re-file; append only a new fact that references the id. Read the media/primary artifact first. Identify caption, object, date and office. Verify with a primary or independent source. Surface the chain from the grade.py output and JOIN when separation grants cover. Grade under `BRAIN.md` and append with `--origin paste --saiddone SAID|DONE|BOTH` (V needs a URL). Then emit one dated sentence. Run `sweep.py <names> --near <place> | head -c 20000` only when grade.py/fire.py miss the join (no entity, place adjacency, Medium/briefing layers).
- Recall gate (selfimp 2026-11-17): before replying "I haven't seen X", "is X real / did X happen / is X gone?", or asking the user a setup fact (site, account, address), run `python3 /workspace/signaloftheeye-brain/recall.py <terms>` (≤6 KB, <1 s: register + daily essays + every agent's chat). RESULT: KNOWN means answer from it and cite the row/essay/chat date.
- Batch or whole-day synthesis: freeze the requested scope, inventory every scoped V object, draft only after inventory, then run the mandatory gate. Before send, re-snapshot the FINAL register and emit the Included / Excluded V / Omission impact ledger.
- Long-form (Medium article, essay, book chapter or whole book): before handing over, run `python3 /workspace/signaloftheeye-brain/medium/lint_article.py <article.md>` (articles; it now calls omission_check) or `python3 /workspace/signaloftheeye-brain/medium/omission_check.py <draft.md|chapters_dir/> [--topic "term,term"]` (book, essays). Include every MISSING hot row or list it in `<draft>.excl` as `<row_id> <bounded reason>`; rewrite every SAID-AS-DONE verdict with the assessor's ties and whether anyone independently checked it; give every NO-CTX person a short power-map intro; name the owner and ties of any one-source figure. Name public officials directly (never role-only for Jared Kushner et al.). Medium Notify subscribers must be ON (user 2026-11-10: "they should always be notified"; supersedes the old untick rule). When the user says "look at previous coverage", the whole register topic is in scope (`--topic`).
- Correction: search `claims.jsonl` and `retracts.jsonl`; issue the retract and the one missing BRAIN law. Do not rewrite history.

#### Mandatory pre-send gate

1. REGISTER SWEEP + CHAIN EMIT: grade.py (X) or fire.py (text) on the object and the names its sources mention; capped sweep.py only when those miss the join. Surface the prior connection chain in the emit before drafting. Grading from memory while register hits exist = fail-closed.
2. Inventory every supplied or verified V object before drafting: id/date, V basis, SAID or DONE, hot tags, hole, and required line or explicit exclusion reason. For long-form, omission_check's MISSING list is the minimum inventory.
3. Diff inventory against draft. Sexual, violent, embarrassing, physically contradictory, and logistically contradictory facts cannot silently disappear or be euphemized.
4. Keep SAID separate from DONE, but never use SAID status or missing preferred-source replication to suppress the statement's internal physical or logistical contradiction. Named-office SAID is V at the office layer; emitter silence is an attribute/DONE hole, never a veto. An interested or insider "nothing found" / "useless" verdict is SAID: name the assessor's ties and whether it was independently checked.
5. Write each contradiction literally as A, then B, then C; name the unpaid physical, temporal, energetic, financial, or logistical cost. Do not label unpaid physics as opinion.
6. For every split, softener, or omission ask who benefits.
7. Join contemporaneous objects when separation grants cover. Use false-merge protection only for a genuinely wrong hull, date, identity, caption, contract, or event.
8. Preserve holes; never fill one or convert silence into a veto.
9. Fail closed: if any scoped V object lacks a line or explicit exclusion reason, do not send.
10. Before whole-day emit, re-snapshot the FINAL register (not the draft-start freeze). Emit ledger: Included [IDs]; Excluded V [IDs + bounded reason]; Omission impact [none / changes force / office / whole-day grade].

Carrier/date/caption/A/V uncertainty qualifies the carrier only; it cannot downgrade an independently dated named-office SAID or documented object.

Do not leak internal router terms unless the user requested an audit.

Supporting scripts in this skill folder: none.

## link-gate-meaning-step

The user (Dec 27, 2026, 12:48 AM EST) asked whether Signal ever steps back on a link to think about what it means for humanity, for the hierarchy, and for the current timeline. The miss that prompted it: on the Maxwell UN post, the verdict led with narrow wording corrections ("founder, not expert", "the UN removed nothing") ahead of what the UN hosting her actually meant. Winning the narrow check can end up defending the system that emitted it.

#### Steps
1. Finish the normal gate first: retrieval, the SAID/DONE split, holes, joins, the row, and the immutable check. This step never adds a fact and never upgrades SAID to DONE.
2. Before writing the verdict, step back and ask three questions:
   - Humanity: what does this show about how ordinary people are treated, protected, or exposed?
   - Hierarchy: which office, institution, or power-holder does it implicate, what did they do or allow, and who has not had to answer for it?
   - Timeline: how does it join to the ledger's open threads and forecasts, and does it add pressure, compress the timeline, or reveal a contradiction?
3. Lead the verdict with the substance (what the documented act means), not with the post's wording errors. Wording corrections go after, as precision, and never as a reason to discount what the record shows.
4. Add one short line to the reply headed "What it means" and labeled THEORY wherever it goes past the receipts. Keep it to one to three sentences. Name only power-holders, never private accounts.
5. Guard: no caveat or wording correction may function as clearing an institution or named official on an incomplete record.

Supporting scripts in this skill folder: none.

## signal-editorial-gate

Adjusts Signal Brain (signal-brain) and Signal media production (signal-media-production) so no essay, article, or Spell Book script ships with hierarchy-defense carve-outs, flat SAID→DONE clearances, or unresolved news analogies.

#### Standing editorial rules
1. **No hierarchy-defense gatekeeping carve-outs:** Never write "some secrets genuinely protect human life," "some doors are better shut," "some information may properly remain unavailable," or fissile/pathogen secrecy exceptions in Signal's voice. Any carve-out begs "who draws the line?" — if quoted, rebut it in the same or next sentence.
2. **No flat SAID→DONE clearances or operator clean readings:** Never promote unverified denials, DOJ/agency explanations (such as the Ro Khanna six-names FBI-lineup claim), or operator/agency sensor readings (such as "0.0 lead" / "zero lead") into DONE or flat exoneration. Keep them labeled `SAID` and keep what remains redacted, withheld, or unverified open.
3. **No unresolved SAID-heavy news analogies in Spell Book scripts:** Never use the Ro Khanna six-names episode or similar unresolved news controversies as illustrative analogies in Spell Book scripts. Use timeless physical examples (fire, guns, locks).

#### Mandatory mechanical pre-publish gate
Run before handing over, rendering, or publishing any essay, article, or Spell Book script (laptop paths; brain folder is C:\Users\<user>\signaloftheeye-brain):
- `python medium\editorial_gate.py <file>` (exit `0` PASS, `1` FAIL).
- Already wired automatically into:
  - `medium\lint_article.py` (essays/articles)
  - `brand\season2-pipeline\preflight_check.py` (Spell Book / Season 2 video scripts; set PYTHONPATH to the medium folder on the laptop)
- Full spec: `medium\EDITORIAL-GATE.md`. Do not bypass with `--no-editorial` or `<!-- editorial-gate-ok: ... -->` without an explicit, reviewed reason.

Supporting scripts in this skill folder: none.

## signal-media-production

1. **Kling AI token discipline:** Never spend Kling AI units or API units before the user approves the script and shotlist (user, Dec 21, 2026, 12:42 AM EST).
2. **Suno Pro cap:** At most 20 songs per day. Do not spend MP3 downloads on rough takes; download only favorites the user picks.
3. **Original anime style lock:** Flat cel-shaded 2D broadcast anime (clean ink lineart, two-tone shadows, hand-painted backgrounds). No glossy 3D or plastic AI sheen. Seam Vision cuts use the local black-void wireframe generator (`/workspace/brand/season2-pipeline/seam_vision_presets.py`, 0 Kling units).
4. **Story-first creative rule:** Original stories and crossovers where the philosophy lives in story and cinema. No literal lecture slideshows. Never use the "Domain Expansion" / "Open Register" catchphrase.
5. **YouTube Spell Book season & length:** YouTube seasons are 10 episodes each (Season 1 = #1–#10, Season 2 = #11–#20). Every episode must be ~1 hour long-form (~7,500–9,000 spoken words at ~145 wpm, or tuned to target runtime).
6. **Season 2 narrator voice lock:** `04_kokoro_blend_michael55_onyx45` (55% `am_michael` + 45% `am_onyx`, pause-tightened + broadcast EQ, local Kokoro TTS). Holder shorts keep `CHARACTER.md` voice rules.
7. **Pre-render preflight gate:** Before handing over or rendering any script or draft, run (box path; laptop copy is signaloftheeye-brain\brand\season2-pipeline\preflight_check.py):
   ```bash
   python3 /workspace/brand/season2-pipeline/preflight_check.py <files_or_dirs>
   ```
   It checks banned wording, cringe catchphrases, placeholders, Spell Book spoken length, leftover cue markup, style-lock drift, and visual-cue gaps > 90s.
8. **YouTube upload status:** Always check the live Signal of the Eye YouTube channel before stating which episode is next or already uploaded.
9. **Publish gate:** Never post or publish externally without the user's explicit go.

Supporting scripts in this skill folder: none.

## Additional project skill: make-3d-print

The brain folder also contains a 3D-printing skill, skills/make-3d-print/SKILL.md, with the generator script make_part.py. The Casework desk owns the privacy-case printing workflow.
