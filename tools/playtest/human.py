"""Human checks: play a part of Emberblood the way a kid at a keyboard would, and see if it can be done.

The story autoplay (run.py) teleports and cheats its way through the story. That proves the story works, not that a
person can play it. A human check holds itself to what a player can do:
  - Real key events only (page.keyboard), the game's own controls: WASD or arrows move, Shift sprints, C jumps (again
    in the air for a double jump once learned), Space rolls, J attacks, K breathes fire, E uses, Q roars, R drinks.
  - It reacts to what is on screen, late: it reads the game state (where Ash, foes and the goal are, as a player sees
    them) at most every REACT seconds, and acts on what it read then. It never reads anything a player cannot see
    (a foe's next move, a timer that is not shown, positions of things off screen).
  - No debug hooks during an attempt: no tp, god, setTime, skipDialogue or autoplay between the start and the end of
    the part being checked. Setting up the start (loading a save, jumping to the act) is fine.
  - Normal difficulty unless the check is about Easy or Hard. God mode off.
  - Five attempts. The result is how many succeeded and how far the failures got.
A part passes if the bot wins at least 2 of 5 attempts on Normal and at least 3 of 5 on Easy. A real ten-year-old
is better than this bot at reading a level and worse at precision, so treat a failure as a reason to look, then
decide by watching the screenshots: is the challenge fair and readable, with a clear way to recover?

Use it like this (see run.py's Game class for loading a page):

    from human import Human
    h = Human(game.pg)
    h.hold(['KeyD', 'ShiftLeft'], 1.2)     # sprint right for 1.2 s
    h.tap('KeyC'); h.wait(0.18); h.tap('KeyC')   # jump, then double jump
    h.steer(lambda: goal_xy(game), secs=3) # walk toward a point the player can see, re-aiming every REACT seconds
"""
import math, random, time

REACT = 0.25          # seconds between a human's looks at the screen
PRESS = 0.06          # a quick tap


class Human:
    def __init__(self, pg, react=REACT, seed=1):
        self.pg = pg; self.react = react; self.rng = random.Random(seed); self.down = set()

    def wait(self, secs):
        self.pg.wait_for_timeout(int(secs * 1000))

    def key_down(self, k):
        if k not in self.down: self.pg.keyboard.down(k); self.down.add(k)

    def key_up(self, k):
        if k in self.down: self.pg.keyboard.up(k); self.down.discard(k)

    def release_all(self):
        for k in list(self.down): self.key_up(k)

    def tap(self, k, secs=PRESS):
        self.pg.keyboard.down(k); self.wait(secs); self.pg.keyboard.up(k)

    def hold(self, keys, secs):
        for k in keys: self.key_down(k)
        self.wait(secs)
        for k in keys: self.key_up(k)

    def look(self):
        """What a player can see: Ash's position and state. Extend with what a check needs (the goal, a chased thief
        that is on screen, the next gap) but never with hidden values."""
        return self.pg.evaluate("""()=>{ const p=__eb.player, G=__eb.G;
            return {x:p.x, y:p.y, z:p.z||0, hp:p.hp, scene:__eb.scene, mini:G.mini?G.mini.kind:null}; }""")

    def dir_keys(self, dx, dy):
        """The arrow keys a player would hold to go toward (dx, dy): 8 directions, with a little human wobble."""
        a = math.atan2(dy, dx) + self.rng.uniform(-0.12, 0.12)
        keys = []
        if math.cos(a) > 0.38: keys.append('KeyD')
        if math.cos(a) < -0.38: keys.append('KeyA')
        if math.sin(a) > 0.38: keys.append('KeyS')
        if math.sin(a) < -0.38: keys.append('KeyW')
        return keys

    def steer(self, target, secs, sprint=False, near=18):
        """Walk toward target() (a function that returns (x, y) or None from what is on screen), re-aiming every
        REACT seconds, for at most secs. Returns True if Ash got within `near` px."""
        t0 = time.time()
        while time.time() - t0 < secs:
            s = self.look(); t = target()
            if not t: break
            dx, dy = t[0] - s['x'], t[1] - s['y']
            if math.hypot(dx, dy) < near: self.release_all(); return True
            want = set(self.dir_keys(dx, dy)) | ({'ShiftLeft'} if sprint else set())
            for k in list(self.down - want): self.key_up(k)
            for k in want: self.key_down(k)
            self.wait(self.react + self.rng.uniform(-0.05, 0.08))
        self.release_all()
        return False
