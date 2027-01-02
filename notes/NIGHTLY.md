# The nightly playtest

Drew, Dec 31 2026: "add similar tasks to this game so that we can play test it and improve it automatically. There
are certain things that I've seen such as a rooftop chase. That's almost impossible to finish as a human where that
needs to be corrected automatically, and we also want to see where we can improve the storylines and side quests and
make everything coherent." It runs every night just before Reetdeef Quest's nightly, as the scheduled task
"Emberblood: nightly playtest and fixes". This file is its working guide; the task's prompt says when to read it.
notes/NIGHTLY_LOG.md is its log.

Every night does three jobs, in this order:
1. Keep the game working: the automated suite (tools/playtest/run.py), root-cause fixes for whatever it finds.
2. One human check: a part of the game played the way a kid plays it (tools/playtest/human.py), fixed if a person
   could not reasonably finish it.
3. One story slice: read a part of the story and its side quests in order, as a player meets them, and fix what is
   incoherent.
Then it ships what passed (merge to main, which is the live game) and writes the log.

## 1. The suite
`python3 tools/playtest/run.py --out /tmp/eb_nightly` (about 30 to 45 minutes). Scenarios: boot, saves, chapters,
quests, areas, looks (see the top of run.py). It writes summary.json and screenshots. Compare with the last log entry:
a new FAIL is a bug to fix tonight; a new warn is worth a look. Look at the screenshots in shots/ (a contact sheet made
with PIL saves time) for anything visibly broken: missing art, black or pink areas, text overlapping, the HUD covering
something, a place too dark to see, Storybook or Classic looking different from before.
Act I uses the old stage system and is not covered by the chapter autoplay; until an Act I driver exists in
tools/playtest (a standing item: build it a piece at a time, starting with Lantern Day morning to the raid), the human
checks and the story slices are what cover it.
Old saves must keep loading: tools/playtest/saves/*.json are real saves made from earlier builds (act ends). Never
delete one. When a night changes what a save holds, keep the old files and add a new one.

## 2. Human checks
The standard is in tools/playtest/human.py: real key presses, a quarter second to react, only what is on screen, no
debug hooks during the attempt, Normal difficulty, five attempts. A part passes if the bot wins 2 of 5 on Normal and 3
of 5 on Easy. When it does not: watch the screenshots of the failures, find what makes it unfair (a jump that needs
frame-perfect timing, a thief that outruns full sprint, a hazard with no warning, no checkpoint after a long stretch, a
goal that is hard to see, a camera that hides what matters), and fix that. Keep the challenge: make it fair and
readable rather than trivial. Easy may be generous; Hard may stay hard. Say in the log what changed and how the pass
rate moved. Add the check to tools/playtest so later nights keep running it (tools/playtest/hc_<part>.py, with --verbose for a
log of each attempt). Run human checks while the suite is not running when you can: sharing the CPU slows them a lot.
The rotation, in order (the log says which was done last; take the next one not marked passed in the last 14 nights):
- c_roofchase, the rooftop chase in Gearhaven (Act II). Drew says it is almost impossible for a person. First.
  Passed Jan 1 2027 after fixes (tools/playtest/hc_roofchase.py; re-run it when the chase or Gearhaven changes).
- c_dogchase (Act II). Passed Jan 2 2027 after a fix (tools/playtest/hc_dogchase.py): a door Ash ran past on the quay took
  him inside, which ended the chase; now no door takes Ash in during any outdoor minigame.
- a1_follow and a1_skimrace (Act I), c_chalkwalk and c_regatta (Act II), f_sledrace (Act III),
  m_swimrace and m3p_fish (Act IV), the generic minis (race, chase, skyrace, seek, simon, defend) where the story uses them.
- The Lantern Night thief chase (Act I), the ice slide rooms of the Glacier Maze (Act III), the ascent puzzles (Act V).
- Boss fights, one a night, act by act (list them here the first time you reach them).
- The Act I main path, Lantern Day to the summit, a chapter at a time.

## 3. Story slices
The rotation, in order (the log says which was done last):
1. Prologue and Act I main story; 2. Act I people and side quests; 3. Act II main; 4. Act II people and side quests;
5. Act III main; 6. Act III people and side quests; 7. Act IV main; 8. Act IV people and side quests; 9. Act V main
and the endings; 10. Act V people, side corners and the friends' talk; 11. items, shops, signs, notices, banners and
the Case Book across the game; 12. whole-game continuity (names, places, the timeline, who knows what when). Then
start again.
How: read the slice's data in story order (game/story/act<n>/*.js, the a1*.js and x*_story.js, x*_people.js files),
and play its talk on the built page where it helps. Look for: contradictions (a fact, a name, a time, a place); someone
knowing a secret before its moment (notes/STORY_RULES.md); a line about someone or somewhere Ash has not met; an
objective that points to the wrong place or is unclear; a quest that cannot be finished, or whose payoff never comes or
is told differently in two places; a setup with no payoff; repeated lines or jokes; a voice that is off; tone per
notes/TONE.md. Fix with the smallest text change that makes it right. Logic bugs (a flag never set, a step that never
completes) are fixed like any bug. Never change what happens in the story, its order, its endings, its secrets or a
character's name. At most about 25 line changes a night, so each one gets real care; list the rest in the log for the
next pass.

## Rules that never bend
- Old saves keep loading. Toby is the main player and has finished the game.
- Kid-friendly: the players are 8 to 13.
- No em dash characters anywhere.
- No new features, characters, quests or places: Drew asked for fixes and coherence. A change that makes something
  possible or clear is fine; a new thing to do is not.
- Never touch worker/, the live API, its database, accounts or the admin page. Never deploy the Worker.
- Storybook and Classic stay pixel-identical unless the fix is for them.
- Never force-push, never rewrite history, never delete a branch you did not make. Leave the nightly bug check's
  branches (bug-<id>) and their pull requests alone.
- Ship only what passes: `node build.mjs` (it runs the story check) and run.py with no FAIL that was not already in
  the last log entry, zero page errors, every save in tools/playtest/saves loading.
