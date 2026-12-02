"""flow.watch_ad on a fake clock: no close tap before 60 s, nor while a countdown shows / until it is gone 6 s; a spot whose
tap opened the store is never tapped again; find_x on a drawn X (Nick 2026-12-02)."""
import os; os.environ.setdefault('D', 'fake')
import flow

def run(countdown_until, closes_after=1):
    t, taps = [0.0], []
    box = lambda s: [(500, 100, 100, 40, s)]
    flow.time = type('T', (), {'time': staticmethod(lambda: t[0]), 'sleep': staticmethod(lambda s: t.__setitem__(0, t[0] + s))})
    flow.in_game = lambda: False
    flow.focus = lambda: 'AppActivity' if len(taps) >= closes_after else f'mCurrentFocus=u0 {flow.PKGS[0]}/AdActivity'
    flow.ocr = lambda *a, **k: box(f'{int(countdown_until - t[0])}s left to be rewarded') if t[0] < countdown_until else []
    flow.grab = lambda: None
    flow.tap = lambda *a: taps.append(t[0])
    flow.subprocess = type('S', (), {'run': staticmethod(lambda cmd, **k: taps.append(t[0]))})
    assert flow.watch_ad(log=lambda *_: None)
    return taps[0]

assert 60 <= run(15) < 66, run(15)     # countdown over early: still 60 s
assert 84 <= run(80) < 92, run(80)     # long countdown: 6 s after it was last seen

# the X at (1005, 124) opens the store: one tap there, then Back / other spots only
t, taps, store = [0.0], [], [False]
flow.grab, flow.find_x = (lambda: 'im'), (lambda im: (1005, 124)) if (real := flow.find_x) else None
flow.focus = lambda: 'mCurrentFocus=u0 com.android.vending/x' if store[0] else f'mCurrentFocus=u0 {flow.PKGS[0]}/AdActivity'
def tap(*p): taps.append(p); store[0] = p == (1005, 124)
def run_cmd(cmd, **k): store[0] = False
flow.tap, flow.subprocess = tap, type('S', (), {'run': staticmethod(run_cmd)})
flow.time = type('T', (), {'time': staticmethod(lambda: t[0]), 'sleep': staticmethod(lambda s: t.__setitem__(0, t[0] + s))})
flow.ocr = lambda *a, **k: []
assert not flow.watch_ad(log=lambda *_: None)
assert taps.count((1005, 124)) == 1 and (1004, 124) not in taps, taps

from PIL import Image, ImageDraw
for at, bg in (((1015, 65), (250, 240, 130)), ((1005, 124), (165, 60, 40)), ((60, 60), (0, 0, 0))):
    im = Image.new('RGB', (1080, 1920), bg); d = ImageDraw.Draw(im); x, y = at
    for k in (1, -1): d.line((x - 18, y - 18 * k, x + 18, y + 18 * k), fill=(255, 255, 255), width=6)
    got = real(im); assert got and abs(got[0] - x) < 8 and abs(got[1] - y) < 8, (at, got)
assert real(Image.new('RGB', (1080, 1920), (30, 30, 30))) is None
print('ok')
