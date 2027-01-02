#!/usr/bin/env python3
"""Human check: the Dog Chase in Gearhaven's Lower Town (MINI.c_dogchase, Act II, c_bolt's 'chase' step).

    python3 tools/playtest/hc_dogchase.py [--page PAGE] [--out DIR] [--tries 5] [--diff normal,easy] [--verbose]

Played by the standard in human.py: real key presses, a look at the screen every quarter second, and only what a
player can see. What the bot reads while it plays: where Ash is, where Bolt is when he is on screen (otherwise the
goal marker the game points at, which is Bolt), the use prompt (a glowing grapple ring says GRAB), and the banners.
It runs at Bolt holding Shift like a kid does, and presses E whenever a GRAB prompt shows. Setting up the start (a
new journey, Act II, the Grapple Tail, the quest on its chase step, Ash on the quay road a short walk from the
cranes) uses the test hooks; nothing during the attempt does. Bolt starts running when Ash comes near the cranes.
A pass is 2 of 5 on Normal and 3 of 5 on Easy, within 90 seconds of the chase starting.
Results go to DIR/hc_dogchase.json, screenshots to DIR/shots.
"""
import argparse, json, math, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from human import Human  # noqa: E402

START = (7380, 26120)   # on the quay road, north of the cranes (Bolt is first seen at 7600, 26520)

LOOK_JS = """()=>{ const p=__eb.player, G=__eb.G, M=G.mini, v=__ebX.view();
  const r={x:p.x,y:p.y,z:p.z||0,scene:__eb.scene,t:G.time,st:p.stamina,mini:M?M.kind:null,done:M?!!M.done:false,
    caught:!!G.flags.c_bolt_caught, area:!!__eb.AREA, prompt:G.prompt?{text:String(G.prompt.text||''),kind:G.prompt.kind||'',x:G.prompt.x,y:G.prompt.y}:null,
    banner:G.banner?String(G.banner.text||''):null};
  if(M&&M.kind==='c_dogchase'){ const hw=v.W/2/v.zoom, hh=v.H/2/v.zoom;
    r.seen=Math.abs(M.bx-v.x)<hw&&Math.abs(M.by-v.y)<hh; r.bx=M.bx; r.by=M.by; r.run=!!M.run; r.i=M.i; }
  return r; }"""


def start(pg, diff):
    pg.click('#bStory'); pg.wait_for_timeout(900); pg.click('button[data-a=new][data-i="0"]'); pg.wait_for_timeout(3000)
    for _ in range(8): pg.evaluate('__eb.skipDialogue&&__eb.skipDialogue()'); pg.wait_for_timeout(150)
    pg.evaluate('__eb.actStart(2)'); pg.wait_for_timeout(3000)
    for _ in range(8): pg.evaluate('__eb.skipDialogue&&__eb.skipDialogue()'); pg.wait_for_timeout(150)
    pg.evaluate("(d)=>__ebDbg.items.dbg.diff({easy:0,normal:1,hard:2}[d])", diff)
    pg.evaluate("""(s)=>{ const G=__eb.G; G.abil.grapple=true; G.abil.claws=true; G.abil.shadow=true;
      if(!G.quests.c_bolt) __eb.startQuest('c_bolt'); G.tod=0.5; __eb.tp(s[0],s[1]); }""", list(START))
    pg.wait_for_timeout(1500)
    for _ in range(4): pg.evaluate('__eb.skipDialogue&&__eb.skipDialogue()'); pg.wait_for_timeout(150)


