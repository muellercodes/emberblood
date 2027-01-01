# Emberblood nightly log

Newest entry first. Keep the 14 most recent entries; fold older ones into a short summary here at the top.
Each entry: the date; suite results (ok, failed, warnings, and what changed since the last entry); tonight's human
check (which part, pass rate on Normal and Easy before and after, what changed); tonight's story slice (which one,
what was fixed, what is left for next time); files changed; whether main was updated and the live build.txt matched;
open items; and a last line "Pushed: <the exact push text, or none>".

## 2027-01-01
- Suite (main before tonight): 84 ok, 0 failed, 15 warnings in 33 minutes. Same 15 side quests the autoplay cannot finish
  after their act as Dec 31 (m_race is among them); nothing new. Saves: all five load. Screenshots: nothing newly broken.
  The dark purple band over the Gearhaven falls is still there, in all three looks (so not a Realistic bug); not yet
  traced (it is not the roof chase, the moth curtains or the cut bridge). On the branch after the fixes: 84 ok, 0 failed, the same 15 warnings, saves all load, c_gear's chase autoplay ok.
- Human check: c_roofchase (tools/playtest/hc_roofchase.py, new). Before: Normal 1 of 5, Easy 1 of 5 (fail). After:
  Normal 5 of 5, Easy 5 of 5; Hard 3 of 3 with stamina nearly gone at the end. What made it unfair, and the fixes
  (game/src/x1_story.js, section 6):
  1. House doors in the street below still worked while Ash ran over the roofs: at the first corner he walked into a
     Clock Quarter house, which ended the chase ("you went inside"). doorWalkTick now does nothing during the chase.
  2. The wide gap (gap2) had a 95 degree corner right at its lip, so Ash had to turn and jump in the same instant; most
     attempts fell there again and again. The roof before it now ends in a straight run-up of about 90 px.
  3. A full sprint (16 stamina a second) lasted almost exactly the whole route at Act II stamina, and the Moth Mask runs
     faster than Ash walks, so after one slip Ash could never catch up. On the roofs a sprint now costs half on Normal
     and a third on Easy; Hard pays full price.
  The gaps, the step, the conveyor and the steam are unchanged, so the bot still falls at the wide gap now and then.
- Story slice 1 (prologue and Act I main story), 7 lines: the lullaby line no longer reads as if Wendel were "her";
  Wren's simple line no longer has Pebble the crow talking; Bram calls the Sunken Ward by its name (was "Mire");
  a Lantern Day villager says Yara wrote in her book all night (Yara says "last night" in the lore scene, was "before
  dawn"); Yara's after-the-act talk no longer offers to light the lanterns herself (Ash is the lantern-lighter) and drops
  a "thousand" count; Iska's welcome in the Sixth Warden ending says "younger than the mountain" (was "eight hundred",
  against a thousand years everywhere else). Left for the next pass: Hob says Fennick had a pocket full of gold a week
  before Lantern Day, yet his motive is that he could not get oil (the gold could be the Oath's pay, but nobody says
  so); the Trial rune text says "dragons of level N and up" ("level" as a game word); the sooty lamp-oil bootprints run
  from the Hollow Ward to the gate while the Ward was snuffed by an Oath cultist (works, but reads as Fennick doing it).
- Files: game/src/x1_story.js, a1d_story.js, a1l_story2.js, a9c_story.js, x0_prologue.js; tools/playtest/hc_roofchase.py,
  README.md; notes/NIGHTLY.md; .gitignore; docs/ rebuilt.
- Main: nightly-2027-01-01 merged into main and pushed. Live build.txt: could not be checked; the fetch of playemberblood.com/build.txt waited on a permission prompt nobody was there to answer. Expected 129499783ee649f8.
- Open: the Gearhaven band; the Act I driver for the suite; next human check c_dogchase; next story slice 2 (Act I people
  and side quests).
- Pushed: Emberblood: the rooftop chase is fair now. A kid-speed bot wins 5 of 5 on Normal, was 1 of 5. A house door under the roofs was ending the chase.

## 2026-12-31 (set up, not a nightly run)
- The task was set up. tools/playtest/ (run.py, human.py, known.json, saves/act1_start.json and act2_end.json to
  act5_end.json made from the live build) and notes/ (NIGHTLY.md, TONE.md, STORY_RULES.md, this log) were added. build.mjs now writes
  docs/build.txt (the first 16 hex digits of the page's sha256) so a run can check which build is live.
- The story check failed on main since Nov 26 (save_done.json's trial_leap_done and trial_sky_done looked unread
  because trialDone built the flag name at run time); a2h_dungeons.js now reads the three Trial flags by name.
- First full suite (Acts II to V, quests, areas): 65 ok, 0 failed, 15 warnings in 37 minutes. The warnings are side
  quests the autoplay cannot finish after their act (c_chalk and c_regatta need their minigames, c_tail waits for 3
  springs, f_bombs, f_forge, f_juniper, m_lighthouse, m_moonfish, m_noodle and the five Act V quests time out or stop).
  Sort out which are test limits (known.json) and which are real.
- A look to check: in tonight's looks shots, Gearhaven at noon in Realistic (Act II start, POI c_gearhaven) shows a dark
  purple rounded band across the wall over the waterfall. It may be a shadow or a bridge drawn wrong.
- Human check rotation starts with c_roofchase. Story slice rotation starts with slice 1.
- Pushed: none
