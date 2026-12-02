"""flow.watch_ad on a fake clock (Nick 2026-12-02): the only tap is a seen X, from the network's wait on, never with a
countdown up; after a tap look again; a spot that opened the store is not tapped again; no X -> one Back at 90 s, give up
at 120 s. find_x on the real screens in scripts/ads (x_<X>_<Y>_* = its X, none_* = no X)."""
import glob, os
os.environ.setdefault('D', 'fake')
import flow
from PIL import Image
real_find_x = flow.find_x


def run(net, x_at=lambda t: (1015, 65), countdown_until=0, closes_after=1, opens_store=lambda p: False):
    """-> (result, [(time, spot)] taps, [times of Back])"""
    t, taps, backs, store = [1000.0], [], [], [False]
    T0 = t[0]
    flow.time = type('T', (), {'time': staticmethod(lambda: t[0]), 'strftime': staticmethod(lambda f: 'x'),
                               'sleep': staticmethod(lambda s: t.__setitem__(0, t[0] + s))})
    flow.in_game = lambda: False
    flow.focus = lambda: ('u0 com.android.vending/x' if store[0] else 'AppActivity' if len(taps) >= closes_after
                          else f'u0 {flow.PKGS[0]}/{net}')
    flow.grab = lambda: Image.new('RGB', (4, 4))
    flow.ocr = lambda *a, **k: [(500, 100, 99, 40, 'Reward in 9 seconds')] if t[0] - T0 < countdown_until else []
    flow.find_x = lambda im: x_at(t[0] - T0)
    flow.AD_LOG = '/tmp/mh_test_ads'

    def tap(*p): taps.append((t[0] - T0, p)); store[0] = opens_store(p)
    flow.tap = tap

    def cmd(c, **k):
        if c[-1] == '4': backs.append(t[0] - T0)
        store[0] = False
        return type('R', (), {'stdout': ''})
    flow.subprocess = type('S', (), {'run': staticmethod(cmd)})
    return flow.watch_ad(log=lambda *_: None), taps, backs


for net, lo in (('AdActivity', 0), ('AppLovinFullscreenActivity', 20), ('VungleActivity', 30), ('MBRewardVideoActivity', 30), ('SomeOther', 60)):
    ok, taps, backs = run(net)
    assert ok and len(taps) == 1 and lo <= taps[0][0] < lo + 8 and not backs, (net, taps, backs)
ok, taps, _ = run('AdActivity', countdown_until=40)
assert ok and 40 <= taps[0][0] < 48, taps                                # never while a countdown is up (3 s after its last sighting)
ok, taps, backs = run('VungleActivity', closes_after=3)                  # video, end card, download page: 3 taps, no Back
assert ok and len(taps) == 3 and not backs, (taps, backs)
ok, taps, backs = run('VungleActivity', x_at=lambda t: (1015, 65) if t < 31 or t > 45 else None, closes_after=2)
assert ok and not backs and len(taps) == 2 and taps[0][0] < 31 and taps[1][0] > 45, (taps, backs)   # no X on the next page yet -> wait, no Back
ok, taps, backs = run('AppLovinFullscreenActivity', x_at=lambda t: None, closes_after=1)
assert not ok and not taps and len(backs) == 1 and backs[0] >= 90, (taps, backs)
ok, taps, backs = run('AppLovinFullscreenActivity', closes_after=9, opens_store=lambda p: True)
assert not ok and len(taps) == 1, taps                                   # opened the store: that spot never again
ok, taps, _ = run('VungleActivity', closes_after=99)
assert not ok and len(taps) == 5, taps                                   # a spot that changes nothing: 5 taps, then left alone

seen = 0
for f in sorted(glob.glob(os.path.join(flow.HERE, 'ads', '*.png'))):
    n = os.path.basename(f)[:-4].split('_'); full = Image.new('RGB', (1080, 1920)); full.paste(Image.open(f).convert('RGB'), (0, 0))
    got = real_find_x(full); seen += 1
    if n[0] == 'none': assert got is None, (f, got)
    else: assert got and abs(got[0] - int(n[1])) < 12 and abs(got[1] - int(n[2])) < 12, (f, got)
assert seen >= 14, seen
print(f'ok ({seen} screens)')