def play(pg, h, shots, limit=90):
    log = []; t0 = None; tw = time.time(); last_i = -1; stuck = 0; lastpos = None; n = 0; hang = 0
    while True:
        r = pg.evaluate(LOOK_JS); n += 1
        if r['caught'] or (r['mini'] == 'c_dogchase' and r['done']):
            log.append(f"caught at {int(time.time() - (t0 or tw))}s"); break
        if r['area']:
            log.append('went inside'); break
        if r['mini'] == 'c_dogchase' and t0 is None:
            t0 = time.time(); log.append('chase starts')
        if t0 is None:
            if time.time() - tw > 40: log.append('chase never started'); break
            gx, gy = 7600, 26520   # the quest marker: the cranes
        else:
            if time.time() - t0 > limit: log.append(f"time up, Bolt at point {r.get('i')}"); break
            gx, gy = r['bx'], r['by']
            if r.get('i') != last_i:
                last_i = r.get('i'); log.append(f"Bolt -> point {last_i}")
                if shots: pg.screenshot(path=f'{shots}_p{last_i}.png')
        if r['banner'] and 'ran back' in r['banner'] and (not log or 'ran back' not in log[-1]): log.append('Bolt ran back')
        # a GRAB prompt means a grapple ring is in reach: a kid presses E when the ring is on the way to Bolt
        bd = math.hypot(gx - r['x'], gy - r['y'])
        pr = r['prompt']
        if pr and pr['kind'] == 'grab' and pr.get('x') is not None and r['z'] < 20 \
                and math.hypot(gx - pr['x'], gy - pr['y']) < bd - 60:
            h.tap('KeyE'); log.append('grab')
        # hanging from a crane hook while Bolt is somewhere else: let go (jump)
        if r['z'] > 30 and bd > 110:
            hang += 1
            if hang >= 2: h.tap('KeyC'); log.append('drop'); hang = 0
        else:
            hang = 0
        dx, dy = gx - r['x'], gy - r['y']
        want = set(h.dir_keys(dx, dy)) | {'ShiftLeft'}
        # stuck against something: a kid wiggles sideways for a moment
        if lastpos and math.hypot(r['x'] - lastpos[0], r['y'] - lastpos[1]) < 4 and math.hypot(dx, dy) > 60:
            stuck += 1
            if stuck >= 3:
                a = math.atan2(dy, dx) + (1.6 if (n // 12) % 2 else -1.6)
                want = set(h.dir_keys(math.cos(a), math.sin(a))) | {'ShiftLeft'}
                if stuck == 3: log.append(f"stuck at {int(r['x'])},{int(r['y'])}")
                if stuck > 6: stuck = 0
        else:
            stuck = 0
        lastpos = (r['x'], r['y'])
        for k in list(h.down - want): h.key_up(k)
        for k in want: h.key_down(k)
        h.wait(h.react + h.rng.uniform(-0.05, 0.08))
    h.release_all()
    return log


def attempt(br, page, diff, i, out):
    ctx = br.new_context(viewport={'width': 1280, 'height': 800}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + str(page), timeout=180000, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    start(pg, diff)
    dn = pg.evaluate('__eb.G.diff.name')
    h = Human(pg, seed=300 + i)
    log = play(pg, h, str(out / 'shots' / f'hc_dogchase_{diff}_{i + 1}'))
    pg.wait_for_timeout(800)
    caught = any(l.startswith('caught') for l in log)
    # after the attempt (hooks are fine now): close Bolt's scene and check the quest moved on to cleaning him
    for _ in range(10): pg.evaluate('__eb.skipDialogue&&__eb.skipDialogue()'); pg.wait_for_timeout(250)
    pg.wait_for_timeout(1000)
    flag = bool(pg.evaluate('!!__eb.G.flags.c_bolt_caught'))
    step = pg.evaluate("(()=>{ const q=__eb.G.quests.c_bolt; return q?q.step:null })()")
    if caught and not flag: log.append(f'caught, but the quest did not move on (step {step})')
    won = caught and flag
    pg.screenshot(path=str(out / 'shots' / f'hc_dogchase_{diff}_{i + 1}.png'))
    ctx.close()
    return {'diff': dn, 'won': won, 'step': step, 'log': log[-25:], 'errors': errs[:3]}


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
                print('  ', r['diff'], 'won' if r['won'] else 'lost', 'quest step', r['step'], r['errors'] or '', flush=True)
                if a.verbose: print('      ' + ' | '.join(r['log']), flush=True)
        br.close()
    (out / 'hc_dogchase.json').write_text(json.dumps(res, indent=1))
    sys.exit(0 if all(v['pass'] for v in res.values()) else 1)


if __name__ == '__main__':
    main()
