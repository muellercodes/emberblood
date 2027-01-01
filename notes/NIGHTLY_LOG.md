# Emberblood nightly log

Newest entry first. Keep the 14 most recent entries; fold older ones into a short summary here at the top.
Each entry: the date; suite results (ok, failed, warnings, and what changed since the last entry); tonight's human
check (which part, pass rate on Normal and Easy before and after, what changed); tonight's story slice (which one,
what was fixed, what is left for next time); files changed; whether main was updated and the live build.txt matched;
open items; and a last line "Pushed: <the exact push text, or none>".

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
