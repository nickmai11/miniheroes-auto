#!/usr/bin/env python3
# usage: D=<serial> scripts/grocery.py  (Grocery Daily Specials tab must be open).
# Grocery: claim every top-row chest whose button says Free. Green Free (pass accounts) = instant; the grey "▶ Free"
# ad button (no Play Pass, pawn1 2026-11-08 — Nick: watch the ads) -> popup's green Free -> video ad
# (flow.watch_ad) -> Congratulations popup. Gem-priced buttons are never tapped (not green, no "Free" text).
import subprocess, time, os, sys
from PIL import Image
from flow import find, is_main, ocr, tap, watch_ad
D=os.environ['D']; T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tap.py')
def shot(o='g.png'): subprocess.run([T,'-o',o],env=os.environ); return Image.open(o).convert('RGB')
def green(p): return p[1]>180 and p[0]<150 and p[2]<90
def popup_green_y(p):   # scan popup column for the green Free button
    for y in range(500,820,4):
        if green(p.getpixel((200,y))): return y+12
def dimmed(p): return max(p.getpixel((470,100)))<120   # Grocery's X button under a chest popup: (44,45,49); bare, or under a toast: (225,230,247) - 12 accounts' p.png / g.png 2026-11-26
def chests():   # (Sold Out, still Free) on the top row = the step's proof (Kong 2026-11-09: 3 chests left, OK "done")
    b=ocr(shot()); n=lambda pat: sum(bool(find(b, pat, (x-55,405,x+55,470))) for x in (82,207,332,457))
    return n(r'Sold Out'), n(r'Free$')
def ensure():   # the close tap after a popup-less chest tap shuts Grocery itself (Tiger/Cmajor/Chien Than 2026-11-10: 0/4 read on main)
    if find(ocr(), r'Daily Specials'): return
    if not is_main():   # not the bare main screen: no blind taps — they opened a 2000-gem tile's Purchase dialog with Grocery still open (bishop1 2026-11-13)
        print('no "Daily Specials" read and not the main screen; stop',flush=True); sys.exit(1)
    print('grocery closed; reopening',flush=True)
    for xy in ('994,1625','900,1230'): subprocess.run([T,xy,'-o','g.png'],env=os.environ); time.sleep(1)
    for _ in range(10):
        if find(ocr(), r'Daily Specials'): return
        time.sleep(1)
    print('could not reopen Grocery',flush=True); sys.exit(1)
ad_fail=0
for rnd in range(3):
    ensure()   # a pass can end with a chest still Free (popup read mid-animation) -> another pass
    idle=0
    while idle<8:   # ~12 s of no Free button (cooldowns are 5–8 s) = done
        im=shot(); got=False; boxes=None
        for x in (82,207,332,457):
            ad=False
            if not green(im.getpixel((x,436))):
                boxes = boxes or ocr(im)                   # 540-wide coords; "Free" text on a non-green button = ad chance
                if not find(boxes, r'Free$', (x-55,405,x+55,470)): continue   # OCR gives '} Free' (the ▶ icon) on chest 3 (pawn1 2026-11-08)
                ad=True
            subprocess.run([T,f'{x*2},893','-o','p.png'],env=os.environ); p=Image.open('p.png').convert('RGB'); y=popup_green_y(p)
            if not y and not dimmed(p): time.sleep(0.8); p=shot('p.png'); y=popup_green_y(p)   # popup still sliding in?
            # no popup at all = the chest just sold out (toast "Insufficient remaining count"): nothing to close - the close
            # tap (540,1850) is outside Grocery and shut it -> "grocery closed; reopening" (5 accounts 2026-11-26, Nick: no close + reopen)
            if not y and not dimmed(p): print('no popup (chest sold out); nothing to close',x,flush=True); break
            if not y: print('popup has no green Free; closing',x,flush=True); subprocess.run([T,'540,1850','-o','g.png'],env=os.environ); break
            if not ad:
                subprocess.run([T,f'540,{y*2}','540,1850','-o','g.png'],env=os.environ); print('claimed',x,flush=True); got=True; break
            tap(540,y*2)
            if not watch_ad(): print('ad did not close; stop',flush=True); sys.exit(1)
            for _ in range(4):                              # reward popup can lag the ad's close by a second or two
                time.sleep(1.5); b=ocr()
                if find(b, r'Tap anywhere to close|Congratulations'): break
            if find(b, r'Tap anywhere to close|Congratulations'):
                tap(540,1850); print('claimed (ad)',x,flush=True); got=True; ad_fail=0
            else:
                ad_fail+=1; print('ad closed but no reward popup',x,flush=True); tap(540,1850)   # chest popup still up -> close
                if ad_fail>=2: print('2 ads without reward; stop',flush=True); sys.exit(1)
            break
        if got: idle=0
        elif find(ocr(im), r'Tap anywhere to close'):   # reward popup that came up after the dismiss tap dims every Free
            tap(540,1850); time.sleep(1)                 # button -> looked idle, quit with 8 chests left (Knight II 2026-11-01)
        else: idle+=1; time.sleep(1.5)
    ensure(); sold,free=chests()
    if sold==4: break                                 # proof = 4 Sold Out labels, not "no Free seen" (Tiger 11-09 read 0/0)
    print(f'pass {rnd+1}: {sold}/4 Sold Out, {free} still Free',flush=True)
print(f'done; chests {sold}/4 Sold Out' + (f', {free} still Free' if free else ''))
if sold<4: sys.exit(1)
