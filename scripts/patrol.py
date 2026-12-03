#!/usr/bin/env python3
# Patrol: Claim All, then Speed Patrol while the price is Free or <= patrol.max_gem_price (never the 100 one).
# --weekly-100: ONE more at exactly 100 gems - the Sunday weekly pass, Speed Patrol row at 14/15 (Nick 2026-11-29).
# usage: D=<serial> scripts/patrol.py <account> [--claim-only | --weekly-100]     (main screen must be open)
# The Tip shows "(Remaining chances today: N)" and a price button (Free / 50 / 100 …), both read with OCR before
# every tap; N must drop by 1 after each buy. exit 0 = done, 1 = unexpected screen (v_patrol.png).
# UNTESTED (written 2026-10-28 from saved screenshots) — run on one account first, watch it.
import os, re, sys, time
from flow import Stop, find, joined, main, ocr, tap, tap_wait, wait

HERE = os.path.dirname(os.path.abspath(__file__))


def tip():
    """(chances or None, price) from the open Tip; price 0 = Free. The Free Tip has no chances line."""
    boxes = wait(r'Patrol G|Obta|Remaining chances', 8)
    m = re.search(r'Remaining chances today\W*(\d+)', joined(boxes))
    btn = [t for x, y, w, h, t in boxes if 1080 < y + h // 2 < 1250 and 300 < x + w // 2 < 780]
    price = 0 if any(re.search(r'Free', t) for t in btn) else next((int(t) for t in btn if t.strip().isdigit()), None)
    if price is None: raise Stop(f'Tip price unreadable: {joined(boxes)[:200]}')
    return (int(m.group(1)) if m else None), price


def run(account, claim_only=False, weekly100=False):
    cfg = open(os.path.join(HERE, '..', 'accounts', account + '.yaml')).read()
    cap = int(re.search(r'patrol:(?:\n\s+.*)*?\n\s+max_gem_price:\s*(\d+)', cfg).group(1))
    tap_wait(983, 1463)                                   # patrol bag -> Loot dialog
    wait(r'Speed Patrol', 8)
    p = find(ocr(), r'Claim All')                         # Claim All FIRST, then the extra Speed Patrols (Nick, 2026-10-31)
    if not p: raise Stop('Claim All not found')
    tap_wait(*p); time.sleep(2); tap_wait(540, 1880)      # Congratulations (auto-closes) -> dismiss at the very bottom
    bought = []
    if not claim_only:
        for _ in range(3):                                # the dismiss can close the Loot dialog: reopen it. A tap during
            if find(ocr(), r'Speed Patrol'): break          # the closing animation is ignored (6/9 accounts 2026-11-01)
            time.sleep(1); tap_wait(983, 1463); time.sleep(1.5)
        else: wait(r'Speed Patrol', 4)
        tap_wait(337, 1590)
        while len(bought) < 10:
            n, price = tip()
            one100 = weekly100 and price == 100 and 100 not in bought   # one buy at exactly 100, read on screen
            if (price >= 100 or price > cap) and not one100:
                print(f'next Speed Patrol costs {price} gems; not bought'); break
            if n == 0: print('no Speed Patrol chances left'); break
            tap_wait(540, 1164)                           # buy -> Congratulations
            try: wait(r'Congratulations|Tap anywhere', 6)
            except Stop:                                  # buy did nothing: gems below the price (Gambler 25 < 50, 2026-11-28)
                if n is not None and tip()[0] == n: print(f'Speed Patrol {price} gems: tap changed nothing (gems short?); not bought'); break
                raise
            for i in range(4):                            # taps during the loot animation are ignored (5 accounts 2026-10-29)
                tap_wait(*((540, 1700) if i < 2 else (936, 636))); time.sleep(1)   # then its X (7/9 stuck 2026-10-29)
                if not find(ocr(), r'Congratulations|Tap anywhere'): break
            n2, _ = tip()                                 # the Tip reopens with the next price
            if n is not None and n2 != n - 1: raise Stop(f'chances {n} -> {n2} after a Speed Patrol')
            bought.append(price or 'Free'); print(f'Speed Patrol: {price or "Free"}', flush=True)
        tap_wait(936, 638)                                # close the Tip
    print(f'patrol done: speed {bought}, Claim All tapped')


if __name__ == '__main__':
    main(run, sys.argv[1], '--claim-only' in sys.argv, '--weekly-100' in sys.argv)
