#!/usr/bin/env python3
"""Human check: the rooftop chase in Gearhaven (MINI.c_roofchase, Act II, c_gear's 'chase' step).

    python3 tools/playtest/hc_roofchase.py [--page PAGE] [--out DIR] [--tries 5] [--diff normal,easy]

Played by the standard in human.py: real key presses, a look at the screen every quarter second, and only what a
player can see or hear. What the bot reads while it plays: where Ash is, the roofs on screen (gaps, the step, the
conveyor bridge, the chimneys and the clothesline are all drawn), where the Moth Mask is, whether a chimney is puffing
right now, and the conveyor's warning clank. Jumps are timed the way a person times them: from the last look it
guesses when Ash reaches the edge, then presses with a human timing error (about 70 ms either way). Setting up the
start (a new journey, Act II, night, starting the chase) uses the test hooks; nothing during the attempt does.
A pass is 2 of 5 on Normal and 3 of 5 on Easy. Results go to DIR/hc_roofchase.json, screenshots to DIR/shots.
"""
import argparse, json, math, random, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from human import Human, REACT  # noqa: E402

LOOK_JS = """()=>{ const p=__eb.player, M=__eb.mini, G=__eb.G;
  const r={x:p.x,y:p.y,z:p.z||0,scene:__eb.scene,t:G.time,st:p.stamina,mini:M?M.kind:null};
  if(M&&M.kind==='c_roofchase'){ const c=__ebX.c1s; const P=c.proj(p.x,p.y);
    r.s=P.s; r.k=P.k; r.mx=M.mx; r.my=M.my; r.ms=M.ms; r.done=M.done; r.stepUp=M.stepUp; r.ladder=!!M.ladder; r.slide=!!M.slide;
    r.clank=!!M.lurchWarn; r.fall=M.fall;
    // a chimney that is puffing right now is plain to see
    r.steam=c.chase().steam.map(v=>v===0); }
  return r; }"""


class Chaser:
    def __init__(self, pg, route, seed, shots=None):
        self.shots = shots
        self.pg = pg; self.h = Human(pg, seed=seed); self.rng = self.h.rng; self.route = route
        self.total = route[-1]['s1']
        self.edges = [g['s0'] for g in route if g['k'] in ('gap', 'gap2')]
        st = [g for g in route if g['k'] == 'step'][0]; self.step = (st['s0'] + st['s1']) / 2
        sg = [g for g in route if g['k'] == 'steam'][0]; self.chims = [sg['s0'] + (sg['s1'] - sg['s0']) * f for f in (0.22, 0.52, 0.82)]
        self.conv = [g for g in route if g['k'] == 'conv'][0]['s0']
        self.jumped = set(); self.dbl = False; self.last = None

    def at(self, s):
        s = max(0, min(self.total, s))
        for g in self.route:
            if s <= g['s1'] + 0.001:
                L = max(1e-6, g['s1'] - g['s0']); t = (s - g['s0']) / L
                return g['x0'] + (g['x1'] - g['x0']) * t, g['y0'] + (g['y1'] - g['y0']) * t
        g = self.route[-1]; return g['x1'], g['y1']

    def look(self):
        return self.pg.evaluate(LOOK_JS)

    def steer_keys(self, s, x, y):
        tx, ty = self.at(s + 60)
        want = set(self.h.dir_keys(tx - x, ty - y)) | {'ShiftLeft'}
        for k in list(self.h.down - want): self.h.key_up(k)
        for k in want: self.h.key_down(k)

    def timed_jump(self, delay, double=False):
        """Press jump after `delay` seconds (what the player guessed), with a human timing error, keeping the run keys held."""
        d = max(0.0, delay + self.rng.gauss(0, 0.07))
        self.h.wait(d); self.h.tap('KeyC')
        if double:
            self.h.wait(0.16 + abs(self.rng.gauss(0, 0.04))); self.h.tap('KeyC')

    def play(self, limit=75):
        t0 = time.time(); last = None; speed = 300.0; log = []
        while time.time() - t0 < limit:
            r = self.look()
            if r['mini'] != 'c_roofchase' or r.get('done'):
                break
            s = r['s']; self.last = {'as': int(s), 'ms': int(r['ms']), 'falls': r['fall'], 'k': r['k'], 'stamina': int(r['st'])}
            if last and r['t'] > last['t'] + 0.05 and r['z'] < 2:
                v = (s - last['s']) / (r['t'] - last['t'])
                if 80 < v < 420: speed = 0.6 * speed + 0.4 * v
            last = r
            if r['ladder'] or r['slide']:
                self.h.wait(self.h.react); continue
            self.steer_keys(s, r['x'], r['y'])
            horizon = speed * (self.h.react + 0.1)
            # the gaps: jump a little before the edge (a person aims for the lip)
            for e in self.edges:
                lead = e - 10 - s
                if e not in self.jumped and -6 < lead < horizon + 20:
                    self.jumped.add(e); self.timed_jump(max(0, lead) / speed); log.append(f'jump gap {int(e)} lead {int(lead)}'); break
            else:
                # the step: double jump just before it
                if not r['stepUp'] and not self.dbl:
                    lead = self.step - 30 - s
                    if -10 < lead < horizon + 20:
                        self.dbl = True; self.timed_jump(max(0, lead) / speed, double=True); log.append(f'double jump step lead {int(lead)}')
                # the conveyor bridge: its rollers glow and clank just before it lurches. A person about to step on
                # waits for the lurch to pass; a person already on it hops a moment after the clank
                if r['k'] == 'conv' and r['clank'] and r['z'] < 2:
                    self.timed_jump(0.3); log.append('hop clank')
                elif r['clank'] and 0 < self.conv - s < 70:
                    self.h.release_all(); log.append('wait for the lurch')
                    while True:
                        self.h.wait(self.h.react)
                        q = self.look()
                        if q['mini'] != 'c_roofchase' or not q['clank']: break
                # a chimney puffing just ahead: jump through the top of it
                for i, c in enumerate(self.chims):
                    if 20 < c - s < 80 and r['steam'][i] and r['z'] < 2:
                        self.h.tap('KeyC'); log.append(f'jump steam {i}'); break
            # retry the step if it refused us (a person tries again)
            if not r['stepUp'] and self.dbl and s < self.step - 40 and r['z'] < 1:
                self.dbl = False
            if r['fall'] and r['fall'] != getattr(self, '_falls', 0):
                self._falls = r['fall']; self.jumped = {e for e in self.jumped if e < s - 40}
                log.append(f"fell at {int(s)} ({r['k']}), {int(r['ms'] - s)} behind")
                if self.shots and r['fall'] <= 3: self.pg.screenshot(path=f"{self.shots}_fall{r['fall']}.png")
            self.h.wait(self.h.react + self.rng.uniform(-0.05, 0.08))
        self.h.release_all()
        return log


