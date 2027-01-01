# Story rules: secrets, who knows what, and the voices

Written down on Dec 31 2026 from what survived of the October plans (the full story plan and voice sheets lived in a
session folder that is gone). The game's own data (game/story/**, the a1*/x* story files) and `tools/check.mjs` are
the source of truth. When a line seems to break a rule here but the data clearly means it, keep the line and note it
in notes/NIGHTLY_LOG.md instead of changing the story.

## Drew's standing asks about the story
- Oct 2026: coherent and interesting for all ages, not just kids.
- Oct 24 2026 ("cart before the horse"): do not spill the mystery. Reveal things in the right order at the right
  moment. "If the story and abilities were truly forgotten then why does everyone seem to know about them? Few
  should know the real truth. Until it is revealed at the appropriate time." No counts of endings, secrets or totals
  anywhere a player sees them. Do not keep spelling out the thousandth Lantern Day.
- Oct 29 2026: Cat Quest tone for the words (notes/TONE.md).
- Dec 23 2026 (all his projects): do not add things he has not asked for unless they will really help.

## Secrets keep their moments
- The folk version comes first. The prologue is a folk tale nobody takes literally. Ordinary villagers know only the
  folk version until the lore scene in Act I, and only rumor after it. Few people know the truth, and they are careful.
- Names that wait for their moment: "Ward", "Warden", "the thousand years" or "thousandth", "Trial", "Emberblood",
  "Nyx". Before their reveal, Trials and Wards go by their folk names (see A1_FOLK, a1TrialKnown, A1_WARD_FOLK in
  x0_act1.js and TRIAL_FOLK, trialKnown in a2h_dungeons.js). "Nyx" never appears before its ring in Act V. Yara says
  "the Five", not "Wardens", while it is still a secret.
- No UI shows how many endings, secrets, clues or chapters exist. The dungeon goal's "2/13 rooms" is a known leftover.
- Story spine (v11): Murmur is the Night Mother; fire cannot be taken, only given; Mom keeps a light on.

## Voices
- Ash: ten, brave, kind, silly. Loves a pun early; his jokes come out when he is nervous and thin out as the story
  deepens, with a few bright ones among friends or right after a win.
- Pip: says "Mip" and nothing else until the finale. Pip's antics are told by the narrator.
- Mom (Maren): warm, practical, a smith. Groans at puns. Her fear and her letters are never joked about.
- Yara: the keeper of the old truth; pretends not to hear puns; careful with what she says before the lore scene.
- Ember: warm and witty, never a pun machine. Her regret is sincere.
- Vorlaxis (Act I): big, few words, never puns.
- Nyxara: speaks like a lullaby; never jokes, even in her fight taunts.
- Hush: sincere and eerie; never a joke.
- Glaciar: grief under the ice; her sincere beats stay sincere.
- Vesper, Granny Oona, Grandpa, Fennick: real people with their own arcs; their turning points are not played for laughs.
- Animals that do not talk (Nisse the goat, Greymane the wolf) never greet Ash like people (a9f_talk.js MUTE_TALK).

## Sense rules for every line
- A person only knows what they could know at that point in the story, and says it in their own voice.
- A line never refers to a place, person or event Ash has not met yet unless it is clearly news to him.
- Objectives point where the thing really is. A quest that is offered must be finishable, and its reward or payoff
  must arrive and be mentioned the same way everywhere.
- Replies answer what was said. Nobody repeats the same line twice in a row or tells the same joke as someone else.
