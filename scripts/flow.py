"""OCR helpers for the mission scripts: find buttons by their text, wait for a screen, fail loudly.
Text matching is English (every account's UI language). An unexpected screen times out a wait and the script
stops with exit 1 (Stop), never guessing."""
import contextlib, json, os, re, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tap import dev, grab, swipe, tap as tap_wait   # dev/swipe: 1080x1920 coords -> the device's (tap.py SIZE)

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.environ['D']
PKGS = ('com.and.brawlen.web', 'com.and.brawl.en')   # web build (Kong) / store build (instances cloned 2026-11-27)

class Stop(Exception): pass


near = lambda p, c, tol=30: all(abs(a - b) <= tol for a, b in zip(p, c))


def is_main(im=None):
    """Main screen = the blue Recruit icon of the bottom bar (dimmed under a popup). The one copy (boot.sh polls the
    same pixel with tap.py --until 92,1788,0,158,230)."""
    return near((im or grab()).getpixel((92, 1788)), (0, 158, 230), 40)


def tap(x, y): subprocess.run(['adb', '-s', D, 'shell', 'input', 'tap', *dev(x, y)])




def focus():
    out = subprocess.run(['adb', '-s', D, 'shell', 'dumpsys', 'window'], capture_output=True, text=True).stdout
    # the LAST line is live: `dumpsys window` prints the last ANR's record first - a Play Store hang on Kong (2026-12-02) read
    # as "game not in front" = 10 relaunches, then as the ad while the live focus was null = ads cut, no reward
    return ([l for l in out.splitlines() if 'mCurrentFocus' in l] or [''])[-1]


def in_game(): return 'AppActivity' in focus()


BOOT = os.path.join(HERE, 'boot.sh')
MAX_RELAUNCHES = int(re.search(r'^MAX_RELAUNCHES=(\d+)', open(BOOT).read(), re.M)[1])   # the one limit lives in boot.sh
RELAUNCHES = 0


def relaunch(acct=None):
    """Game crashed / killed to the Android home (Aminor, Tiger, bishop1 fr 2026-11-20 sat on the launcher after boot) ->
    scripts/boot.sh on this instance (the one relaunch: force-stop, launch, Start, popups, the instance's own account),
    then ACCOUNT=acct stabilize.py when acct isn't the instance's own (Kong II on Kong's). Max MAX_RELAUNCHES per run
    (Nick 2026-10-27; every task 2026-11-20). True = clean main screen."""
    global RELAUNCHES
    if RELAUNCHES >= MAX_RELAUNCHES: print(f'    game not in front, {MAX_RELAUNCHES} relaunches used; stop', flush=True); return False
    RELAUNCHES += 1
    import accounts
    info, inst = accounts.mumu(), acct and accounts.instance(acct)
    # by the account's instance name (a stopped instance has no adb port; boot.sh starts it), else by this serial's port
    idx = info[inst]['index'] if inst in info else next(
        (r['index'] for r in info.values() if str(r.get('adb_port')) == D.rsplit(':', 1)[-1]), None)
    if idx is None:
        RELAUNCHES = MAX_RELAUNCHES                       # nothing to boot: no point retrying
        print(f'    game not in front, no MuMu instance for {acct or D}; stop', flush=True); return False
    print(f'    game not in front ({focus().strip()[-45:]}) -> boot.sh {idx} ({RELAUNCHES}/{MAX_RELAUNCHES})', flush=True)
    out = subprocess.run([BOOT, str(idx)], capture_output=True, text=True).stdout
    # by the instance's name: an instance restart can come back on another adb port (Gambler 2026-11-21: 26816 -> 26817)
    name = next(n for n, r in info.items() if r['index'] == idx)
    line = next((l for l in out.splitlines() if l.startswith(name + ' 127.')), '?'); print(f'    relaunch: {line}', flush=True)
    if ' logged-out' in line:                              # login screen: skip the account, no more relaunches (Nick 2026-11-22)
        RELAUNCHES = MAX_RELAUNCHES; print('    logged out: skip this account (CLAUDE.md "Logged out")', flush=True); return False
    if ' ready ' not in line: return False
    if D not in line: print(f'    relaunch: {name} is on a new adb port ({line[len(name) + 1:].split()[0]}), was {D}; stop - re-run with that serial', flush=True); return False
    if not acct or accounts.field(acct, 'mumu_instance'): return True   # no account given, or the instance's own
    r = subprocess.run([sys.executable, os.path.join(HERE, 'stabilize.py')], env=dict(os.environ, ACCOUNT=acct),
                       capture_output=True, text=True, cwd=tempfile.gettempdir())
    print(f'    relaunch: {acct}: {(r.stdout.strip().splitlines() or ["?"])[-1]}', flush=True)
    return r.returncode == 0