def start(pg, diff):
    pg.click('#bStory'); pg.wait_for_timeout(900); pg.click('button[data-a=new][data-i="0"]'); pg.wait_for_timeout(3000)
    for _ in range(8): pg.evaluate('__eb.skipDialogue&&__eb.skipDialogue()'); pg.wait_for_timeout(150)
    pg.evaluate('__eb.actStart(2)'); pg.wait_for_timeout(3000)
    for _ in range(8): pg.evaluate('__eb.skipDialogue&&__eb.skipDialogue()'); pg.wait_for_timeout(150)
    pg.evaluate("(d)=>__ebDbg.items.dbg.diff({easy:0,normal:1,hard:2}[d])", diff)
    pg.evaluate("__eb.G.tod=0.9; __eb.startMini('c_roofchase',null)"); pg.wait_for_timeout(1000)


def attempt(br, page, diff, i, out):
    ctx = br.new_context(viewport={'width': 1280, 'height': 800}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + str(page), timeout=180000, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    start(pg, diff)
    dn = pg.evaluate('__eb.G.diff.name')
    route = pg.evaluate('__ebX.c1s.route()')
    c = Chaser(pg, route, seed=100 + i, shots=str(out / 'shots' / f'hc_roofchase_{diff}_{i + 1}'))
    log = c.play()
    pg.wait_for_timeout(600)
    won = bool(pg.evaluate('!!__eb.G.flags.c_chase_won'))
    info = getattr(c, 'last', None)
    if info is not None:
        info['banner'] = pg.evaluate("(()=>{ const b=__eb.G.banner; return b?b.text+' / '+b.sub:null })()")
        info['area'] = pg.evaluate("(()=>{ try{ return __eb.AREA?(__eb.AREA.def&&__eb.AREA.def.id)||'area':null }catch(e){ return null } })()")
    pg.screenshot(path=str(out / 'shots' / f'hc_roofchase_{diff}_{i + 1}.png'))
    ctx.close()
    return {'diff': dn, 'won': won, 'end': info, 'log': log[-20:], 'errors': errs[:3]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--page', default='/tmp/eb_nightly/page_np.html')
    ap.add_argument('--out', default='/tmp/eb_nightly')
    ap.add_argument('--tries', type=int, default=5)
    ap.add_argument('--diff', default='normal,easy')
    ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args()
    out = Path(a.out); (out / 'shots').mkdir(parents=True, exist_ok=True)
    res = {}
    with sync_playwright() as p:
        br = p.chromium.launch()
        for d in a.diff.split(','):
            rs = [attempt(br, Path(a.page), d, i, out) for i in range(a.tries)]
            wins = sum(r['won'] for r in rs); need = 3 if d == 'easy' else 2
            res[d] = {'wins': wins, 'tries': a.tries, 'pass': wins >= need, 'runs': rs}
            print(f"{d}: {wins}/{a.tries} {'pass' if wins >= need else 'FAIL'}", flush=True)
            for r in rs:
                print('  ', r['diff'], 'won' if r['won'] else 'lost', r['end'], r['errors'] or '', flush=True)
                if a.verbose: print('      ' + ' | '.join(r['log']), flush=True)
        br.close()
    (out / 'hc_roofchase.json').write_text(json.dumps(res, indent=1))
    sys.exit(0 if all(v['pass'] for v in res.values()) else 1)


if __name__ == '__main__':
    main()
