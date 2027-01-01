#!/usr/bin/env python3
"""Emberblood playtest suite (Playwright, headless Chromium).

    python3 tools/playtest/run.py [--out DIR] [--only boot,saves,chapters,quests,areas,looks] [--acts 1,2,3,4,5]
                                  [--no-build] [--make-saves]

It builds the game (node build.mjs), wraps dist/artifact.html in a test page, and runs the scenarios below.
Every check prints one line ("ok", "FAIL", "warn" or "note") and the whole run is written to DIR/summary.json,
with screenshots in DIR/shots. Exit code 1 if any check failed.

Scenarios
  boot      a new journey with the prologue on, then skipped; the title screen; the default look
  saves     every save in tools/playtest/saves/*.json loads into slot 1 and resumes at its stage with no errors
  chapters  for each act: jump to its start (__eb.actStart), then autoplay every chapter in order
  quests    for each act, after its chapters: autoplay every side quest of that act (stuck quests are "warn")
  areas     every interior, cave and dungeon is entered and left in the Realistic look
  looks     screenshots of named spots at noon and at night, desktop and phone, in all three looks

The story autoplay teleports and uses the game's own story engine (e10_story.js s10Autoplay): it proves the
story can be finished, not that a person can finish it. Human checks (real key presses, human reaction times,
no debug hooks) live in tools/playtest/human.py.
Known test-driver limits that are not game bugs are listed in tools/playtest/known.json.
"""
import argparse, json, re, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>')
# console errors that come from the network being off in a test page, not from the game
NET_NOISE = re.compile(r'Failed to load resource|net::ERR|ERR_|fetch|NetworkError|CORS|workers\.dev|games\.mueller\.codes|challenges\.cloudflare', re.I)


class Run:
    def __init__(self, out):
        self.out = out; self.checks = []; self.t0 = time.time()
        (out / 'shots').mkdir(parents=True, exist_ok=True)

    def add(self, scen, name, status, detail=''):
        self.checks.append({'scenario': scen, 'name': name, 'status': status, 'detail': detail,
                            't': round(time.time() - self.t0)})
        tag = {'ok': 'ok  ', 'fail': 'FAIL', 'warn': 'warn', 'note': 'note'}[status]
        print(f'  {tag} [{scen}] {name}' + (f'  ({detail})' if detail and status != 'ok' else ''), flush=True)

    def check(self, scen, name, cond, detail=''):
        self.add(scen, name, 'ok' if cond else 'fail', detail)
        return cond

    def write(self):
        fails = [c for c in self.checks if c['status'] == 'fail']
        warns = [c for c in self.checks if c['status'] == 'warn']
        s = {'ok': sum(c['status'] == 'ok' for c in self.checks), 'failed': len(fails), 'warned': len(warns),
             'seconds': round(time.time() - self.t0), 'fails': fails, 'warns': warns, 'checks': self.checks}
        (self.out / 'summary.json').write_text(json.dumps(s, indent=1))
        print(f"\n{s['ok']} ok, {s['failed']} failed, {s['warned']} warnings, {s['seconds']}s -> {self.out}/summary.json")
        return s


def build(out, no_build):
    log = ''
    if not no_build:
        r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, capture_output=True, text=True)
        log = (r.stdout + r.stderr)[-3000:]
        if 'built docs/index.html' not in r.stdout:
            return False, log
    art = (ROOT / 'dist' / 'artifact.html').read_text()
    (out / 'page.html').write_text(HEAD + art + '</body></html>')
    (out / 'page_np.html').write_text(HEAD + '<script>window.__ebNoPrologue=true</script>' + art + '</body></html>')
    return True, log


class Game:
    def __init__(self, browser, page, phone=False):
        vp = {'width': 390, 'height': 844} if phone else {'width': 1280, 'height': 800}
        self.ctx = browser.new_context(viewport=vp, device_scale_factor=2 if phone else 1, has_touch=phone, is_mobile=phone)
        self.pg = self.ctx.new_page(); self.errs = []; self.console = []
        self.pg.on('pageerror', lambda e: self.errs.append(str(e)[:300]))
        self.pg.on('console', lambda m: m.type == 'error' and not NET_NOISE.search(m.text) and self.console.append(m.text[:300]))
        self.pg.goto('file://' + str(page), timeout=180000, wait_until='domcontentloaded')
        self.pg.wait_for_timeout(2500)

    def ev(self, js, arg=None):
        return self.pg.evaluate(js, arg) if arg is not None else self.pg.evaluate(js)

    def wait(self, ms):
        self.pg.wait_for_timeout(ms)

    def skip(self, n=8):
        for _ in range(n):
            try: self.ev('__eb.skipDialogue&&__eb.skipDialogue()')
            except Exception: pass
            self.wait(150)

    def new_journey(self, slot=0):
        self.pg.click('#bStory'); self.wait(900)
        self.pg.click(f'button[data-a=new][data-i="{slot}"]'); self.wait(3000); self.skip()

    def shot(self, name):
        self.pg.screenshot(path=str(OUT / 'shots' / f'{name}.png'))

    def close(self):
        self.ctx.close()