@contextlib.contextmanager
def no_dynamic_fps():
    """MuMu "dynamic frame rate" off on this instance for the block, back to its old value after (Nick 2026-11-29:
    Gate of Darkness - "Network issue" ~40 s into every run on the clones)."""
    import accounts
    r = next((r for r in accounts.mumu().values() if str(r.get('adb_port')) == D.rsplit(':', 1)[-1]), None)
    cfg = lambda v: subprocess.run([accounts.MUMU, 'config', str(r['index']), '--setting', json.dumps({'dynamicFpsEnable': v})],
                                   capture_output=True)
    old = r and json.loads(subprocess.check_output([accounts.MUMU, 'config', str(r['index'])]))['return']['callback'].get('dynamicFpsEnable')
    if old: cfg(False); print('    dynamic fps off', flush=True)
    try: yield
    finally:
        if old: cfg(True); print('    dynamic fps back on', flush=True)


def after_restart():
    """The game just (re)started - a reload after "Network issue" -> Confirm. A popup can ALWAYS show then (Nick 2026-11-22:
    Knight I waited ~3 min for a main screen hidden by Snow Carnival): wait out the loading, tap Start if the title screen
    shows (Chien Than 11-11), and the moment a popup or the main screen is up, clear the popups exactly like boot does -
    stabilize.main(): tick "Do not remind me today", then X (Cancel / "Tap anywhere to close", never GO). True = clean main."""
    from stabilize import close_x, main as clear_popups      # stabilize imports flow
    for _ in range(60):
        im = grab()
        if is_main(im) or close_x(im): break
        boxes = ocr(im, net=True)
        if find(boxes, r'Do not remind me today|Tap anywhere to close|^Cancel$'): break
        if s := find(boxes, r'^Start$', (300, 1400, 780, 1620)): tap_wait(*s)
        time.sleep(1)
    return clear_popups() == 0


def home():
    """Back to the main screen - the one copy (every script; Nick 2026-11-20): back arrow / popup handling, max 8 tries.
    Back can land on Recruit -> back again.
    Game not in front (crashed to the Android home) -> flow.relaunch() = boot.sh on this instance."""
    if not in_game(): return relaunch(os.environ.get('ACCOUNT'))
    for _ in range(8):
        if is_main(): return True
        boxes = ocr(net=True)
        try:
            if tickets_full(boxes): continue
        except Stop as e: print(f'    {e}', flush=True); return False
        if find(boxes, r'Do not remind me today'):
            tap_text(r'Do not remind me today', boxes=boxes)
            from stabilize import close_x                   # stabilize imports flow
            x = close_x(grab())                                    # back arrow can't close event popups (Knight II 2026-10-28)
            if x: tap_wait(*x); time.sleep(1); continue
        if find(boxes, r'^Exit') and find(boxes, r'^Confirm$'): tap_text(r'^Confirm$', boxes=boxes); continue
        if find(boxes, r'Network issue') and find(boxes, r'^Confirm$'):   # mid-battle (pawn1 gate 2026-11-10): Confirm reloads
            tap_text(r'^Confirm$', boxes=boxes); print('    network issue popup -> Confirm (game reloads)', flush=True)
            print(f'    after reload: {"main" if after_restart() else "popups not cleared"}', flush=True)
            continue
        tap_wait(92, 1810); time.sleep(0.8)
    for _ in range(3):                                   # screens without the back arrow (hero detail, Cmajor 2026-10-31):
        if is_main(): return True                        # Android Back - never on main (it opens a dialog there)
        subprocess.run(['adb', '-s', D, 'shell', 'input', 'keyevent', '4']); time.sleep(1.2)
    return is_main()


