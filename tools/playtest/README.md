# tools/playtest

Automated play for Emberblood, used by the nightly playtest (notes/NIGHTLY.md) and by anyone changing the game.
Playwright and Chromium must be installed (`pip install playwright` and `playwright install chromium` if they are not).

- `python3 tools/playtest/run.py --out /tmp/eb_playtest` builds the game and runs every scenario: boot, saves,
  chapters, quests, areas, looks. `--only chapters,quests --acts 2,3` narrows it. Results: summary.json and shots/.
  Exit code 1 when a check failed.
- `human.py` is the human-play standard and its helper (real key presses, a quarter second to react, no debug hooks
  during an attempt). Human checks are written on top of it, one part of the game at a time.
- `hc_<part>.py` are the human checks written so far, one per part (`python3 tools/playtest/hc_roofchase.py --page
  /tmp/eb_playtest/page_np.html --out /tmp/eb_playtest`; pass: 2 of 5 on Normal, 3 of 5 on Easy). The nightly re-runs them.
  hc_roofchase: the rooftop chase in Gearhaven (Act II).
  hc_dogchase: the Dog Chase after Bolt on the Gearhaven harbor cranes (Act II, c_bolt).
- `known.json` lists test-driver stops that are not game bugs (a chapter or quest id and the step autoplay stops at).
- `saves/` holds real saves made from earlier builds. The saves scenario loads each one into slot 1 and expects it
  to resume at its stage with no errors. Keep old ones; add new ones with `--make-saves` (it writes act<n>_end.json).

The game's test hooks: `window.__eb` (a12b_ui.js: tp, enterArea, exitArea, setTime, actStart, skipDialogue,
saveGame, startStory, AREADEFS, POI and more), `__eb.story` (e10_story.js: chapters, autoplay, errors, targets,
quests), `__ebX` (setLook, banner, dlgState and others). Act I runs on the older stage system (wake, raid, lore...),
so the chapter autoplay covers Acts II to V only.