def quests_by_act():
    out = {}
    for f in sorted((ROOT / 'game' / 'story').glob('act*/q_*.js')):
        t = f.read_text()
        for m in re.finditer(r"quest\(\{\s*id:\s*'([^']+)',\s*act:\s*(\d)", t):
            out.setdefault(int(m.group(2)), []).append(m.group(1))
    return out


def autoplay(g, cid, secs=240):
    return g.ev(f"""(id)=>Promise.race([__eb.story.autoplay(id),
        new Promise(r=>setTimeout(()=>r({{ok:false,failAt:'timeout',log:[]}}),{secs*1000}))])""", cid)


def s_boot(R, br):
    g = Game(br, OUT / 'page.html')
    R.check('boot', 'title screen shows', g.ev("!!document.querySelector('#bStory')"))
    g.pg.click('#bStory'); g.wait(900); g.pg.click('button[data-a=new][data-i="0"]'); g.wait(6000)
    g.shot('boot_prologue')
    try: g.ev('window.__ebDbg&&__ebDbg.pro&&__ebDbg.pro.skip&&__ebDbg.pro.skip()')
    except Exception: pass
    g.wait(2500); g.skip(); g.shot('boot_after_prologue')
    R.check('boot', 'a new journey reaches play', g.ev('__eb.scene') in ('play', 'dialog', 'cutscene'), g.ev('__eb.scene'))
    R.add('boot', 'default look', 'note', str(g.ev("(window.__ebX&&__ebX.LOOK&&__ebX.LOOK.re)?'realistic':'other'")))
    R.check('boot', 'no page errors', not g.errs, '; '.join(g.errs[:3]))
    if g.console: R.add('boot', 'console errors', 'warn', '; '.join(g.console[:3]))
    g.close()


def s_saves(R, br):
    files = sorted((HERE / 'saves').glob('*.json'))
    if not files:
        R.add('saves', 'no saves in tools/playtest/saves', 'warn'); return
    for f in files:
        s = json.loads(f.read_text())
        g = Game(br, OUT / 'page_np.html')
        g.ev("(s)=>{ localStorage.clear(); localStorage.setItem('eb_world3', JSON.stringify(s)); }", s)
        g.pg.reload(wait_until='domcontentloaded'); g.wait(2500)
        g.ev('__eb.startStory(true)'); g.wait(3000); g.skip()
        st = g.ev('__eb.G&&__eb.G.stage')
        R.check('saves', f'{f.stem} resumes at {s.get("stage")}', st == s.get('stage') and not g.errs,
                f'stage {st}; ' + '; '.join(g.errs[:2]))
        g.shot(f'save_{f.stem}')
        g.close()


def s_chapters(R, br, acts, quests, make_saves):
    known = json.loads((HERE / 'known.json').read_text()) if (HERE / 'known.json').exists() else {}
    kch = known.get('chapters', {}); kq = known.get('quests', {})
    qba = quests_by_act() if quests else {}
    for act in acts:
        g = Game(br, OUT / 'page_np.html'); g.new_journey()
        if act > 1:
            g.ev(f'__eb.actStart({act})'); g.wait(3000); g.skip()
        chs = [c for c in g.ev('__eb.story.chapters()') if c.get('act') == act]
        for c in chs:
            n = len(g.errs)
            r = autoplay(g, c['id'])
            serr = g.ev('__eb.story.errors()') or []
            tail = ' | '.join((r.get('log') or [])[-3:])
            if not r.get('ok') and kch.get(c['id']) and kch[c['id']] == r.get('failAt'):
                R.add('chapters', f"act {act} {c['id']}", 'note', f"known driver stop at {r.get('failAt')}")
            else:
                R.check('chapters', f"act {act} {c['id']}", bool(r.get('ok')) and len(g.errs) == n,
                        f"stuck at {r.get('failAt')}; {tail}; " + '; '.join(g.errs[n:n + 2]))
            if serr: R.add('chapters', f"act {act} {c['id']} story errors", 'warn', '; '.join(map(str, serr[-3:])))
        g.shot(f'act{act}_end')
        if make_saves:
            g.ev('__eb.saveGame&&__eb.saveGame()'); g.wait(500)
            s = g.ev("JSON.parse(localStorage.getItem('eb_world3')||'null')")
            if s: (HERE / 'saves' / f'act{act}_end.json').write_text(json.dumps(s))
        for qid in qba.get(act, []):
            n = len(g.errs)
            r = autoplay(g, qid, 90)
            if len(g.errs) > n:
                R.add('quests', f'act {act} {qid}', 'fail', '; '.join(g.errs[n:n + 2]))
            elif r.get('ok'):
                R.add('quests', f'act {act} {qid}', 'ok')
            elif kq.get(qid):
                R.add('quests', f'act {act} {qid}', 'note', f"known: {kq[qid]}")
            else:
                R.add('quests', f'act {act} {qid}', 'warn', f"stuck at {r.get('failAt')}; " + ' | '.join((r.get('log') or [])[-2:]))
        R.check('chapters', f'act {act}: no page errors', not g.errs, '; '.join(g.errs[:3]))
        g.close()