def find_x(im):
    """Centre of an ad's close X in a top corner, or None: two crossing diagonals of one colour, the 4 gaps between the
    arms clearly another. Its place moves per ad: Vungle (1015,65), AppLovin (1005,124) - Tiger 2026-12-02. Checked on the screens in
    scripts/ads (test_watch_ad.py)."""
    import numpy as np
    a = np.asarray(im.convert('RGB')).astype(int); best = None
    for x0, x1 in ((870, 1050), (30, 210)):
        c = a[35:185, x0:x1]
        at = lambda dx, dy: np.abs(a[35 + dy:185 + dy, x0 + dx:x1 + dx] - c).max(axis=2)
        for h in (10, 12, 14, 16, 18, 20, 24):
            arms = np.max([at(sx * d, sy * d) for sx in (1, -1) for sy in (1, -1) for d in (h // 2, round(h * .8))], axis=0)
            gap = np.min([at(dx, dy) for d in (round(h * .6), h) for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d))], axis=0)
            score = np.where((arms <= 45) & (gap >= 45), gap - arms, 0)
            y, x = np.unravel_index(score.argmax(), score.shape)
            if score[y, x] and (best is None or score[y, x] > best[0]): best = (score[y, x], (int(x) + x0, int(y) + 35))
    return best and best[1]


# earliest close per ad network, s from the ad button (694 ads 2026-11-20 .. 12-02: AdMob 123 closes under 50 s, Vungle 19 and
# Mintegral 14 at 30-59 s, AppLovin 9 at 20-49 s - no reward lost; AppLovin under 20 s lost 3 of 8). Other networks: 60.
AD_WAIT = {'AdActivity': 0, 'AppLovin': 20, 'Vungle': 30, 'MBReward': 30}
AD_LOG = os.path.join(HERE, '..', 'logs', 'ads')   # a stuck ad's screen; a labelled one goes to scripts/ads (test_watch_ad.py)


def watch_ad(timeout=120, log=print):
    """After an ad-button tap (no-pass accounts, Nick 2026-11-08: watch the ads): no ad took over -> True at once.
    Nick 2026-12-02 ("fast and precision"): the only tap is an X seen on screen (find_x), from AD_WAIT on and only with no
    countdown up; then look again (video -> end card -> download page have their own X). No X -> keep looking, one Back
    at 90 s. A tap that opened a store page / browser = a wrong spot, never tapped again in this ad; the store is Backed
    out / force-stopped. A "Confirm to close?" dialog = no reward yet -> resume, retry in 15 s. True once the game is in
    front again (the caller checks the reward popup); False after `timeout` s, the screen saved in logs/ads."""
    t0 = time.time()
    while time.time() - t0 < 6:
        if not in_game(): break
        time.sleep(1)
    else: return True
    log(f'    ad: {focus().strip()[-45:]}')
    taps, hold, seen, last, bad, hits, backed, im = 0, 0, 0, None, [], [], False, None
    near_any = lambda p, spots: sum(abs(p[0] - q[0]) < 30 and abs(p[1] - q[1]) < 30 for q in spots)
    while (el := time.time() - t0) < timeout:
        f = focus()
        if 'AppActivity' in f: log(f'    ad closed after {el:.0f}s ({taps} close taps)'); return True
        # no window in front = the ad still loading, not another app (pulling the game up there = no ad at all)
        if 'mCurrentFocus=null' in f: time.sleep(1); continue
        if f and not any(p in f for p in PKGS):   # a close tap opened Play Store / settings / feedback (Gambler 11-18)
            if last: bad.append(last); log(f'    ad: the tap at {last} opened another app -> not there again'); last = None
            # Back first (the store page closes, the ad is in front again) - on the store-build clones the launcher intent
            # alone left Play Store's sign-in page up 6x (Gambler 2026-11-27); then the icon-tap intent (running task to
            # the front, no restart; Nick)
            subprocess.run(['adb', '-s', D, 'shell', 'input', 'keyevent', '4']); time.sleep(1.5)
            f2 = focus()
            # still out: force-stop that app (Play Store / browser) -> the ad below is in front again; Back + the launcher
            # intent kept the browser up 9x (Gambler grocery 2026-11-27)
            if (m := re.search(r'u0 ([\w.]+)/', f2)) and m[1] not in PKGS:
                subprocess.run(['adb', '-s', D, 'shell', 'am', 'force-stop', m[1]]); time.sleep(1.5); f2 = focus()
            if f2 and not any(p in f2 for p in PKGS):
                for p in PKGS: subprocess.run(['adb', '-s', D, 'shell', 'monkey', '-p', p, '-c',
                                               'android.intent.category.LAUNCHER', '1'], capture_output=True)
            log(f'    ad opened {f.strip()[-50:]} -> back to the game'); time.sleep(2); continue
        if time.time() < hold: time.sleep(1); continue   # resumed after a close-confirm: let the countdown run
        try: im = grab(); boxes = ocr(im)
        except RuntimeError: time.sleep(1); continue   # screencap hung 3x under a playable (Gambler/bishop1 2026-11-13): no read, no tap
        # the ad asks to confirm the close = closing now forfeits the reward (Nick 2026-11-30: storm free-ticket ads closed
        # via "Close it" gave no ticket, Tiger/Knight I/II) -> never confirm: resume, wait 15 s, try closing again
        if find(boxes, r'(?i)^Close it$|confirm to close|not be rewarded|lose (the |your )?reward|^(close|skip) (video|ad)\?'):
            b = find(boxes, r'(?i)^(continue|resume|keep watching|cancel|back to video)')
            if b: tap(*b)
            else: subprocess.run(['adb', '-s', D, 'shell', 'input', 'keyevent', '4'])
            log(f'    ad close-confirm ({el:.0f}s) -> {"resumed" if b else "Back"}, not closing yet: {joined(boxes)[:80]}')
            hold, last = time.time() + 15, None; continue
        # Mintegral's "Feedback" dialog (Kratos, Tiger, Pawn II 2026-12-01): Back and the X ignore it -> its own x
        if find(boxes, r'^Feedback$') and find(boxes, r'^Submit$'):
            tap(*(find(boxes, r'^[xX]$', (650, 600, 1000, 800)) or (832, 688))); time.sleep(1); log('    ad: Feedback dialog closed'); continue
        if find(boxes, r'\d+\s*s\b|rewarded|Reward in', (0, 0, 1080, 300)): seen = time.time()   # "17s left to be rewarded" / "Reward in 15s"
        wait_s = next((v for k, v in AD_WAIT.items() if k in f), 60)
        x = find_x(im) if el >= wait_s and time.time() - seen >= 3 else None
        if x and not near_any(x, bad) and near_any(x, hits) < 5:   # the same spot up to 5x: Vungle's 3 pages share it
            tap(*x); taps += 1; last = x; hits.append(x); log(f'    ad: X at {x} ({el:.0f}s)')
        elif el >= 90 and not backed and time.time() - seen >= 3:
            backed, last = True, None; log(f'    ad: no X by {el:.0f}s -> one Back')
            subprocess.run(['adb', '-s', D, 'shell', 'input', 'keyevent', '4'])
        time.sleep(1.5)
    try:
        os.makedirs(AD_LOG, exist_ok=True); shot = os.path.join(AD_LOG, f'{time.strftime("%Y-%m-%d_%H%M%S")}_{D.split(":")[-1]}.png'); (im or grab()).save(shot)
    except Exception as e: shot = f'not saved: {e}'
    log(f'    ad still up after {timeout}s: {joined(ocr())[:120]} (screen {shot})'); return False


# Vision returns Cyrillic/Greek look-alikes even with en-US only ('Оccиpy' -> ^Occupy$ missed, 13 empty Canyon spots
# cancelled 2026-12-01; 'reaкavoо', 'HBсOM' in the logs) -> fold them to Latin for every caller. The game UI is English.
LATIN = str.maketrans('АВСЕНІКМОРТХУаеікморстухиѕјԁɡΑΒΕΗΙΚΜΝΟΡΤΧΥΖαορτυνκ', 'ABCEHIKMOPTXYaeikmopctyxusjdgABEHIKMNOPTXYZaoptuvk')


def ocr(im=None, net=False):
    """[(x, y, w, h, text)] in device coords, top-left origin. A live read showing "Network issue detected" raises Stop
    unless net=True, so the step fails at once and the runner's home() reloads (Nick 2026-11-12: back to work asap —
    Boudior's gate fight loop polled 3 min past the popup)."""
    binary = os.path.join(HERE, 'ocr')
    if not os.path.exists(binary):
        subprocess.run(['swiftc', '-O', binary + '.swift', '-o', binary], check=True)
    with tempfile.NamedTemporaryFile(suffix='.png') as f:
        (im or grab()).save(f.name)
        out = subprocess.run([binary, f.name], capture_output=True, text=True).stdout
    boxes = []
    for line in out.splitlines():
        xywh, _, t = line.partition('\t')
        boxes.append((*map(int, xywh.split()), t.translate(LATIN)))
    if im is None and not net and any('Network issue' in b[4] for b in boxes): raise Stop('network issue popup (reload)')
    return boxes


def find(boxes, pattern, region=(0, 0, 1080, 1920)):
    """Center (x, y) of the first box whose text matches pattern (re.search) inside region x0,y0,x1,y1."""
    x0, y0, x1, y1 = region
    for x, y, w, h, t in boxes:
        if x0 <= x + w // 2 <= x1 and y0 <= y + h // 2 <= y1 and re.search(pattern, t):
            return x + w // 2, y + h // 2
    return None


def joined(boxes): return ' | '.join(b[4] for b in boxes)


def tickets_full(boxes):
    """"Current entry tickets have reached the max" popup (can pop over any screen): Confirm (opens the Arena), spend
    every ticket with arena.py, back to the main screen. True if it was up. The interrupted step's screen is gone, so
    callers redo it (Nick 2026-10-31: the rule is exhaust them now; Cancel + arena2 later wasted the refills)."""
    t = joined(boxes)
    if not ('reached the' in t and 'max' in t): return False
    acct = os.environ.get('ACCOUNT')
    if not acct: raise Stop('MATCH_FULL popup but no ACCOUNT env to run arena.py with')
    c = find(boxes, r'^Confirm$')
    if not c: raise Stop('MATCH_FULL popup without a Confirm button')
    tap_wait(*c); wait(r'^Lineup$|Ranking', 10)
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arena.py'), acct],
                       capture_output=True, text=True)
    print('    tickets-full popup: Confirm -> arena.py:', (r.stdout.strip().splitlines() or ['?'])[-1], flush=True)
    if r.returncode: raise Stop('MATCH_FULL: arena.py failed (screenshot v_arena.png)')
    if home(): return True
    raise Stop('MATCH_FULL: arena tickets spent but not back on the main screen')


