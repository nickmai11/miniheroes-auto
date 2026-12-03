#!/usr/bin/env python3
"""Crystal Throne navigator (Nick 2026-11-29: accounts hung on the full map, wandered to Poseidon's Ruins - fix any
account that misbehaves). Reads the screen, names it, takes the one step that fits, re-reads; never a blind tap.
usage: D=<serial> scripts/ct_nav.py [--center]   -> prints the path, exit 0 = on the battlefield (clean),
2 = defeated (ct_revive.sh's), 3 = match ended (hub without Enter), 1 = gave up (screen saved to /tmp/ctnav_<port>.png).
--center: also leave + re-enter CT so the view is centred on the account (+2.5 s camera settle)."""
import re, subprocess, sys, time

# screen -> regexes that must all match the joined OCR text; first hit wins (order matters)
SCREENS = [
    ('revive', [r'Severely injured']),
    ('result', [r'Tap anywhere to close']),
    ('ranking', [r'Click Anywhere to Close']),
    ('fullmap', [r'Watchtower', r'Fortress', r'Stronghold']),
    ('node', [r'Base Points|March Time']),
    ('queue', [r'Attack Queue', r'Defense Queue']),
    ('ended', [r'Match Ended']),
    ('hub', [r'Participat|Battle ends in|Start in', r'(^|\| )Enter( \||$)']),
    ('defeated', [r'Defeated', r'(^|\| )Revive( \||$)']),
    ('battlefield', [r'Battle Report', r'Contribution']),
    ('tribe', [r'Canyon Clash|Poseidon.s Ruins|Tribe Shop']),
    ('event', [r'Sweep|Plunder|Members: ?\d|Twilight Coast']),
    ('main', [r'Adventure', r'Recruit|Play Pass']),
]


def busy():
    """Mark this account as being driven (ct_keep.sh leaves it alone for 15 s)."""
    import os
    open(f'/tmp/ct_busy_{os.environ["D"].split(":")[-1]}', 'w').close()


def classify(text):
    for name, pats in SCREENS:
        if all(re.search(p, text) for p in pats): return name
    return 'unknown'


def main():
    from flow import D, find, joined, ocr, swipe, tap
    from tap import tap as tap_wait
    center = '--center' in sys.argv
    back = lambda: subprocess.run(['adb', '-s', D, 'shell', 'input', 'keyevent', '4'])
    path, unknown, entered = [], 0, False
    for _ in range(14):
        busy(); b = ocr(); t = joined(b); s = classify(t); path.append(s)
        if s == 'battlefield':
            if center and not entered: tap_wait(92, 1810); time.sleep(1); continue   # -> hub, then Enter below
            if entered: time.sleep(2.5)                                            # camera settles after Enter
            print('OK', ' > '.join(path)); return 0
        if s == 'defeated' and center and not entered: tap_wait(92, 1810); time.sleep(1); continue   # Nick: re-enter, wait there
        if s in ('revive', 'defeated'): print('DEFEATED', ' > '.join(path)); return 2
        if s == 'ended': print('ENDED', ' > '.join(path)); return 3
        unknown = unknown + 1 if s == 'unknown' else 0
        if s == 'result': tap(540, 1500)
        elif s == 'ranking': tap(540, 1700)
        elif s == 'fullmap': tap_wait(92, 1810)
        elif s == 'node': tap(540, 420)                                            # above the popup
        elif s == 'queue': tap(976, 220)                                           # its X
        elif s == 'hub': tap_wait(*find(b, r'^Enter$')); entered = True; time.sleep(1.5)
        elif s == 'tribe':                                                         # the CT card: by its title, scroll slowly to it
            p = find(b, r'^Crystal Throne$')
            if p: tap_wait(p[0], p[1] + 120)
            else: swipe(540, 1500, 540, 800, 1500)
        elif s == 'main': tap_wait(448, 1780)                                      # Tribe
        elif s in ('event', 'unknown'):
            if s == 'unknown' and unknown == 1: time.sleep(1.5); continue         # loading / animation: look again first
            back()                                                                 # Poseidon & co, chat, anything else
        time.sleep(0.8)
    subprocess.run(['adb', '-s', D, 'exec-out', 'screencap', '-p'], stdout=open(f'/tmp/ctnav_{D.split(":")[-1]}.png', 'wb'))
    print('FAIL', ' > '.join(path)); return 1


if __name__ == '__main__':
    # screen texts read live in the 2026-11-29 finals
    assert classify('Severely injured | You defeated 3 players | Times:6/6 | Times:3/5 | Free Revive') == 'revive'
    assert classify('Watchtower | Main Base | Fortress | Stronghold | S201 Peakaboo') == 'fullmap'
    assert classify('S201 Peakaboo | Capturing | March | Station | Zangarmarsh | Base Points: 30 | March Time: 00:10 | Attack Queue | Defense Queue') == 'node'
    assert classify('Sholazar Basin | TXC | Stay | Attack Queue | Defense Queue | Battle Queue') == 'queue'
    assert classify('Crystal Throne | Participating Regions:1 Region ~ 256 Region | Battle ends in: 00:06:05 | Enter | Rewards | Ranking') == 'hub'
    assert classify('Tribe | Personal | [S150]PurpleGang | Points | Click Anywhere to Close') == 'ranking'
    assert classify('Pawn I | End Countdown | Zangarmarsh | Staying | Main Base 6 | Lineup | Battle Report | Contribution | Guide') == 'battlefield'
    assert classify('Bishop I | Defeated | End Countdown | Revive | Lineup | Battle Report Contribution') == 'defeated'
    assert classify('EVIL legion | Server: 349 | Members: 21 | Twilight Coast | Sweep') == 'event'
    assert classify('Shop | Play Pass | Storm Battlefield | Crystal Throne | Match | Adventure | Recruit | Hero | Tribe') == 'main'
    assert classify('Crystal Throne | Participating Regions:1 Region ~ 256 Region | Participation Requirements | Match Ended: 08:15:36') == 'ended'
    if sys.argv[1:] == ['--check']: print('ok'); sys.exit()
    sys.exit(main())