def s_areas(R, br):
    g = Game(br, OUT / 'page_np.html'); g.new_journey()
    ids = g.ev('Object.keys(__eb.AREADEFS)')
    bad = {}
    for a in ids:
        n = len(g.errs)
        try:
            g.ev(f'__eb.enterArea({json.dumps(a)})'); g.wait(300); g.ev('__eb.exitArea()'); g.wait(100)
        except Exception as e:
            bad[a] = str(e)[:200]
        if len(g.errs) > n: bad[a] = g.errs[n]
    R.check('areas', f'{len(ids)} areas enter and leave with no errors', not bad, json.dumps(bad)[:600])
    g.close()


SPOTS = [('emberhollow', 1, 'village'), ('brindlecross', 1, 'brindle'), ('mire', 1, 'mire'), ('lodge', 1, 'lodge'),
         ('gearhaven', 2, 'c_gearhaven'), ('hearthold', 3, 'f_hearthold'), ('moonfall', 4, 'm_terrace'), ('peak', 5, 'n_summit')]


def s_looks(R, br):
    for phone in (False, True):
        for act in sorted({s[1] for s in SPOTS}):
            g = Game(br, OUT / 'page_np.html', phone=phone); g.new_journey()
            if act > 1: g.ev(f'__eb.actStart({act})'); g.wait(3000); g.skip()
            try: g.ev('__eb.AREA&&__eb.exitArea()')
            except Exception: pass
            for name, a, poi in [s for s in SPOTS if s[1] == act]:
                if not g.ev(f'!!__eb.POI[{json.dumps(poi)}]'):
                    R.add('looks', f'{name}: no POI {poi}', 'warn'); continue
                g.ev(f'__eb.tp(__eb.POI[{json.dumps(poi)}].x, __eb.POI[{json.dumps(poi)}].y+60)')
                for look in ('realistic', 'storybook', 'classic'):
                    g.ev(f'__ebX.setLook({json.dumps(look)})')
                    for tod, tn in ((0.5, 'noon'), (0.95, 'night')):
                        g.ev(f'__eb.setTime({tod})'); g.wait(900); g.skip(2)
                        g.shot(f"look_{'phone' if phone else 'desk'}_{name}_{look}_{tn}")
                g.ev("__ebX.setLook('realistic')")
            R.check('looks', f"act {act} {'phone' if phone else 'desktop'}: no page errors", not g.errs, '; '.join(g.errs[:3]))
            g.close()


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/tmp/eb_playtest')
    ap.add_argument('--only', default='boot,saves,chapters,quests,areas,looks')
    ap.add_argument('--acts', default='1,2,3,4,5')
    ap.add_argument('--no-build', action='store_true')
    ap.add_argument('--make-saves', action='store_true', help='write each act end as tools/playtest/saves/act<n>_end.json')
    a = ap.parse_args()
    OUT = Path(a.out); OUT.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(',')); acts = [int(x) for x in a.acts.split(',') if x]
    R = Run(OUT)
    ok, log = build(OUT, a.no_build)
    R.check('build', 'node build.mjs (story check included)', ok, log[-600:])
    if not ok:
        R.write(); sys.exit(1)
    with sync_playwright() as p:
        br = p.chromium.launch()
        if 'boot' in only: s_boot(R, br)
        if 'saves' in only: s_saves(R, br)
        if 'chapters' in only or 'quests' in only: s_chapters(R, br, acts, 'quests' in only, a.make_saves)
        if 'areas' in only: s_areas(R, br)
        if 'looks' in only: s_looks(R, br)
        br.close()
    s = R.write()
    sys.exit(1 if s['failed'] else 0)


if __name__ == '__main__':
    main()