def wait(pattern, timeout=10, region=(0, 0, 1080, 1920)):
    """Poll until a box matches; returns the boxes. Stop on timeout."""
    t0 = time.time()
    while True:
        boxes = ocr()
        if find(boxes, pattern, region): return boxes
        if tickets_full(boxes): raise Stop('MATCH_FULL: arena tickets spent, redo this step')
        # mid-run auto-logout (Gambler 11-30, 12-01, 12-02; Pawn I 12-03): stop, don't wait out the timeout (CLAUDE.md "Logged out")
        if re.search(r'Session expired', joined(boxes)): raise Stop('LOGGED_OUT: "Session expired, please log in again" - skip the account, never log back in')
        if time.time() - t0 > timeout: raise Stop(f'waited {timeout}s for {pattern!r}; screen: {joined(boxes)[:200]}')
        time.sleep(0.7)


def tap_banner(pattern, region):
    """Main-screen event banner (fr / tc). Right after the game opens, an event banner (Autumn Quest, puzzle, wish,
    treasure) shows zoomed over all the banners with an "Auto-close N" countdown for 3-5 s, then shrinks back (Nick
    2026-12-04, screenshot; Cmajor fr 12-02: the tap missed the event screen) -> poll until it's gone, never tap its X
    (it can close under the tap and the tap lands on a banner)."""
    t0 = time.time()
    while re.search(r'Auto-close', joined(ocr())) and time.time() - t0 < 10: time.sleep(1)
    return tap_text(pattern, region, wait(pattern, 15, region))


