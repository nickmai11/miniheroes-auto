#!/usr/bin/env python3
# Crystal Throne Guessing (finals): pick 1st / 2nd / 3rd of the 8 Champion tribes and Save. Free, no gems.
# usage: D=<serial> scripts/ct_guess.py purple peakaboo kitchen   (main screen or CT hub)
# Main-screen Crystal Throne banner -> hub bottom bar Guessing (~840,1820) -> same dialog as the Tribe Clash Guess
# (clash_guess.pick). Mapped on Cmajor 2026-11-30. Ends on the CT hub. exit 1 -> v_ct_guess.png.
import sys
from flow import find, main, ocr, tap_text, tap_wait, wait
from clash_guess import norm, pick, slot_name

HUB_BAR = (700, 1840, 980, 1920)                          # "Guessing" label in the hub's bottom bar


def run(picks):
    boxes = ocr()
    if not find(boxes, r'Please select a tribe'):
        if not find(boxes, r'^Guessing$', HUB_BAR):
            tap_text(r'Crystal Throne', (680, 560, 1080, 680), wait(r'Crystal Throne', 10, (680, 560, 1080, 680)))
            boxes = wait(r'^Guessing$', 10, HUB_BAR)
        g = find(boxes, r'^Guessing$', HUB_BAR)
        tap_wait(g[0], g[1] - 50)
        boxes = wait(r'Please select a tribe', 6)
    have = [slot_name(boxes, r) for r in (1, 2, 3)]
    if all(norm(w) in norm(h) for w, h in zip(picks, have)):   # already saved as asked -> nothing to redo
        tap_wait(972, 222); wait(r'^Guessing$', 8, HUB_BAR); print(f'saved (already): {have}'); return
    pick(boxes, picks, back=(r'^Guessing$', HUB_BAR))

if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit('usage: ct_guess.py <1st> <2nd> <3rd>')
    main(run, sys.argv[1:])
