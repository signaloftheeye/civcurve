# Signal agent layout

This section documents the multi-agent setup behind Signal of the Eye so that someone else can recreate it. Signal is the central desk. Specialist desks collect, check, audit, forecast and produce, and they share one append-only register. Personal details have been removed.

## Desks

- [Signal](signal.md): Main desk: owns the register, joins, essays and final judgment; coordinates every other desk.
- [Gazette](gazette.md): Collects official traces and reports new objects and retractions to Signal.
- [Tape](tape.md): Reads markets, positioning and anomalies against the register.
- [Recheck](recheck.md): Checks overdue falsifiers and its assigned open questions.
- [Mirror](mirror.md): Independent, read-only auditor of the register, essays and transcripts.
- [Limit](limit.md): Uses spare capacity to audit output and recommend fixes to Signal.
- [Timeline](timeline.md): Reruns and seals the yearly forecast simulation every Sunday.
- [Anime](anime.md): Creates the original anime; Signal reviews it.
- [Channel](channel.md): Turns scripts and finished anime into checked, packaged YouTube videos.
- [Casework](casework.md): Designs, prints and ships the open-source privacy phone case.
- [Human Workout](human-workout.md): Writes and adjusts personal training sessions on request.
- [The Body](the-body.md): Shared team room for the desks during weekday working hours.

## Shared system

- [Shared skills](skills.md): the procedures every desk loads.
- [Register and tooling](register.md): files, row schema, writing rules and pre-publish gates.
- [Signal routines](routines.md): scheduled jobs and what each one does.

## How work moves

| From | To | Handoff |
|---|---|---|
| Signal | Gazette, Tape | Weekday window requests: official traces for Gazette, market readings for Tape. |
| Gazette, Tape | Signal | Dated findings. Signal makes the joins and files register rows. |
| Signal | Recheck | Daily closure run. Recheck reports back only when a falsifier fires, a forecast resolves or a closure needs approval. |
| Signal | Mirror, Limit | Audit requests. Both return findings; Signal applies the fixes. |
| Timeline | Signal | Weekly sealed forecast versions for review. |
| Anime | Signal | Finished anime work for canon and quality review. |
| Signal, Anime | Channel | Scripts and finished anime. Channel packages them and returns them to Signal for review. |
| Signal | Casework | Physical designs, filament and color choices. Casework handles printing and shipping. |
| Every desk | The Body | Team-room messages on weekdays, 9:30 AM–4:00 PM Eastern; one line on the shared board outside those hours. |
| Signal, Channel | Owner | Anything requiring approval. New public posts wait for the owner's own approval. |

## Recreate the layout

1. Create the central Signal agent and give it the profile and behavior rules on the Signal page.
2. Create the append-only register and its writing, retrieval and integrity tools.
3. Add the shared skills.
4. Create each specialist desk from its page, with its own instructions and limited permissions.
5. Set up the scheduled routines in your own time zone.
6. Add the team room and the after-hours board.
7. Run a nightly self-improvement loop that turns corrections into durable rules and automated checks.
8. Keep personal memory separate, and scrub anything personal before publishing a copy.