def tap_text(pattern, region=(0, 0, 1080, 1920), boxes=None, settle=True):
    p = find(boxes or ocr(), pattern, region)
    if not p: raise Stop(f'no button {pattern!r} on screen')
    tap_wait(*p) if settle else tap(*p)
    return p


def battle(start_screen, timeout=180, setup=None):
    """Challenge (bottom) -> lineup Start -> result -> close -> back on start_screen. Never 'Challenge again'.
    setup() runs on the lineup screen before Start. Returns the result screen's text."""
    tap_text(r'^Challenge$', (0, 1600, 1080, 1920))
    boxes = wait(r'^Start$', 10)
    if setup: setup(); boxes = wait(r'^Start$', 10)
    if not find(boxes, r'^Start$', (0, 1650, 1080, 1920)): raise Stop('Start not at the bottom of the lineup screen')
    tap_text(r'^Start$', (0, 1650, 1080, 1920), boxes)
    res = joined(wait(r'Tap anywhere to close', timeout))
    t0 = time.time()
    while time.time() - t0 < 15:
        boxes = ocr()
        if find(boxes, start_screen): return res
        c = find(boxes, r'^Confirm$')
        # Confirm, or 'Tap anywhere' at the TOP: (540,1700) below "Challenge again" started the next Tower floor on a
        # Victory (Knight I/Chien Than/Knight II 2026-11-01: a new fight was running when the close loop gave up)
        tap(*(c or (540, 120))); time.sleep(1.5)
    raise Stop(f'result screen did not close back to {start_screen!r}')


def adventure(card):
    """Main screen -> Adventure -> the card's GO (the GO box ~170 px below the card name)."""
    tap_wait(100, 1460)
    boxes = wait(r'Tower of the Throne', 10)
    if not find(boxes, card):
        swipe(540, 1500, 540, 700); time.sleep(1); boxes = ocr()
    n = find(boxes, card)
    if not n: raise Stop(f'{card!r} not on the Adventure list')
    go = find(boxes, r'^GO', (600, n[1] + 60, 1080, n[1] + 300))
    if not go: raise Stop(f'no GO under {card!r}')
    tap_wait(*go)


def main(fn, *args):
    """Run fn; Stop -> screenshot v_<script>.png, exit 1. Game not in front at the start or at a Stop -> relaunch() and
    run fn again (max MAX_RELAUNCHES)."""
    name = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    acct = os.environ.get('ACCOUNT') or next((a for a in sys.argv[1:2]
                                              if os.path.exists(os.path.join(HERE, '..', 'accounts', a + '.yaml'))), None)
    while True:
        try:
            if not in_game() and not relaunch(acct): raise Stop('game not running, relaunch failed')
            sys.exit(fn(*args) or 0)
        except Stop as e:
            if not in_game() and RELAUNCHES < MAX_RELAUNCHES: print(f'    {e}', flush=True); continue
            try: grab().resize((540, 960)).save(f'v_{name}.png')
            except RuntimeError: pass                     # device gone (instance stopped)
            print(f'{e}; stop (screenshot v_{name}.png)'); sys.exit(1)


def find_img(path, region=(0, 1150, 1080, 1590), im=None):
    """Template match (gray, 1/4 scale) of a png crop inside region -> (x, y, diff): device center of the best spot and
    its mean abs gray diff (0 = identical; Bone Archer card ~<15, other cards ~40+)."""
    import numpy as np
    from PIL import Image
    g = np.asarray((im or grab()).crop(region).convert('L').reduce(4), dtype=np.float32)
    t = np.asarray(Image.open(path).convert('L').reduce(4), dtype=np.float32)
    d = np.abs(np.lib.stride_tricks.sliding_window_view(g, t.shape) - t).mean(axis=(2, 3))
    y, x = np.unravel_index(d.argmin(), d.shape)
    return region[0] + 4 * x + 2 * t.shape[1], region[1] + 4 * y + 2 * t.shape[0], round(float(d.min()), 1)


def one_hero():
    """Battle setup: exactly 1 hero deployed? Idle animation over ~1 s: motion in our back slot (x<140), none in slots
    2-5 (x 180-500). Measured pawn1 3-35 (archer alone): 0-140 ~13k moving px, 180-500 0; enemy 5 heroes span ~500 px.
    ponytail: a moving background in slots 2-5 reads as "more heroes" -> lone_hero() just redoes the lineup (safe)."""
    import numpy as np
    fr = []
    for _ in range(6): fr.append(np.asarray(grab().convert('L'), dtype=float)[700:1010, 0:540]); time.sleep(0.2)
    cols = (np.max([abs(a - fr[0]) for a in fr[1:]], axis=0) > 25).sum(axis=0)
    return cols[:140].sum() > 1000 and cols[180:500].sum() < 300


def lone_hero(tabs=False):
    """Battle setup (Tower, Stage tab 1) -> Bone Archer alone (Nick 2026-11-02: fast daily fights; never set back).
    Recall all, archer filter, find its card by template (an undeployed card scores ~10, others ~50), tap it, filter
    back to all (climb_stage.py reads the all-heroes grid), check our power isn't 0."""
    if tabs: tap_wait(380, 1088)                         # Stage: tab 1
    if one_hero(): return                                 # any 1 hero already set: keep it (Nick 2026-11-04)
    tap_wait(1006, 1082); tap_wait(670, 1644)            # recall all, archer filter
    for _ in range(8):
        x, y, d = find_img(os.path.join(HERE, 'bone_archer.png'))
        if d < 25: break
        swipe(540, 1500, 540, 1300, 800); time.sleep(1)
    else: raise Stop('Bone Archer card not found in the archer grid (deployed on another tab = padlock?)')
    tap_wait(x, y); tap_wait(270, 1644)
    wait(r'[1-9]\d*K', 4, (0, 0, 540, 140))
