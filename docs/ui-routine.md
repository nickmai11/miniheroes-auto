# UI routines

All coordinates are in the **MuMu Android Device** game window's full-resolution frame
(704×1289), as used by `computer_app_click` on that window (ADB uses device coords — see below). Instance window ids change after
every restart — get a fresh one with `computer_app_list_windows`.

**Read only what you need:** `scripts/doc.sh <section> ...` prints the core sections (Speed, ADB, General gotchas)
plus the named ones, e.g. `scripts/doc.sh Arena Fishing "Divine Weapon"` (case-insensitive heading prefix match).
Each mission's gotchas live in its own section — add new findings there, never as a dated log at the end.

## Daily run order (Nick, 2026-10-26)

**Order = `ORDER` in `scripts/daily.py`** (reviewed with Nick 2026-10-31) — the list below follows it, each item named by
its runner step; change the order there, then here and in `docs/dod.md` (its Done lines).

- `pet_arena` — **Pet Arena**, **Mon/Tue/Wed only** (game days): join + Auto Deploy (see "Pet Arena"); first thing (Nick, 2026-11-02).
- `fishing` — orders to threshold, Benefit (only if red dot), start Auto — first, so Auto runs during the rest.
  Don't collect order rewards here.
- `arena` — Ranking Rewards gift boxes, then use all tickets.
- `patrol` — **Claim All first**, then Speed Patrol until the price is 100 gems (don't buy that one).
- `arena2` — Arena again: patrol loot refills the tickets.
- `storm` — **Storm Battlefield** (see "Storm Battlefield", incl. its closed hours), then its rank rewards.
- `shop` — Shop freebies.
- `play_pass` — Play Pass claims.
- `trials` → `tower` → `sanctuary` → `gate` → `ruins` → `beast` — **Adventure**, top to bottom: Land of Trials → Tower of the
  Throne → Secret Sanctuary → Gate of Darkness → Ancient Ruins (`scripts/ruins.py`, in the dailies and the catch-up since
  2026-11-26, Nick) → Beast Realm. The Adventure panel is opened once per mode: every mode's back arrow lands on the
  main screen, never on the panel (checked on Cmajor 2026-11-26: Tower, Trials, Gate, Beast, Ruins).
- `arena3` — Arena again, then the weekly win chests.
- `recruit` — free summons.
- `hero` — Hero upgrade (after the potion-giving steps above).
- `tribe` — sign-in, Trial, chat Request + Assist, then **Canyon Clash** straight from the chat (its **Lobby** button →
  Tribe screen → Canyon card, no trip to main — Nick 2026-11-26) (empty spot + Points Reward; closed hours: see
  "Canyon Clash"). Poseidon's Ruins has its own skill; Crystal Throne: rules in `docs/crystal-throne.md`, matches not automated.
- `divine` — Divine Weapon: Excelsior Veins, Forge, then Benefit (its milestones count the forging just done — Nick, 2026-11-04).
- `stage` — Stage run ×3 (skull bubble).
- `patrol_claim` — Patrol: Claim All only.
- `rune` — Rune synthesis.
- `grocery` — free chests, then the account's `grocery_buy` tiles (if any), in one visit: straight to the shop tabs, no close + reopen (Nick, 2026-11-12).
- `events` — see "Events (red dots)".
- `treasury` — **King's Treasury** (`scripts/treasury.py`): spend the Treasury Keys the events step just claimed (Nick, 2026-11-10).
  In a run that has both steps, `events` flips them in its own hub visit and `treasury` only reports the result (no
  hub close + reopen; no Golden Woods tab = `SKIP` without opening the hub — Nick 2026-11-26).
- `tribe_clash_packs` — Tribe Clash free **Value Pack** (banner → Pack `(980,1610)` → yellow Claim, 20 gems, Limited 1 → Sold Out;
  never the $ packs; Nick, 2026-11-07).
- `floating_realm_packs` — the account's `floating_realm_packs` (CLAUDE.md "Hard rules").
- `fishing_rewards` — the only place order rewards are collected (see Fishing step 7).
- `daily_mission` — **Daily Mission**, the last mission (Nick, 2026-10-29); any new mission step goes before it. A rerun of
  earlier steps (`daily.py <acct> <step>...`) should include `daily_mission` so their progress gets claimed.
- `weekly` — **Sundays only**: the weekly-missions pass (Nick 2026-11-08; see "Weekly Missions (Sunday pass)").
- `play_pass2` — Play Pass again, after the missions, only if the Play Pass icon has a red dot (≈`(156,443)`): the run's activity
  unlocks new claims (Nick, 2026-11-03). Same in the catch-up.
- `pet_count` — Mon–Wed (Nick, 2026-11-18): read-only Achievement count → `pet deployments N (yesterday Y, +K today)`, the
  checklist's progress (`deployments N/Y+40`). Auto Deploy is still running: short is normal here, no restart, no MANUAL.

Not in the dailies: `pet_check` (Mon–Wed) — **catch-up only** since 2026-11-04 (Nick: Auto Deploy is still running at the
dailies' end) — Pet Arena → Achievement "Cumulative pet deployments completed: N" must be **+40 since yesterday** (= all 40
free attempts used; Mon: 40, Tue: 80, Wed: 120 when no day was missed). Short → Auto Deploy (re)started + MANUAL, the
catch-up re-checks. While the Achievement is open it also claims every yellow Claim (milestones reached after the
`events` step; Nick, 2026-11-03).

A "Match attempts full" popup can interrupt any step: **Confirm** (opens the Arena), spend every ticket (`arena.py`),
back to main, then redo the interrupted step — `flow.tickets_full()` + the runner do this (Nick, 2026-10-31).

Focus on the steps, not on resources: don't track gem/resource balances (they change all the time).
The only money check is reading the price on screen before any paid tap and respecting the config caps.

**Multiple accounts at once:** one worker (subagent) per MuMu instance, each with its own ADB serial and
its own scratch dir for screenshots; workers don't edit the repo — they report, and the coordinator
updates the docs. Set each instance to 1080×1920 first (see "Starting the game").

## Speed: `scripts/tap.py`

**Whole run: `D=<serial> scripts/daily.py <account> [step ...]`** — runs the Daily run order end to end from the
main screen, one OK/SKIP/FAIL/MANUAL line per step, ending with `LEFT FOR HELPER: …` (see the dailies skill).
Steps: pet_arena (Mon–Wed) fishing arena patrol arena2 storm shop play_pass trials tower sanctuary gate ruins beast arena3 recruit hero tribe divine
stage patrol_claim rune grocery friends events treasury tribe_clash_packs fishing_rewards daily_mission play_pass2 pet_count (Mon–Wed) (`pet_check` = catch-up only).
**Run overview: `scripts/summary.sh <run dir>`** — per account OK/SKIP counts, FAIL/MANUAL/paid lines, LEFT FOR HELPER (one call instead of grepping logs).

Use `D=<adb serial> scripts/tap.py x,y [x,y ...] [-o out.png] [-w 270|540]` for every tap (device coords):
it waits only until the screen changes and settles (~1 s per tap, max 4 s) instead of a fixed sleep,
and saves a screenshot `-w` px wide (default 540: coords ×2 for device; 270: ×4). No args = screenshot only (~0.4 s).

- `-w 270` for navigation, `-w 540` to read small text or place taps on small/bottom-row icons (270 math misses there).
- Chain known taps of a flow in one call; screenshot-check only at decision points (prices, counters,
  unexpected popups). Always check the current screen before the first tap of a flow.
- Taps with no visible effect return after ~1.5 s (`NO_CHANGE`), not the full `MAX_WAIT` — but they can still
  register late (Knight I: Level Up tapped twice = +2 levels). Re-screenshot after ~1.5 s before retrying a tap that "did nothing".
- Waiting for something (battle end, button back): `scripts/tap.py [taps] --until x,y,r,g,b[,tol] --timeout s`
  polls every ~0.3 s and returns the moment that device pixel matches — no fixed sleeps, no 10–15 s polls.
- **Wait on the next screen's text: `--until-text REGEX`** (OCR, default timeout 10 s; 2026-10-29). It prints the
  screen's text, which is often enough to decide without reading the png. Every navigation tap gets an `--until`
  or `--until-text`; a bare screenshot only at a real decision. Known hops (texts the runner itself waits on):

  - back `92,1810` (full screens) → main: `--until 92,1788,0,158,230`
  - Adventure is a side panel: close ✕ `944,1800` → main (`92,1810` there is the Beast Realm card)
  - main → Adventure `100,1460`: `--until-text 'Tower of the Throne'`
  - Adventure → Sanctuary GO `787,962`: `--until-text 'Sweep|Recovery'`
  - main → Match/Arena `100,1280`: `--until-text 'Ranking|^Lineup$'`
  - main → Tribe `448,1780` → Canyon `540,1090`: `--until-text 'Attempts'`
  - main → Fishing `624,1780`: `--until-text 'Order Info'`
  - main → event hub `896,340`: `--until-text 'Match|Weekly'`
  - main → ☰ `994,1625` → Grocery `900,1230`: `--until-text 'Daily Specials'`
  - main → ☰ `994,1625` → Backpack `900,1775`: `--until-text 'Backpack'`
  - reward / claim tap: `--until-text 'Tap anywhere|Congratulations'`
  - battle Start: `--until-text 'Victory|Defeat|Tap anywhere' --timeout 180`

- Storm matches: `D=<serial> scripts/storm.py` (plays until tickets run out incl. one free-ticket claim, ~0.5 s polling;
  exit 1 = unexpected screen, screenshot and report — don't re-run it in a loop).
  Grocery: `scripts/grocery.py`; Fishing orders: `scripts/fish_orders.py`.
- **Arena: `D=<serial> scripts/arena.py <account>`** from the Arena screen (crashes until tickets 0, closes the dialog);
  **Land of Trials: `D=<serial> scripts/trials.py <account>`** from the Land of Trials list (all dungeons, free then paid
  within the cap). Both read the screen with OCR (`scripts/ocr`, macOS Vision) and print one line per
  action; exit 1 = unexpected screen → read `v_arena.png` / `v_trials.png` and finish that mission by hand.
  Use them instead of the manual steps below (Nick, 2026-10-28: Arena ~117 + Trials ~75 helper turns/account).
- Same pattern, all from the **main screen** (`scripts/flow.py` = shared OCR helpers): `patrol.py <account> [--claim-only]`,
  `hero.py <account>`, `tribe.py` (sign-in, Trial if red dot, Request + Assist; ends on Tribe chat),
  `adventure.py <account> tower|beast` (ends on the mode screen). Exit 1 → `v_<script>.png`, do it by hand.

## ADB alternative (no computer use)

Works without computer-use tools. Device frame is **1080×1920**; the rest of this doc uses
window coords (704×1289) only for Land of Trials — with ADB use the device coords below (verified 2026-10-26).
**Every coord in the docs and scripts is 1080×1920, whatever the instance's display** (Nick, 2026-11-25: instances run the
lowest Phone setting, 900×1600 / 300 DPI): `tap.py` upscales each screenshot to 1080×1920 and scales taps and swipes down
(`grab()` / `dev()`, the only two places that know). So tap and swipe **only through `tap.py`** (`x,y` = tap,
`x0,y0,x1,y1[,ms]` = swipe / held drag) or `flow.tap` / `flow.swipe` — a raw `adb shell input …` or `screencap` is in the
instance's own pixels and misses on a 900×1600 one. Get the instance's current ADB port from
`"/Applications/MuMuPlayer Pro.app/Contents/MacOS/mumu-cli" info all` (ports change).

```
adb connect 127.0.0.1:<port>
adb -s $D exec-out screencap -p > s.png   # read it before every tap
adb -s $D shell input tap X Y
```

Device coords (Land of Trials): safe dismiss `(540,120)`; sweep dialog ✕ `(972,572)`;
Sweep `(540,1372)`; Tip Confirm `(540,1162)`. List scrolled to bottom (swipe `540,1600→540,400`):
GO Battlefield `(870,630)`, Forest `(870,1016)`, Temple `(870,1402)`, Gem Mine `(870,1786)`.
List at top (swipe `540,500→540,1500`): GO Abandoned Mine `(870,540)`, Ancient Battlefield `(870,925)`,
Forest `(870,1310)`, Temple `(870,1696)`.

## General gotchas

- **Scroll lists slowly, never fling** (Nick, 2026-11-03: "you keep swiping past the packs"). The game's lists keep
  gliding after a swipe (a 680 px swipe moved ~1300 px) and OCR of a moving list puts taps at stale spots. Use a
  held drag (`drag()` in daily.py: DOWN, MOVE, pause, UP — moves ~60 px less than asked), then wait for it to settle.

- **The game UI is English on every account** (Nick, 2026-10-28). The scripts match English button text.
- **Screenshot coords ≠ device coords** — scale both axes (×2 from 540 wide, ×4 from 270). Workers keep
  mis-tapping by passing screenshot coords directly; a y-only miscalc makes taps miss silently.
- **Taps during animations are ignored.** Popups slide in; after opening one, take a screenshot,
  then tap. Confirm the result with a screenshot or a `--until` pixel check — never chain taps blindly.
- **Safe dismiss tap:** `(540,120)` device (window `(352,140)`) — the title area; does nothing if no popup is open.
  On Grocery / Patrol / Fishing reward popups use `(540,1880)` (very bottom) instead — `(540,120)` can close the screen.
- **Back arrow `(92,1810)` sits on top of the main screen's Recruit button.** A back tap that lands after the
  screen changed opens Recruit — screenshot after every back tap; on Recruit just tap back again (never Recruit 1/10).
- **On-screen counters are the truth**, not red dots or the plan: Tower / Sanctuary had no red dot but weren't done
  (Cmajor); some modes were already done earlier that day (Knight I). Always open and read the counter.
- **Accounts without a Play Pass get video ads where others get Free — watch them (Nick, 2026-11-08: "you have to watch
  ads for such accounts"; pawn1's pass ran out 2026-11-08, `play_pass2` logs `monthly card track locked`).** Looks:
  Common Recruitment = "Purchase Play Pass to skip ad >>" + a green **▶ Recruit 1** button (no "Free" text); Grocery
  chests 2–4 = a grey **▶ Free** button (same grey as Sold Out — the button colour checks don't see it, only the text);
  the chest popup's own **Free** is still green; Storm free tickets = **Claim** + camera icon. `flow.watch_ad()` after the
  tap: ad = another activity in front (Mintegral `MBRewardVideoActivity`, AdMob `AdActivity`, `VungleActivity`) →
  **the only tap is an X seen on screen** (`find_x()`, top corners; Nick, 2026-12-02: fast and precise): from the network's earliest
  safe time on (`AD_WAIT`: AdMob at once, AppLovin 20 s, Vungle + Mintegral 30 s, others 60 s — 694 logged ads) and 3 s after
  the last countdown seen; then look again (video → end card → download page each have an X). No X → keep looking, one Back
  at 90 s, give up at 120 s (screen saved in `logs/ads`; a labelled one goes to `scripts/ads`, `test_watch_ad.py`). A tap
  that opened Google Play / another app marks that spot wrong for this ad. A close-confirm dialog ("Confirm to close? You
  will not be rewarded" / Close it) → **never confirm** (Nick, 2026-11-30): resume, wait 15 s, try again. The game's reward popup proves the claim.
  Scripted: Storm (`storm.py`), Common Recruitment and Grocery chests (2026-11-08); Wish Festival Gift Free Pack still
  unmapped on a no-pass account → skip and report.
- Unmapped, leave alone: main-screen "Mars's Gift". (Ancient Ruins: own section, runner step `ruins`.)
- A `swipe` once failed with `INJECT_EVENTS permission` and the game was back on the main screen — screenshot and re-navigate.

## Starting the game

**Scripted (preferred):** `scripts/boot.sh <mumu index>...` — does all of the below via ADB in parallel and prints
the serials. Measured 2026-10-27: Start button is up <1 s after launch, main screen ~5 s after Start (no 40 s waits).
Main-screen check pixel: Recruit icon `(92,1788)` ≈ `(0,158,230)`; Start button `(440,1508)` ≈ `(255,182,16)`.

1. In **MuMuPlayer**, press ▶ on the instance row (if not running). Wait for the Android home
   screen.
2. Tap the **Mini Heroes** icon `(352, 190)`. Loading screen → tap **Start** `(352, 1022)` (device `(540,1508)`, as `boot.sh`).
3. Event popups may appear on the main screen — close with their ✕, then screenshot to confirm the main screen
   (Adventure button bottom-left). Seen: Pet Arena ✕ window `(524,520)`; event banner ✕ `(806,742)`;
   "Stargems Running Out!" / promo → **Cancel** `(337,1281)`; 2nd Anniversary promo ✕ ≈ `(988–1006, 322–348)`.
   **"Do not remind me today"** checkbox under a popup (e.g. 2nd Anniversary, ≈ device `(390,1675)`) → tick it
   first (green ✓), then close with ✕ (Nick, 2026-10-28). Never GO.

- Instances with a 600×1080 display: `adb shell wm size 1080x1920 && adb shell wm density 480`, restart the
  game → all device coords here apply. Undo with `wm size reset` / `wm density reset`.
- The first tap on the main screen right after loading is often ignored — retry once, then screenshot (a late
  second tap can open a ranking profile; close by tapping outside, e.g. `(900,1500)`).
- Crash / Android home → `scripts/boot.sh <mumu index>` (the only relaunch; CLAUDE.md).

## Land of Trials

**Run `scripts/trials.py <account>` from the list screen** (see Speed); the steps below are for its exit-1 fallback.

Config = the top gem price per dungeon (Nick, 2026-11-11; was a sweep count): the 2 free sweeps, then buy while the
next price is ≤ it — 0 = free only, 80 = 3 sweeps, 160 = 4, 240 = 5. Then move to the next — no separate per-sweep cap (Nick 2026-11-12: removed, it
blocked Kong's 240). **Read the next price on the Sweep button itself** (gem icon + 80/160/240) before
tapping: it tells both the price and how many were already bought today (80 = 0, 160 = 1, 240 = 2). Needing to tap
Sweep and see the Tip to learn the price or the limit = something is wrong (Nick, 2026-11-03). The Tip is only the
Confirm of a purchase you already decided; its price must equal the button's.

Path: main screen → **Adventure** `(66, 984)` → **Land of Trials** card, `GO` `(516, 306)`.

Screen header: "Free attempts refresh in: HH:MM:SS" (daily reset).

Dungeon list (scroll position = top; scroll by dragging `(352,1100)→(352,300)` to reveal Gem Mine):

| Dungeon             | `GO` tap (top of list) | `GO` tap (scrolled to bottom) |
| ------------------- | ---------------------- | ----------------------------- |
| Abandoned Mine      | `(568, 390)`           | –                             |
| Ancient Battlefield | `(570, 640)`           | `(570, 448)`                  |
| Mysterious Forest   | `(570, 892)`           | `(570, 698)`                  |
| Moonlight Temple    | `(570, 1142)`          | `(570, 950)`                  |
| Gem Mine            | –                      | `(570, 1200)`                 |

The card shows `Attempts: N` (free left) or `Remaining purchases: N` (free exhausted).

### Sweep dialog

- Shows Difficulty (keep as-is — highest unlocked, currently 35 on Cmajor), Stage Reward,
  and one of:
  - **"Challenge Attempts: N"** + plain yellow **Sweep** button → free sweep.
  - **"Remaining Purchase Attempts: N"** + **Sweep** button with a gem icon and price
    → **paid** sweep. Price escalates per dungeon per day: 80, 160, 240, 320, 400 (one purchase each, 5 at most,
    the same in all 5 dungeons — APK table `famUnlocks`, 2026-11-25; 80–240 seen live).
  - Tapping a paid **Sweep** opens a _Tip_ popup "Spend N diamonds to purchase 1 challenge
    attempt?" → **Confirm** (window coords unverified, ≈ `(352, 790)`; device `(540,1162)`)
    only _buys_ the attempt; the dialog then shows "Challenge Attempts: 1" and you tap
    **Sweep** again to actually sweep.
  - Gem Mine's reward popup animates for a few seconds; wait before dismissing.
- **Sweep** button: `(352, 932)` once the dialog has settled.
- Close dialog ✕: `(632, 408)` (device `(970,570)`, may need a second tap).

Gotchas:

- Each free sweep = two taps (Sweep, then dismiss _Congratulations_); a paid one = four (Sweep → Confirm → Sweep → dismiss).
  The reward popup auto-closes after ~3 s — a dismiss tap after that hits the list behind (opened the next dungeon once),
  and `(540,120)` can close the whole dialog. Sweep → wait 7–8 s → dismiss once at `(540,700)` (device).
- Wait ~1.5 s after the dialog opens / after buying, or the Sweep tap is lost.
- After a paid Confirm the screenshot can look stale although the purchase went through — re-check
  "Challenge Attempts: 1" before tapping again, or you can **double-buy** (Aminor).

### Algorithm per dungeon

```
cap = config price for this dungeon (0 = free only)
open dungeon dialog; screenshot
loop:
    screenshot dialog
    if "Challenge Attempts: N" (N>0): free sweep
    elif "Remaining Purchase Attempts":
        read gem price on the Sweep button; price > cap → next dungeon (no tap)
        tap Sweep → Tip popup (price = the button's) → Confirm → now "Challenge Attempts: 1"
    else: stop, report unexpected state
    tap Sweep (352,932); screenshot → expect Congratulations; dismiss
    screenshot → verify counter decreased (or switched to purchase mode)
close dialog (632,408)
```

Sweeps already done today (e.g. from a previous run) — the on-screen counters are
the source of truth: free used = 2 − remaining free; paid used = 5 − remaining purchases
(Cmajor, 2026-10-26: 2 free, 5 purchasable per dungeon).

## Arena

Renamed from "Match" (Nick, 2026-10-29) — the main-screen icon is still labelled **Match** in game.
**Runner step `arena` claims the Ranking Rewards gift boxes first, then runs `scripts/arena.py <account>` from the Arena screen** (see Speed); step 6's win chests = end of the same `arena` step, same visit (reads the win count, taps reached chests without a green ✓). Steps 1–5 below are arena.py's exit-1 fallback.

Mapped 2026-10-26 on Cmajor via ADB. **Device coords (1080×1920)**; window coords not mapped yet.

Goal: spend every free ticket attacking the **topmost attackable** opponent — Nick, 2026-10-27; Crash, or Challenge only
when the opponent's CP is below ours (Nick, 2026-11-04). **Two modes** (`arena.attack`, Nick 2026-11-20):
`non_tribemate` (default) = skip our tribe; `all` (Knight II, Knight I, bishop1, every day) = tribemates too. Either way never
Nick's own accounts (`accounts/own_accounts.txt`) and never an opponent **200+ arena points below ours**.

1. **Tribe roster:** members are fixed (Nick, 2026-10-26). Use the saved list in `accounts/tribe_<name>.txt`;
   only read it in-game if that file doesn't exist yet (then save it). Main screen → **Tribe** `(448,1780)`
   → **Member** `(192,474)` → read all names (29/30 on Peakaboo; scroll with
   `input swipe 540 1550 540 750 1500`). Close ✕ `(972,238)`, back arrow `(98,1808)`.
   Tribemates also show up in Arena (e.g. Morrígan, Zues, Aminor on 2026-10-26) and their names look like
   everyone else's (no blue tag) — cross-check the roster by name.
   To check a single opponent: tap their avatar in the Challenge list → profile shows `Tribe: …`.
2. Main screen → **Match** icon `(100,1280)` (badge = tickets left; the icon keeps a red dot at 0 tickets — read the
   badge) → Arena → **Challenge** `(540,1594)`.
3. Challenge dialog: tickets `N/8` top-left (can exceed the cap after rewards, e.g. "Full" 7/6). Rows, each with
   CP and a button at x=`866`, y ≈ `559, 796, 1033, 1267, 1504` (row 1–5). The list can have only 1–2 rows.
   A 6th row can be cut off: swipe `540,1500→540,900`, then Crash ≈ `(866,1652)`; rows shift ~+100 px after
   scrolling — re-read the screenshot before tapping.
   - Blue **Crash** = instant win vs. a weaker opponent (1 ticket).
   - Yellow **Challenge** = real fight vs. a stronger one (1 ticket): lineup **Start** `(540,1808)` → Victory/Defeat →
     dismiss `(540,120)` (never the bottom: "Challenge again"). Taken only when its CP is **below ours** (Nick, 2026-11-04;
     flow verified on Knight I 2026-11-06: Svi 3431k → Victory). Our CP = the fist number of the own row pinned at the bottom of the Arena ranking list, above the
     Challenge button (≈ `(614,1414)`; Cmajor 6338k). Row CP in the dialog ≈ `(498, button y)`.
   - **Arena points** = the crown number: row ≈ `(331, button y)`, left of its CP; ours = the crown number of the
     pinned own row ≈ `(440,1414)` (Cmajor 2026-11-20: 2455; rows 2438 … 2077).
   - A crashed row turns into a shield timer (tapping it does nothing) — re-read rows every round.
   - Don't touch `+` (buys tickets) or **Refresh** (cost unknown).
4. Pick the **topmost** attackable row (scan from row 1 down): Crash, or Challenge below our CP; points above ours − 200;
   name not in `own_accounts.txt`, nor in the tribe roster in `non_tribemate` mode → tap it. Points unreadable → not that row.
   **The last row is always a bot — always attackable** (no name/points check); use it when no
   row above it qualifies, so tickets never go unused.
   The dialog closes and shows _Congratulations_ (+40 arena points, 11000 gold).
   Dismiss with `(540,120)`, confirm the ticket count dropped by 1 on the Challenge button.
5. Repeat from step 2 until tickets = 0. The opponent list changes after every attack.

Weekly win chests (10/20/35/50 wins) along the top bar, 10 ≈ `(376,210)`, 20 ≈ `(536,210)`, 35 ≈ `(696,210)`,
50 ≈ `(864,210)` — free once reached.

6. **Claims (Nick, 2026-10-28)**, after tickets = 0 (wins may unlock a chest), on the Arena screen:
   - **Win chest** that glows gold (no ✓, reached) → tap it, claim, dismiss `(540,120)`. ✓ = already claimed; dull = not reached.
   - **Ranking Rewards** — done FIRST, on entering the Arena (Nick, 2026-10-29; runner `ranking_rewards()`):
     buttons at the bottom, Week ≈ `(568,1828)`, Day ≈ `(895,1828)`; a red **gift box** on the button's top-right
     corner (≈ x+113, y 1700–1790) = claimable → tap the button: it claims at once ("Congratulations — Rewards for
     attaining N place", no Claim button; Cmajor Day 2026-10-29: 100 gems, 2 relic shards?, 12 medals) → dismiss `(540,120)`.
     No gift box → don't tap it, not even to check (Nick, 2026-10-29). Arena back arrow `(120,1780)`; `(60,56)` opens Rules (close with `keyevent 4`).

**Interrupt: tickets full.** During any daily, a popup can say Match attempts are full. Its **Confirm**
(`(696,1162)`–`(740,1162)`) opens the Arena since 2026-10-29 (it used to only close it; `trials.py` now taps Cancel
and continues) — either way, go to the Arena, run the routine above until tickets = 0
(same tribe rules), and continue the daily you were on.

## Shop freebies (red dots)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Nick explicitly allows this one Shop task:
claim the **free** red-dot items only. Every other button in the Shop costs real money ($) — never tap them.

1. Main screen → **Shop** `(100,330)` (opens on Value Pack tab).
2. **Value Pack** → _Free Benefits_ row → **Claim** `(894,787)` (10 gems + 1000 gold; button
   becomes "Sold Out"). Dismiss with `(540,120)`.
3. **Hero Pack** tab `(480,1846)` → **Select Hero** `(895,420)` (red dot): just opening the dialog
   grants **20 gems**. Dismiss `(540,120)`, then close the dialog ✕ `(972,300)` **without picking a hero**.
4. Check every tab for a remaining red dot; back arrow `(92,1810)`. Shop icon's dot is gone when done.

## Play Pass claims (red dots)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Free daily claims from cards Nick already
owns. Never tap a $ / purchase button. Weekly/Monthly cards may be unowned on some accounts.

1. Main screen → **Play Pass** `(100,500)`. Tabs along the bottom: Play Pass `(480,1846)`,
   Weekly Card `(648,1846)`, Monthly Card `(818,1846)`, Lifetime Card `(988,1846)`. Visit each tab with a red dot.
2. **Play Pass** tab: passive privileges, nothing to claim.
3. **Weekly Card** (bought, "Purchase to get" items ticked): tap today's highlighted **Day N** tile
   (Day 1 = `(203,1099)`; grid of 3 columns x≈203/540/877, rows y≈1099/1486) → 20 stars, tile shows "Claimed".
4. **Lifetime Card** → **Claim Reward** `(540,1658)` → 288 gems + 3 arena tickets, button turns "Claimed".
5. **Monthly Card not owned:** each "Points reached" row's left free-track item has its own yellow **Claim**
   (red dot, x≈830–896, scroll the list; rows shift as you scroll; dismiss `(300,200)`) — free. The green
   **"Continue to claim"** = the card track: free when its yellow box has **no padlock** (top-right corner, card owned —
   Nick, 2026-11-04; Cmajor got 10 shards + 2000 gold, gems unchanged); padlock = paid, never.
6. Dismiss every reward popup with `(540,120)`; back arrow `(92,1810)`.

## Tower of the Throne (3 daily challenges)

**Run `scripts/adventure.py <account> tower`**; steps below = exit-1 fallback.

Mapped 2026-10-26 on Cmajor via ADB (device coords). Goal: 3 challenges (`tower_of_the_throne` in the config; Nick, 2026-10-27).
Keep the pre-selected lineup (Nick, 2026-10-26: don't bother picking the weakest hero).

1. Main screen → **Adventure** `(100,1460)` → Tower of the Throne **GO** `(787,687)`.
   Ticket count top-left (10/day on Cmajor).
2. **Challenge** `(540,1805)` → lineup screen. **Bone Archer alone** (Nick, 2026-11-02: if 5 heroes are set, set only
   Bone Archer; never set them back): recall all `(1006,1082)` → archer filter `(670,1644)` → its card (skull; template
   `scripts/bone_archer.png`, scroll the grid) → filter back to all `(270,1644)`. `flow.lone_hero()` does it.
   **Any 1 hero already set → keep it**, no recall / archer search (Nick, 2026-11-04): `flow.one_hero()` reads idle
   motion over ~1 s, back slot x < 140 moving and slots 2–5 (x 180–500) still.
3. **Start** `(540,1808)` → result screen. Dismiss by tapping `(540,1700)` (below the
   "Challenge again" button — never tap that). Verify tickets dropped by 1.
4. Repeat steps 2–3 until the configured count is done (stop early if tickets hit 0).
5. **Treasure Chest Level** (all floors of a block cleared: "Remaining floor(s): 0", bottom button **Claim Reward**
   instead of Challenge): tap **Claim Reward** (free) → _Congratulations_ → `(540,120)` → the next floors open with
   **Challenge** → go on (Chien Than Floor 2030 → 2031, 2026-11-03; `adventure.py` `claim_tower`). It used to be
   skipped, which lost the Daily Mission "Challenged the Tower" row.

## Secret Sanctuary (sweep if offered, else climb 10 floors) — Nick, 2026-10-27

**Runner step `sanctuary`** (2026-10-29, tested on Cmajor floors 4–10): sweeps only on a **yellow** Sweep (the intro
shows a greyed one on a fresh map — it used to log a false "swept"), else climbs: next floor = node under the yellow
marker (`floor_marker()`: flags have yellow stripes too, told apart by their red ones); a far weaker floor wins on the
node tap itself (no popup, straight to the bonus screen); bonus/replace picked by the rules below via OCR. A loss → MANUAL.
Timing (2026-11-08, Lava Cave on all 8): the map keeps panning after a floor and the bonus cards slide in — a frame read mid-move put the marker at (727,458) and every offered card's tier at −1 ("replace screen unreadable") → `stable_marker()` (2 reads 0.5 s apart within 12 px, one re-read before giving up) and `bonus_pick()` re-reads until every rarity label is in place. The marker's yellow must be read with G > 175 and no red-neighbour filter (the lava is red; the flags' darker stripes stay out).
Also 2026-11-08: a bonus screen left pending (the run died on it) comes back when the map is re-entered and hides the marker → `floor_marker()` saw none and the step logged "all floors won" on Knight I/bishop1/Cmajor with floors left; the climb now resolves a pending Select/Replace screen first. With all 10 flags up a flag's gold stripe used to read as the marker (Cmajor) → the marker must be a ≥ 30-sample blob. The **Defeat** screen has no Confirm — "Challenge again" + "Tap anywhere to close" → dismiss `(540,120)`, MANUAL `floor N LOST`, never Challenge again.

Sweep only exists for a while after a full clear (Nick: ~7 days); when the map rotates (2026-10-27:
Ice Citadel → **Lava Cave**) there's no Sweep and you **attack from floor 1**. Mapped on Cmajor, ADB device coords.

1. Main screen → **Adventure** `(100,1460)` → Secret Sanctuary **GO** `(787,962)` → map.
   First time: "Bonus Effects" intro → Confirm `(540,1616)`.
2. If a plain **Sweep** `(540,1778)` shows: Sweep → _Tip_ **Confirm** `(533,1197)` → dismiss `(540,120)`. Done.
   **Not if yesterday stopped short of 10/10** (Nick, 2026-11-12): the account's last `sanctuary` line in yesterday's
   game-day log is MANUAL / FAIL (a LOST floor, climb not finished) → don't sweep, climb again (`sanctuary_yesterday()`);
   a climb that ends on a floor below 10 with no marker read is MANUAL too (Knight II / Knight I 11-23 logged OK at 9/10 and swept 11-24 — Nick 11-24);
   a map with no floor left to climb still gets the sweep.
   The weekly map-effects card rolls in first ("Generating Effect…", no Confirm yet) and dims the Sweep under it
   (`(49,36,0)`, not yellow) — wait for its Confirm (it can slide in with neither Confirm nor "Generating" readable yet: Kong 11-18 climbed past a dimmed Sweep), then read Sweep; the map doesn't matter (Nick 11-18); "Remaining Days: N" sits above a live Sweep
   (Kratos/Boudior 2026-11-12: Boudior read it mid-roll, climbed, lost floor 9).
3. Else climb. Floor nodes (yellow marker = next), Lava Cave: 1 `(664,1440)`, 2 `(526,1210)`,
   3 `(786,1040)`, 4 `(552,956)`, 5 `(264,860)`, 6 `(502,786)`, 7 `(746,724)`, 8 `(630,574)`,
   9 `(414,506)`, 10 boss `(590,340)` (other maps: read the node off the screenshot).
   - Floor popup: yellow **Crash** `(540,1380)` = instant win (we out-power it) → _Congratulations_ → dismiss `(540,120)`.
   - Green **Battle** `(540,1380)` → lineup (HP **carries over** between floors) → if fewer than 5 ticked,
     **Quick Deploy** `(984,1800)`; on the climb's **first Battle and after a potion: strongest lineup = recall all ↺ `(1006,1082)`
     then Quick Deploy** (Quick Deploy alone only fills empty slots — Boudior's refight kept a substitute; Nick 2026-11-12) → **Start** `(540,1808)` → ~25 s → _Victory_ → **Confirm** `(540,1404)`.
     Wait with `tap.py 540,1808 --until 400,1404,123,206,49,25` (returns when the Victory Confirm shows).
     **A loss with the 5 main heroes → Recovery Potion `(88,130)` → the same floor again with the 5** (Nick, 2026-11-08; `sanctuary_potion()`,
     at most 2 potions a run; popup (Boudior 2026-11-12): "Fully restore all heroes to their initial state (only once per day)" + yellow **Free** `(540,1162)`, ✕ `(940,636)` — only a popup naming the potion with Free/Use/Confirm and no price is accepted; after it the refight gets the strongest lineup (↺ + Quick Deploy, everyone's at full HP; Nick 2026-11-12);
     "Daily usage limit reached" toast = no potion → MANUAL `floor N LOST`). Never "Challenge again" on the Defeat screen (it refights with the drained HP).
4. After each floor: **Select Bonus Effect** (3 cards at `(192|540|884, 950)` → **Confirm Selection** `(540,1426)`).
   Pick, in order:
   1. A **preferred** buff: ATK Drill, DMG Increase Drill, Infinite Energy, Concentrated Fire, Iron Shield,
      Mental Fear, Battle Cry — if several, the rarer one (Mythic > Legend > Elite > Rare).
   2. Else the rarest card (Mythic > Legend > Elite > Rare).
5. Once 5/5 owned: **Replace Bonus Effect** — top row = offered `(192|540|884, 660)`, bottom row = owned
   (`(150|460|740|1000, 1300)`, 4th is half off-screen). Replace only if it's an upgrade: a preferred
   buff over a non-preferred one, a higher rarity over a non-preferred one, or a preferred one of a higher rarity
   (Mythic red > Legend yellow > Elite purple > Rare) over a preferred one (Nick, 2026-11-18) → **Replace Bonus** `(780,1676)`.
   Never a non-preferred over a preferred. Owned names show cut ("ATK DI", "Concentr Fire") → matched by word prefix.
   Otherwise **Skip** `(302,1676)`.
6. After floor 10 all nodes show flags. Back `(92,1810)` → main screen.

2026-10-27 Cmajor (6673K CP): floors 1–2 Crash, 3–10 Battle, all won (HP never below 56%).

## Gate of Darkness (2 chances/day)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Endless-wave mode; progress carries over.

**Dynamic frame rate off** (Nick, 2026-11-29): `daily.py gate` turns MuMu's `dynamicFpsEnable` off on the instance for the step and back to its old value after (`flow.no_dynamic_fps()`). With it on, every run on the clones dropped with "Network issue detected, please reload" ~45 s in (11-27 to 11-29); with it off, 9 of 9 accounts ran + swept on 11-29 (Kong and Cmajor had it off already and never failed).

1. Main screen → **Adventure** `(100,1460)` → wait for the list to finish sliding in (a tap during
   the animation opens an item-info popup; close it by tapping `(540,1400)`) → Gate of Darkness **GO** `(787,1238)`.
2. Screen shows "Chances left today: N" under **Start Challenge** `(540,960)`.
3. **First chance — run it:** Start Challenge `(540,960)` → lineup (default top 10, keep it) →
   **Start Challenge** `(540,1806)` → _Tip_ "Start challenge from Wave N?" → **Confirm** `(760,1164)`.
   **Never tap Restart** (resets wave progress).
   - **Time cap 3m (Nick, 2026-10-29)** from Confirm. If still fighting: **Pause** `(866,1227)` (may need a 2nd tap) →
     **Quit Battle** `(376,920)` (still counts as Victory) → **Confirm** `(540,1406)`.
   - If it ends earlier: _Victory_ (kill count + rewards) → **Confirm** `(540,1406)`.
   - A network-error popup sends the game to the loading screen — that run uses no chance, re-run.
4. **Second chance — Sweep** `(942,1058)` (appears next to Start Challenge after a run) → Confirm ≈ `(760,1370)`–`(770,1390)`.
5. Verify "Chances left today" dropped each time.

## Beast Realm (1 challenge/day) — Nick, 2026-10-27

**Run `scripts/adventure.py <account> beast`**; steps below = exit-1 fallback.

Coords scaled from Nick's screenshots (unverified — screenshot first, fix here after the first run).

1. Main screen → **Adventure** `(100,1460)` → wait for the list to settle → Beast Realm **GO** `(790,1790)` (verified on Cmajor)
   (6th card, below Ancient Ruins; scroll down if not visible).
2. Beast Realm screen: middle beast card (e.g. Mountain Demon, "Endless"). **Challenge** `(540,1810)`
   shows "Chances: N" under it.
3. Lineup screen (5 pre-selected, green ticks) — keep it; if none ticked, **Quick Deploy** `(1014,1814)`.
   **Start** `(540,1810)` → battle → dismiss the result screen (not mapped yet; never "Challenge again").
4. **One challenge only** (Nick, 2026-10-27) — verify Chances dropped by 1, then back out. Never pay
   for chances, never open **Shop** (bottom right).

## Recruit (free summons only)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Daily: **2 Common, 1 Ancestor, 1 Artifact**, all free.

1. Main screen → **Recruit** `(96,1810)` (opens on Advanced Recruitment — skip it, it uses tickets).
2. **Common Recruitment** tab `(188,1610)` → "Chances: N" + **Free** `(540,1355)`. Tap → result cards →
   **Confirm** `(540,1756)` / dismiss `(540,1700)` (wait ~2 s for the card flip). Do the configured 2 even when
   more chances show; some accounts/days only get 1. The Free button stays green at "Chances: 0" — read the counter
   ("Chances: 0" with no timer = done for the day). A cooldown (~5 min) shows between
   free chances; never pay.
   - **No Play Pass** (pawn1 2026-11-08): the button reads **▶ Recruit 1** under "Purchase Play Pass to skip ad" — a video ad per draw (`watch_ad()`), then the result cards → Confirm as usual; gems must not move. `RECRUIT_COMMON=<n>` env caps the common draws of a re-run (0 = none, e.g. artifact-only leftovers).
3. **Ancestor Summon** tab `(896,1610)` → **Free** `(310,1355)` (red dot) → result → **Confirm**
   `(300,1755)`. **Never "Recruit 1"** on the result screen (spends a ticket). Button then shows
   "Free after HH:MM:SS".
4. **Artifact** bottom tab `(618,1840)`. **Auto** checkbox `(866,1658)` must be **unticked** (empty; ticked = green
   check — tap it; the old 1-pixel test at x 900 missed the check and Chien Than Auto-wished, Nick 2026-11-04). Re-check
   before every roll; a reward popup over it eats the tap (close it first). **Roll `recruit.artifact` times (5) WITHOUT Auto** (Nick, 2026-11-02): **Free** `(540,1638)` first, then
   **Wish** (stars) on the same button; dismiss each result (`(540,120)`, or Confirm on a new artifact). Never a button
   showing **280** (Brilliance tier gem price); gem count must not drop.

## Hero upgrade (Bone Archer +5 levels, 1st gear +5 — Nick, 2026-11-02)

**Run `scripts/hero.py <account>`**; steps below = exit-1 fallback. Extra or missing hero/gear levels (+9 instead of
+5) are never a concern — Bone Archer is only for the dailies (Nick, 2026-11-03).

Mapped 2026-10-26 on Cmajor via ADB (device coords). Costs potions/gold/stones only, never gems.

1. Main screen → **Hero** `(274,1810)`.
2. **Bone Archer** — find him by his **avatar**, not Lv / stars / position (Nick, 2026-11-03): expand icon above the
   strip `(1008,1400)` → **Marksman** filter (green bow) `(662,1800)` (the game keeps it; a 2nd tap keeps it on) →
   scroll to the bottom → his face (template `scripts/bone_archer_strip.png`) — usually last, not always (Knight I: one
   Lv.160 after him) → tap → name top-left = "Bone Archer" → close the list ✕ `(1008,1100)`.
3. **Level Up** `(540,1178)` **`hero_levels` times (5)**, stop when out of potions → level +1 each (cost ~23000 potions). Its position shifts after
   the first tap ("↑ Lv.90" quick-level button appears above it at `(540,1060)`) — never tap that.
4. 1st gear (bow, top-left slot) `(117,360)` — or `(117,400)` (Cmajor, Tiger) / `(124,400)` (Kong) → popup
   "Swift Longbow LV.N » N+1", cost gold (+ stones). Open it **once** and tap **Enhance** `(540,1395)` / `(540,1384)`
   `gear_levels` times in a row (Nick, 2026-11-03), checking the button is still there before each tap (out of gold
   may pop a purchase dialog). Hero / gear levels themselves don't matter — Bone Archer is only for the dailies.
   Never the "↑ Lv.69" quick button or Reset (Rebirth + ↑ Lv.90 only in the out-of-potions case below).
5. Close popup `(540,120)`.

**Above Lv.135 → Rebirth + quick Lv.90** at the start of the hero step (Nick, 2026-11-03; `hero.py`). **Below Lv.90 →
quick Lv.90** (the gear is padlocked at low levels). A quick Lv.90 counts as 90 level-ups, so the daily "Leveled-up
any Hero" row is done — **no further Level Ups** that day, straight to the gear (Nick, 2026-11-03).

**Out of potions → Rebirth + quick Lv.90** (Nick, 2026-11-03; `hero.py` `rebirth_90`, mapped on Cmajor): only when
Level Up doesn't raise the level AND the potion line above Level Up shows have < need (e.g. `18M/30300` = enough —
Kong's Lv.170 stuck with `1557k/1351k` is NOT a shortage, don't Rebirth), and the hero is above Lv.90.

1. **Rebirth** (icon above its label, bottom-left ≈`(128,1170)`) → _Rebirth Preview_: free, "100% of the materials
   used during hero **and equipment** level up will be returned" — the gear resets to 0 too → **Confirm** (first tap
   during the pop-in is ignored; re-tap) → _Congratulations_ → `(540,120)`. Hero = Lv.1, gear slots padlocked.
2. **Level Up** once → Lv.2; the **↑ Lv.90** quick button appears above it `(540,1050)`.
3. ↑ Lv.90 → _Quick Level Up_ "Lv.2 → Lv.90", potion cost (`19M/1328k`) → **Confirm** `(740,1160)` → Lv.90, gear
   slots unlocked at LV.0 (the gear step then enhances from 0).

## Hero faces (recognize a hero by its avatar — Nick, 2026-11-14)

Skill: `hero-faces` (new heroes / skins come from time to time — what to do on an unknown face). `D=<serial>
scripts/hero_faces.py learn` (from the main screen; stops unless the Hero screen opens): Hero → expanded list (All) →
each card it isn't sure of (score < 0.75; known faces read ≥ 0.83 in the list): tap, read the name top-left, save the
crop to `scripts/heroes/<name>.png` when it isn't that hero's known face.
View-only. `learn --all` taps every card and counts MISREADs (the check after any matching change); `who` (list open)
prints name + score per card. Skins change the avatar: an unmatched face of a known name is saved as `<name>_2.png`,
`_3`… Learnt 11-14 on all 11 accounts: 114 faces, 69 heroes, 0 misreads.

- Crop: the card art between the Lv label and the stars, left of the battle setup's gear icons (x−80…x+42,
  top+40…top+176; cards 168×217). Battle setup cards are darkened and carry a green check / padlock over the face
  centre → `ident()` compares only outside that box, normalised correlation (brightness-proof): a match needs ≥ 0.55 and
  ≥ 0.15 ahead of the next hero, else unknown. Tiger's setup 11-14: 10/10, right hero 0.89–1.00; closest two different
  heroes in the library 0.56 (Jungle Archer / an Ironblade skin).
- List row tops: 217-px card runs measured on each card's left part — red dots / class badges stick out ~12 px above
  the top right (they shifted pawn2's faces 12 px). The list glides 30–400 px after a slow swipe: `learn` waits for it
  to stop and scrolls back if no face of the last page is left.
- Used by `climb_stage.py`: lineups are read and placed by face (see "Climb stage").

## Hero rebirth (reset heroes after the first N, level back to L — Nick, Kratos 2026-11-12)

**Run `scripts/rebirth_level.py <account> --keep N --target L`** (skill `rebirth-level`). Learned on Kratos:

- **Rebirth** (icon above its label ≈`(131,1171)`) → _Rebirth Preview_: free, "100% of the materials used during hero
  and equipment level up will be returned" (18M gold, 33M potions, stones for a Lv.176) → Confirm → Lv.1, **gear LV.0**.
- **Lv.1 → 90**: one Level Up, then the "↑ Lv.90" quick button (`hero.quick_90`). Above 90 the quick button reads
  **"↑ Lv.185"** (the top hero level) — _Quick Level Up_ "Lv.127 → Lv.185", fixed target, no slider: never for a lower target.
- **Level Up held** (adb swipe on the button, same point): ~1 level/s at first, faster the longer it's held (8 s: +8..13,
  52 s: +68 → overshot 160). Rapid taps don't stack (10 taps in 0.1 s = +1; 0.4 s apart = +3 in 4 s). The script sizes
  each hold at 2 levels/s short of target−4, then single taps with read-back.
- **Bottom hero row** (list order, ~191 px per card, y≈1600): the selected card is drawn bigger and is the only one
  reaching y=1445 (row background there = flat grey 192); the list icon also reaches it at x ≥ 960, and so does the
  Quick Ascend badge over card 1 (x ≲ 200) — take the **rightmost** non-grey run. Card 1 sits under that badge — tap its
  lower half `(96,1650)`. Card labels OCR badly ("Lv.1" often missed, "Lv.95" → "695"):
  never decide from them. The list order doesn't change after a rebirth while the hero screen stays open.
- Scroll the row with slow 2-card drags only; a fast fling or a 480 px swipe skipped heroes (Nick: "scroll slowly").

## Divinities (upgrade every hero after the first N to the config levels — Nick, Kratos 2026-11-12)

**Run `cd <scratch>; D=<serial> scripts/divinity.py --keep N`** (skill `divinity`) from the main or Hero screen (after a stop:
**`--here`** = resume at the selected hero, don't walk from card 1 again — Nick). Per hero: all 6 badges to their
targets, then the next card — **stay on the Artifact tab** (it stays open across hero cards; no Attribute round trips —
Nick). Targets in
`accounts/divinities.yaml` (sections red / purple / gold, value in units of 50 levels). **Only listed names with a value
are upgraded** (Nick: "shouldn't upgrade what not listed" — Basic / Intermediate HP/ATK aren't listed). Crystals + gold only.

- Hero → Artifact tab `(920,1300)`: 6 badges around the artifact, colour by position — purple `(184,380)` `(896,380)`,
  gold `(120,580)` `(960,580)`, red `(184,784)` `(896,784)`. Each colour spends its own crystal kind.
- Badge → popup "<kind> Divinity" (kind ≠ catalog kind: DMG Reduction shows as "RES Divinity"); stat name `(344,860)`,
  level row y≈820: current x≈620, next x≈860. **Level 0 doesn't OCR** → current = next − 1. Close `(540,120)`.
- Purple/gold names: `<Class> ATK/DEF/HP`, All ATK/DEF/HP, Basic/Intermediate/Advanced HP/ATK. Red names show "All "
  ("All HP"); the config uses the catalog names without it (`nextjs-fullstack/scripts/upsert-divinities.sql`). OCR junk:
  "AIl"/"AlI" for All, a trailing " |", value glued on ("Marksman ATK 1140"), long names cut ("All Melee DMG Reduct") —
  `key()` maps them (missed on Kratos before the fix: gold All ATK ×2, red Melee DMG Reduction ×4).
- Locked badges (padlock, "Lv.100" — Bone Archer's gold/red) open no popup. **Bone Archer is excluded** (Nick).
- Out of a colour's crystals: Enhance does nothing, the cost row (y≈1020) reads e.g. `132/249` → skip that colour for the
  rest of the run (Kratos: red ran out at Dark Shaman, gold at Nightmare Source). Gold `have/need` on the right half.
- **Upgrading moves the hero left in the row** (sorted by power?): the walk then meets already-done heroes again
  (read-only second pass; nothing skipped — 62 heroes after the first 6 on Kratos).
- **Enhance** `(540,1166)` = +1 (a held press only gave +3 in 3 s). After one Enhance the **"↑ Lv.N"** quick button
  `(540,1020)` shows over the cost row (N = next multiple of 50: Lv.1 → 50, Lv.51 → 100) → _Quick Level Up_ "Lv.a → Lv.b"
  with the gold/crystal cost → Confirm `(740,1160)` / Cancel `(336,1160)`. Where it goes = the highest number on the
  button + the dialog's line (y 780–900): the dimmed hero cards behind OCR as "Lv.18x", the dialog reads "LV.50" (capital
  V) and its green "Lv.150" sometimes doesn't OCR. Chain in one popup: Enhance → quick 50 → Enhance → quick 100 → …
- The popup redraws ~1 s after a tap (a quick to 50 read back as 1): poll until the level moves, 2 equal reads.
- **Reset** `(886,1166)` → "Reset and return", free, 100% of the materials back → Confirm → _Congratulations_.

## Gear catch-up (all gears of the first N heroes to ≥ L — Nick, 2026-11-06, PuPu)

**Run `cd <scratch>; D=<serial> scripts/gear.py --heroes 15 --target 150`** from the Hero screen (skill `gear`). Gold only.
Mapped on PuPu (1080x1920 — the instance was 600x1080, fixed with `adb shell wm size 1080x1920` + `wm density 480`):

- Expanded hero list `(1008,1400)`: 5 columns x=140/336/536/734/932, rows y=1250/1490, row 3 half under the filter bar
  → tap y=1690. Close ✕ `(1008,1100)`. The grid order = the strip order (default sort).
- Gear slots left of the hero `(120, 400/550/700/850)`, level labels ~40 px above each slot (x<130).
- Gear popup: `LV.N » N+1` at y≈400, gold `have/need` at y≈1240, **Enhance** `(540,1384)`, Reset (never). Close `(540,120)`.
  PuPu 11-06: LV.130→150 cost well under the 36M gold on hand per gear (~20 Enhances each, 6 heroes done).

## Tribe (sign-in, Tribe Trial, chat request/assist)

**Run `scripts/tribe.py`** (steps 1–4); steps below = exit-1 fallback.

Mapped 2026-10-26 on Cmajor via ADB (device coords). All free.

1. Main screen → **Tribe** `(448,1780)`.
2. **Sign-in** `(538,476)` (same row as Member `(192,474)`) — already signed today = just a "Signed-In" toast, no dialog
   (Kong 2026-10-28; don't tap the dialog-close spot then, it's on a card) → **Sign-in Reward** `(538,1546)` →
   dismiss `(540,120)` → close the dialog by tapping `(540,1680)`.
3. **Tribe Trial** card `(540,735)` (no red dot = already done, skip — Challenge still starts a "No Rewards" fight)
   → Flame Lord boss → **Challenge** `(540,1806)` → lineup screen.
   The 5 heroes on the field are this mode's preset lineup; keep it → **Start** `(540,1806)`.
   Timed boss fight (~1 min, runs on its own). Poll and Confirm `(540,1483)`
   as soon as _Challenge Complete_ shows — never wait blind longer than ~80 s.
4. Back `(92,1810)` → Tribe screen → **Chat** `(800,1806)` (opening it auto-claims assist rewards) →
   **Request** `(174,1631)` (red dot; may need a 2nd tap at `(174,1636)`) → _Help Request Info_ dialog:
   - **Request** `(334,1660)`: send our own help request (greyed with a **6 h** cooldown timer under it once sent).
     `tribe.py` reads that timer: `request: sent (cooldown 06:00:00)` = proof; already greyed → `NOT SENT (cooldown …)`
     → the dailies' `tribe` step turns MANUAL. Greyed with **no** timer = 6 h over but our last request isn't filled
     yet (its row shows e.g. `3/4`); a new one can be sent only once it fills (Tiger, 2026-11-11 20:08). The catch-up
     sends it every run, mornings too (Nick, 2026-11-08: "a click won't hurt" — the 11-07 morning `--no-request` skip is
     gone).
   - **Assist** `(740,1660)`: helps every listed request at once; list empties.
   - Close ✕ `(968,228)`.
     Back from Chat usually goes straight to the main screen — but can land on Recruit; screenshot and back again.
     **Lobby** `(980,1810)` (bottom right, next to Chat) → the Tribe screen with its cards: the runner opens Canyon
     that way after the chat (`open_canyon()`, Cmajor 2026-11-26).
     Aminor (2026-10-27): helper found only the compose-bar Request and per-line "A" (translate) icons, no Assist
     — re-check Aminor's chat layout.
5. Never type or send chat messages.

## Fishing (orders, benefit, auto fish)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Done = auto fishing started; leave it running.

**New-record fish popup → Sell** (Nick, 2026-12-04): "Congratulations — <fish> <size>cm, Get N: Sell / Collect" stops
Auto fishing until answered → tap **Sell**, then Start Auto again. Not scripted yet (open-issues "fishing: record fish").

**No bait check, no bait swap** (Nick, 2026-11-29): fishing runs on whatever bait is in use. **Sunday, Lucky Star row
needed** (the day's `weekly_review` plan = `stars`) → the `fishing` / `fishing_auto` steps don't open Fishing at all:
`MANUAL … fishing left for Nick`, he swaps to Lucky Star and fishes himself. `fishing_rewards` still claims.

1. Main screen → **Fishing** `(624,1780)`.
2. **Order Info** `(190,786)` → _Daily Order_ dialog: 3 orders, refresh-ticket count top-left.
   Tier = filled diamonds (5 max): 1 common, 2 rare, 3 legend, 4 mythic, 5 eternal (name turns red at 4+).
   Target per account: `missions.fishing.min_order_rewards` (Cmajor: 4 = Mythic+).
3. Refresh buttons x=`849`, y = `704 / 1058 / 1412` (orders 1–3). Costs **1 refresh ticket**. _Order Refresh_
   confirm "Confirm to refresh orders? Cost x1" → **Confirm** `(757,1211)`. Never tick "Do not remind me today" (the CLAUDE.md exception: a cost confirmation).
   "The order is of high quality, continue to refresh?" = something's wrong (we'd refresh a good order) → **Cancel**
   `(320,1212)` and report (Nick, 2026-10-29).
   Automate with `D=<serial> scripts/fish_orders.py ROW MAX MIN` (MIN = `min_order_rewards`, default 4; pixel check
   on the diamonds; row y = 567/921/1275, diamond x = 633/706/778/851/921; filled = R>200, empty = (58,85,115)).
   It handles both popups itself (WARN line on high quality) and returns `None` on any other popup (e.g. out of tickets).
4. Out of scrolls: buy packs as needed until every order reaches `min_order_rewards` (Nick, 2026-11-03:
   "unlimited, buy as lacking, don't care about price" — always 50 gems), **one pack at a time** (Nick, 2026-11-14).
   Flow, seen on Boudior 2026-11-14:
   - Empty = a Refresh tap shows **no** "Confirm to refresh" popup and nothing else happens (no purchase popup).
     The count's `0` doesn't OCR (Vision skips a lone digit); 5, 10 … 30 read fine.
   - **`+`** `(272,425)` next to the count → _Order Refresh Scroll_ popup: **5 scrolls**, price (50) above the button →
     **Purchase** `(540,1203)` = 1 pack.
   - The popup **stays open** after Purchase (another tap = another pack). Close it with a tap **above** it,
     `(540,240)` (dimmed Daily Order title); `(540,1600)` does NOT close it.
   - Check: popup gone, count = before + 5. Then refresh with those 5; buy the next pack only when they're used up.
     A pack that gives no refresh → stop. Runner: `refresh_row()` + `buy_scrolls()`, check `scripts/test_fish_buy.py`.
   - 2026-11-14 Boudior: the old close tap left the popup open → 6 packs (300 gems) in 70 s before Nick stopped it.
5. Close ✕ `(973,270)`. **Benefit** (runner: `fishing` step, 2026-10-29) `(330,1800)` **only if it has a red dot** — no red dot = don't open it → **Claim Reward** `(540,1662)`
   (60 bread, 5 refresh tickets, baits) → dismiss `(540,120)` → close ✕ `(970,238)`.
6. **Auto** `(982,1222)` → _Auto Fish_ settings (keep as-is: Auto-submit Orders ✓) → **Start** `(540,1485)`.
   Button becomes "Auto Fishing". Leave it.
7. **Order rewards (end of run only):** Order Info → a completed order shows a yellow **Claim** where Refresh
   normally is (`(849, 704|1058|1412)`) → tap → dismiss `(540,1880)` (+50/60 hammers each). Orders keep completing
   while Auto runs.

Auto stops on its own when bread runs out ("Insufficient Bread", screen shows "Tap water surface to start Fishing")
or on "Stop at new Archive". **Start Auto once per run (step 6).** Never tap Auto while the button reads "Auto Fishing"
(it's running). At the end of the run, restart it only if it stopped for "Stop at new Archive" — not for no bread.
Accounts without the fishing pass (Cmajor, Kong, …) get no daily bread → stopping at 0/100 is expected.

## Divine Weapon (benefit + Excelsior Veins)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Free.

1. Main screen → **Divine Weapon** `(798,1780)` → Arsenal.
2. **Benefit** `(309,1810)` (red dot) → **Claim Reward** `(540,1662)` (1500 crystals, 2 potions,
   2 embers) → dismiss `(540,120)` → close ✕ `(970,238)`. Accounts without the forging pass ($8.99) have no Benefit. Do it **after** Forge (step 5): the Benefit milestones ("Divine Weapon dismantled N times") count the
   dismantles the forging just made (Nick, 2026-11-04); `daily.py` claims every Claim Reward there.
3. **Excelsior Veins** `(980,1810)` → mining grid. Attempts = pickaxes `N/80` (bottom centre;
   regenerates over time). Keep the "Automatically advance to next floor" tick as-is.
4. **Run `D=<serial> scripts/veins.py`** on the grid — it does the loop below and stops at the first buy popup
   (Knight I 2026-10-28: a hand-written loop kept tapping 42x past 0 pickaxes, each time opening the 120-diamond buy popup).
   By hand: **One-Click Mining** `(896,1612)` → _Congratulations_ → dismiss `(540,120)`. Repeat until pickaxes = 0
   (pickaxes found in the mine are added back: 1–6 taps). At 0 it opens "120 diamonds for 5 pickaxes" → close ✕ `(938,636)`.
   Don't use the dynamite / drill items or the `+` on the pickaxe (buys more).
   The Veins back arrow returns to Arsenal, not the main screen.
   4b. **Vein Technology** (Nick, 2026-11-18): after mining (0 pickaxes), if its icon top-left of the grid `(104,230)` has a red dot
   → open it. Current row = the topmost row with an unlocked node (a `k/n` counter or "Researchable"; locked = padlock).
   2 nodes in the row → max the left first, then the right; 1 node → that one. Tap the node (~60 px above its label) →
   dialog: ore `owned/cost` above **Research** → Research only when owned ≥ cost (ore, not gems; one research at a time,
   hours long). Never **Speedup** (gems) or **Reduce time** (ad). Close: Android Back (dialog) → ✕ `(972,240)`.
   `daily.py divine` does it (`vein_tech()`). Mapped on Knight I: Efficient Supply XI 3/6 → Research, 3549 ore, 4h 23m.
5. **Forge** (Arsenal, anvil "Forge N/M" `(540,1484)`, crystal cost below e.g. `6755/500` = owned/cost):
   N = filled slots, M = slots per account (7, 8, 13…); 0/M = idle. A timer above = a forge running — NOT a reason to skip: keep filling slots while N < M (Tiger 1/7 + timer, Nick 2026-10-28).
   Else each anvil tap fills one slot (500 crystals, ~4 h) — fill every slot, stop when full or crystals < cost.
   Crystals only, never gems. Queue ≈ `(60,1250)`. Knight II's forge stopped responding at 4/8 (cause unknown) — skip after 2 tries.

## Stage (3 runs)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Daily: challenge the current stage `adventure_stage` times (3).

1. Main screen → blue **skull bubble** next to the hero `(994,964)` (not the stage map top-right).
2. Battle setup "Stage: X-Y" → **tab 1 = Bone Archer alone** like Tower (Nick, 2026-11-02, all accounts —
   breaks climb accounts' tab 1: re-set lineups + `climb_stage.py --record` before a climb) → **Start** `(540,1806)`.
3. **Defeat** → **Challenge again** (shows ~3 s after) = back on the hero selection, lineup kept → **Start**; repeat
   until `adventure_stage` fights (Nick, 2026-11-03 — no close + re-open per fight). A **Victory** moves the stage on →
   close `(540,120)` and re-open from the skull. After the last fight close `(540,120)`. (Tower: still never
   "Challenge again" — it starts the next floor.)

## Climb stage (occasional, not dailies)

Nick sometimes leaves an account on the game's own auto stage climb. Auto stops after X-40 (a 3-wave boss; result
shows "Stage Reward" with no "Next Stage (Ns)" countdown) → main screen "Next chapter" `(992,970)` → skull `(994,964)`
→ Start `(540,1806)`. On Defeat, "Challenge again" (Nick, 2026-10-31). All automated:
`scripts/climb_stage.py <account>... [--minutes N]` (runs ~9 min per call, re-run to keep watching; exit 1 = look). Skill: `climb-stage`.
**Before starting a stage, recheck the lineups** (Nick, 2026-11-02): screenshot tabs 1/2/3 and confirm the heroes. Power never counts (Nick, 2026-11-06) — a mis-tapped swap + `--apply` matched powers with wrong heroes on Chien Than.
**No swap, no climb** (Nick, 2026-11-02): run the climb only if the account can swap (fresh `--record`, swap not failing). Can't swap → tell Nick, don't run; a failed swap (exit 2) = stop and report, never `--apply` + Start.

**3 losses in a row on one stage → swap lineups** (Nick, 2026-10-31; climb_stage.py does it from `stage_lineups` heroes, found by face — losing wave's team ↔ next tab, max 3 swaps per stage, then exit 2). Lineups +
what each is good for: `stage_lineups` in the account yaml — new account: `scripts/climb_stage.py <account> --record`
(reads each tab's green deploy checks and names the heroes by face — "Hero faces"; an unknown face → learns the hero list
once, a new skin, then reads again). `stage_lineups` = hero ids (`sea_captain`, Nick 2026-11-14: faces, not grid
positions); accounts still on the old `cells:` format (Knight I, Knight II, pawn2, pawn1, PuPu on 11-14: tab 1 held the
dailies' lone Bone Archer) need a `--record` once their climb lineups are set — `--apply` refuses `cells:`. Manual steps:

1. A setup opened via Challenge again keeps already-won waves locked and **doesn't save edits** — back `(80,1810)` to
   the main screen, skull `(994,964)` for a fresh setup.
2. Tabs 1/2/3 `(380|540|700,1088)`. The circular arrow `(1000,1080)` = **recall all** of the open tab (no swap button).
3. Recall both tabs, then tap the other team's cells into each (tapping a free card deploys it; locked = in another
   tab). Grid at top: row1 y 1250, row2 y 1480, cols x 136/336/536/736/936; row 3+ → swipe `540,1450→540,1210`
   (800 ms) and screenshot for its y. Re-read the green checks: each tab holds the other team's cells, then Start.

## Patrol (claim all + speed patrol)

**Run `scripts/patrol.py <account>`** (`--claim-only` for the late Patrol step); steps below = exit-1 fallback.

Mapped 2026-10-26 on Cmajor via ADB (device coords). Order changed by Nick 2026-10-31: Arena (all tickets) →
**Claim All first** → Speed Patrols → Arena again (the loot refills tickets).

1. Main screen → patrol **bag** with timer, right side `(983,1463)` → _Loot_ dialog.
2. **Claim All** `(742,1590)` → _Congratulations_ (auto-closes) → dismiss `(540,1880)`. Patrol timer resets to 00:00.
   If that closed the Loot dialog, reopen the bag (step 1). _(Claim-first path untested, 2026-10-31.)_
3. **Speed Patrol** `(337,1590)` → _Tip_ "Obtain 4 hours of Patrol Gains" → price button `(540,1164)` →
   _Congratulations_ → dismiss `(540,1700)` → the Tip reopens with the next price.
   Prices per day: **Free, Free, 50, 100, …** (escalates). Keep claiming until the button shows
   **100 gems** — don't buy that one, stop (Nick, 2026-10-26). Read the price on the button every time.
   **Exception (Nick, 2026-11-29):** the Sunday weekly pass buys **one** at exactly 100 gems when the weekly row "Conducted Speed Patrol 15 time(s)" is at 14/15 (the daily Free + 50 make 14 a week) — `patrol.py <account> --weekly-100`, chances −1 checked; walked by hand on Boudior, first scripted run Gambler 11-29.
4. Close the Tip ✕ `(936,638)`.

## Rune synthesis (1/day)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Free.

**Runner step `rune`** (2026-10-29; precise picking 2026-11-03): finds red tiles + lock icons by pixel. **Decide
from the backpack, click precisely** (Nick, 2026-11-03 — misclicks on locked runes): the list keeps coasting ~1–2 s
after a swipe, so scan only a still frame (two equal grabs), skip every tile with the padlock on its top-right corner,
tap the tile's centre. A "Locked" reply means the scan was wrong → stop, never tap another tile to "try". Manual steps:

1. Main screen → menu ☰ bottom-right `(994,1625)` → **Backpack** `(900,1775)` → **Rune** tab `(868,1680)`.
2. Red (Mythic) runes: often on the first screen, else scroll (`input swipe 540 1300 540 700 800`) and **wait until
   the list stops** before reading it. Locked tile = small padlock on its top-right corner (screenshot at `-w 540` or
   full size; `-w 270` is too small to see it). Tap the centre of a tile **without** the padlock → popup shows
   **Synthesize** (`(540,1203)` with 4 stat lines; lower with more). Never tap the lock toggle in the popup.
3. _Synthesize Runes_ dialog → **Quick Equip** `(417,1668)` (fills 4 same-quality runes — it picks the
   lowest tier, e.g. 4 blue → 1 purple; that's fine) → **Synthesize** `(824,1668)` with ×1.
4. Result → **Confirm** `(540,1190)` → close ✕ `(972,560)` → close Backpack ✕ `(972,238)`.

## Rune Salvage (event hub tab, Select All up to 60) — mapped on pawn1 + Knight I 2026-11-20

Event: Mythic runes disassembled for Rune Essence (1000 each) + milestone chests, max **60 per event**, no daily
limit. **Disassemble with Select All** (Nick 2026-11-20) — no picking. Free. Skill `rune-salvage` →
`D=<serial> scripts/rune_salvage.py <account>` from the main screen (the dailies' `events` step leaves the tab's dot as
`rune_salvage` for it).

1. Main → event hub `(896,340)` → bottom tab **Rune Salvage** (found by label, was the 1st tab) → "Mythic Runes Owned".
2. **Select All** `(332,1638)` → "Selected: 20/20" (at most 20 per batch; `0/0` = cap reached or no rune left — a
   tile tap then only toasts "A maximum of 60 Runes can be disassembled in this event").
3. **Disassemble** `(748,1638)` → Tip "Confirm disassembly the selected 20 Mythic Runes?" → **Confirm** `(760,1160)`
   → Congratulations (essence) → tap `(540,120)`. "Disassembled" counter (left, y≈780) goes up by the batch.
4. Repeat 2–3 until `0/0`. Milestones 10/20/30/45/60 = chest icons `(276|444|608|780|948, 732)`, red dot top-right
   when claimable → tap, Congratulations, `(540,120)`. Back `(92,1810)`.

## Grocery (free Daily Specials chests)

Mapped 2026-10-26 on Cmajor via ADB (device coords). Free only.

1. Main screen → menu ☰ `(994,1625)` → **Grocery** `(900,1230)` → _Daily Specials_ tab.
2. Top row = 4 free chests, **Free** buttons at y=`893`, x = `163 / 413 / 663 / 913`.
   Rows below have gem prices — never tap them.
   - Chest 1 Gold Coin Pack: 1 claim.
   - Chests 2–4 (Hero, Resource, Growth): **3 claims each**, ~5–8 s cooldown between claims.
3. **Run `D=<serial> scripts/grocery.py`** (colour-based; the popup's Free button moves per item —
   chest 1 `(540,1204)`, chests 2–4 `(540,1344)` — so it scans for the green button). It sometimes stops early
   (chests still green Free): re-run until all 4 show **Sold Out**. A tap on a chest that just sold out opens no
   popup, only the toast "Insufficient remaining count" — nothing to dismiss then: a tap at `(540,1850)` with no popup
   up is outside the Grocery dialog and closes it (the script's "grocery closed; reopening", 5 accounts on 2026-11-26;
   since then it checks the dialog's ✕ `(940,200)`: bright = no popup, dark = a popup is up).
   Manual: tap a chest showing **Free** → popup must say Free (never a gem price) → claim → wait ~4.5 s → dismiss
   `(540,1850)` (`(540,120)` can close Grocery). Popup Free pixel `(480,1344)`: green (123,206,49) = claimable,
   grey (173,178,189) = cooldown. Growth Chest gives +80 gems per claim; Resource Chest can roll +50.
   - **No Play Pass** (pawn1 2026-11-08): chests 2–4 show a grey **▶ Free** (the top-row colour scan sees Sold-Out grey; `grocery.py` reads the "Free" text instead) → the popup's green Free → video ad (`watch_ad()`) → _Congratulations_ popup = claimed (no popup after 2 ads → stop). 9 ads for the 3 chests.
4. **`grocery_buy`** (per account, optional; part of the runner's `grocery` step, same visit as the chests since 2026-11-12 — OCR price/balance, price icon colour = balance icon, popup price = tile price): for each shop tab listed, buy each listed tile **once**. Tabs at
   y=546: Sanctuary `(452,546)`, Tribe `(732,546)`, Ruins `(980,546)`; swipe the tab bar `900→200` → Realm
   `(604,546)` (Tundra further). Tiles are numbered 1–12 left→right, top→bottom; price buttons at
   x = `163 / 413 / 663 / 913`, y = `893 / 1249 / 1605`. Purchase popup `(540,1203)`, dismiss `(540,1850)`.
   - Skip tiles already **Sold Out**, and tiles whose price is more than the shop's balance (top left) — report
     (e.g. Sanctuary tile 12 = 10000 coins, usually more than a day's balance).
   - The price icon must be that shop's own currency (the one next to the balance) — never gems or $.
     Compare the **whole** coin icon (mean of its coloured pixels, left of the number) with the balance icon — a single
     sample point hit the icon's edge and skipped Realm tile 4 every day from late Oct to 2026-11-03 (fixed, bought on Knight II).
5. Close ✕ `(966,222)`.

## Friends: Send All (dailies, right after Grocery) — mapped on Boudior 2026-12-02

Runner step `friends` (Nick, 2026-12-02; dailies only). Main → ☰ `(994,1625)` → **Friends** `(900,1590)` (the popup
opens ~2 s late: wait for "Send All") → yellow **Send All** `(876,1506)`. Free, no popup: every row's gift icon
`(≈880, row)` turns from a red box to a grey silhouette — the runner checks no red gift is left on the 5 visible rows.
Close ✕ `(972,240)` → main. Never **Delete** (green, left of Send All), never the Application List / Recommended tabs.
Already sent → the tap changes nothing.

## Autumn Quest: Puzzle Adventure (event hub tab) — mapped on Boudior 2026-12-02

Event hub `(896,340)` → bottom tab **Autumn Quest** (≈ `(650,1820)` in the Pet Arena / 7777 / Autumn / Match / Weekly
set; find it by label). 7 days. Sub-tabs at y≈340: Puzzle Adventure `166`, Mystery Chest `414`, Exchange Rewards `662`,
Merchant Dora `900` (red dot up-right of each).

- **Puzzle Adventure** = 4×4 board, one task per piece: tiles x = `180 / 374 / 566 / 760`, y = `690 / 884 / 1076 / 1270`.
  A tile opens a **Task** popup (text, `(n/N)`, Reward, **GO** `(540,1254)`); close it by a tap outside `(540,1700)`.
  GO only leaves to the main screen (Tribe Sign-In piece) — no deep link. Rules `?` `(1008,512)`: each piece = a task
  reward (100 gems, all 16); 4 in a row or column = a stage gift (boxes right of each row x=`970`, under each column
  y≈`1460`; a tap shows the content — row 1: 3 items ×15 / ×10 / ×8); all 16 = 4 rewards incl. 1000 gems. Diamonds can
  finish a task only on the last day (not top-up / diamond-spending tasks) → never.
- **Tasks are never done for the event** (Nick, 2026-12-02): they fill up from the dailies only; no step is run to push one.
  **Exception — the Grocery piece** (row 3 col 1, "Spend Diamonds to buy items from the Grocery 6 times"; Nick,
  2026-12-04): every `events` run reads its `(n/6)` (tap the tile → Task popup) and, while short, buys Grocery **Daily
  Specials** items priced **≤ 90 diamonds** (any item), one at a time, just enough to reach 6 (`aq_grocery()`: tile
  price = popup price, Purchase, tile must turn Sold Out). Nothing at ≤ 90 = wait for the next day's tiles. **Not a
  leftover / not in the highlights** — reported only on the event's **last day** (Remaining Time < 24 h) if the piece
  can't be finished. Walked on Knight II 12-04 (Entry Ticket 75 → 1/6 → 2/6).

  | Row | Col 1                                | Col 2                      | Col 3                        | Col 4                                  |
  | --- | ------------------------------------ | -------------------------- | ---------------------------- | -------------------------------------- |
  | 1   | Send 1 message in the Server channel | Use 100 Hero Fragments     | Spend 3000 Diamonds          | Collect 60000 Emeralds in Canyon Clash |
  | 2   | Arena challenges ×30                 | Tribe Sign-In ×3           | Quick Patrol ×15             | Synthesize Runes ×20                   |
  | 3   | Diamond buys in the Grocery ×6       | Clear Secret Sanctuary ×3  | Send gifts to friends ×20    | Common Recruitment ×10                 |
  | 4   | Help Tribe members ×5                | Spend 300 Bread in Fishing | Clear the Land of Trials ×30 | Any purchase ×1 ($)                    |

- **Collect** (Nick, 2026-12-02; runner step `events` → `autumn_quest()`): the puzzle rewards, the
  Mystery Chest's free gift and Merchant Dora's free item. A finished piece = yellow tile with a red dot on its top-right corner → tap → Task popup `(n/N)` with a
  yellow **Claim Reward** where GO was `(540,1254)` → Congratulations (100 gems) → close on its "Tap anywhere to close"
  line; the piece then flips over (walked on Boudior, piece 4-1). **Stage gift** (walked on Cmajor + Kong 2026-12-04, column 2): a
  complete row/column lights its gift box with a red dot, sometimes only seconds after the last piece's claim → one tap
  on the box = Congratulations at once (no Claim button) → close; the runner looks at the board again when the Puzzle
  sub-tab still has a dot at the end. Never GO.
- **Sticky dots:** the Mystery Chest sub-tab dot stayed on Boudior after its gift (12-02 noon) but was gone on Bishop I
  that evening, where **Exchange Rewards** carried one (a row affordable; never exchanged), so the Autumn Quest hub tab and main-screen banner keep
  a dot → not leftovers; the runner judges the tab by the Puzzle sub-tab dot (seen with another sub-tab selected) and
  Dora's tile.
- **Mystery Chest:** Day 1–5 packs at $9.99 → never (buying all 5 gives the chest's prize). Gift icon top-left `(90,510)` with
  a red dot (≈ `(142,475)`) = free daily gift, **collected** (Nick, 2026-12-02; `autumn_quest()`): one tap → Congratulations →
  close; icon and dot go. **Prize choice** (free, changeable): the `+` / item on the chest `(540,749)` → "Please select the
  item you want": 1 Lv.6 Gem Choice Pack `(227,1030)`, 2 Restraining Stone, 3 Artifact Origin Stone, 4 Mythic Minted Coin,
  5 Eternal Starmark Choice Chest → green frame → **Save** `(540,1542)`. **Nick's pick: Lv.6 Gem Choice Pack** (2026-12-02, set
  on all). Once a Day pack is bought the tap only shows the prize's info (Cmajor).
- **Merchant Dora:** daily shop. Tile 1 **Free** `(164,1150)` (red dot) → popup "Gold Coin Pack (2h)" → green **Free**
  `(540,1204)` → Congratulations → tile shows Sold Out. Every other tile has a gem price (450–3375) → never.
- **Exchange Rewards:** event drops (leaf, pumpkin, ginkgo, carrot, wheat — from Patrol, Arena wins, Land of Trials,
  Canyon Clash, Secret Sanctuary, Puzzle Adventure) → **Exchange** rows. Exchange = consume → never ("Collect only").

## Events (red dots)

The 2–3 event banners top right of the main screen rotate and change (Wish Festival, 7777 Draws, Match Event,
Weekly Event, Pet Arena, Tribe Clash…). **Red dots only** (Nick, 2026-10-27): open a banner/tab only when it
shows a red dot (a glow/sparkle is not a red dot). Claim only **free** rewards (Claim / Free buttons); never a $
or gem price, never draw/spin with paid currency or event coins, never "Join" without a red dot.
**Collect only — never consume** (Nick, 2026-10-28): no Open All / draw / spin / open / use / exchange of any event
token, ticket, draw, coin or key, even free ones — just claim what's given. Back out
`(88,1812)` when no red dots are left.

- **Runner step `events`** (2026-10-28): hub tab red dots (box right-above each tab), Match Event milestones (Canyon Warrior `(160,320)`, Heroic Trial `(400,310)`, OCR'd Claim in the top row) and 7777's daily Claim; Wish Festival Sign-In/Gift and Weekly Event Free Benefits (2026-10-29: only yellow `Claim`/`Free` buttons); Pet Arena tab with a dot → MANUAL. Hub tabs at y=1840 **shift with the event set** — the runner finds them by label (Kong instance 2026-10-29: Wish 480, 7777 650, Match 815, Weekly 990). Sticky dots ignored: 7777 after its Claim, Wish Festival's Treasure Vault (coin draws). Hub dots are (255,0,74).
- **Event hub:** the 1st banner taps at ≈ `(896,340)` (y≈166–210 misses). Any banner opens the shared hub; use its
  bottom tabs (y≈1820–1850) instead of timing the rotation: Wish Festival `(300,1820)`, 7777 Draws `(648,1850)`,
  Match Event `(860,1850)`, Weekly Event `(1000,1850)`. Banners rotate between screenshots.
- **Pet Arena:** Pack `(88,370)` (dot ≈ `(132,318)`) → Free Pack Claim (20 gems, Limited 1; never the $ packs) → ✕
  `(972,236)`; Achievement `(88,690)` → one Claim `(866,606)` claims all. Runner claims both (Pack since 2026-11-03 —
  it was documented here but never scripted, so it went uncollected).
- **Golden Woods** (2026-11-03; runner `golden_woods()`): sub-tabs King's Treasury `(165,300)`, Exploration Quest
  `(412,300)`, Sign-In Rewards `(660,300)`, Woods Expedition `(908,300)`; each sub-tab's red dot ≈ 63 px right of
  it, y≈190. Collect: **Exploration Quest** (one yellow Claim claims every quest row → Treasury Keys), **Sign-In**
  (today's yellow Claim; "Continue to claim" = $8.99 Deluxe → never; its dot sticks after the free Claim → not a leftover, 2026-11-07), **Expedition gift** (icon top-left `(88,550)`,
  dot ≈ `(134,509)`, 20 gems). Never **King's Treasury** in `events()` (its "select the prize" dot
  sticks) — keys are spent by the runner step `treasury` right after `events` / the `treasury` skill (`scripts/treasury.py`, Nick 2026-11-09). Mapped on Knight I
  2026-11-09: 4×4 cards, 1 key per flip (Shuffle Cards itself is free); Grand Prize card → "obtained the Level Prize"
  popup → GO `(154,1408)` → Tip "proceed to the next level?" (old level's cards lost). Prize picker = ↻ under Level
  Prize `(154,1320)`: tiles in fixed order (3 starters, Level 3/5/7/10/15/20), locked ones labelled "Level N", label
  gone once unlocked; the list scrolls, green frame = selected; the pick carries over to later levels, Expedition **Draw** / Daily Pack ($). The hub tab's own dot sticks while keys are left.
- **Reward popups** ("Congratulations … Tap anywhere to close"): tap the **"Tap anywhere to close" line** — the popup
  centre is the reward icon and doesn't close it (`close_reward()`).
- **Main-screen banner dots** (`banner_dots()`, the events step's last check): **Storm Battlefield**'s dot is visit-only —
  nothing to claim (Rewards all ticked, ticket + = used video / 30 gems), it clears after opening the banner screen; the
  **Weekly Event** banner (named by its "4d 0h" timer) can keep a dot a few seconds after its hub claim (bishop1 +
  pawn1 2026-11-12). `events()` re-reads the dots once, then reports; it **never runs Storm again** (Nick, 2026-12-02;
  was: the storm step again on any leftover dot, since 11-26). Storm's dot (tickets back since its step) is not a leftover; the 2nd card rotates
  Storm / **Dragon Temple**, so a dot is named by whichever face showed (Tiger 2026-11-14). **Crystal
  Throne** (same slot as Tribe Clash) is skipped like Tribe Clash: its dot = the free Value Pack, claimed by the later
  `tribe_clash_packs` step. **Dragon Temple** (opens every few days; 2nd tab of the Storm screen) = a PvP ladder: Challenge
  the players ranked just above you, tickets top-left (bishop1 6), "Reward for 100 place". **Unmapped, not in the dailies
  — ask Nick.** Its dot (`banner Dragon Temple`, or `banner Unlocks in …` for its timer face) and a bare timer dot (`banner 18h23m`, `banner 3d 17h`) are **not reported** (Nick 2026-11-29). Its dot stays while tickets are left (bishop1 2026-11-14 → MANUAL); Knight II's cleared on a visit.
  Each face has its own dot, so `banner_dots()` reads frames for 8 s, not one; a dot counts only when 2 frames in a row show it (a card sliding by drags its art's red through the box for one frame — Knight I 2026-11-26, Dragon Temple → `banner Opens in 23h20m`).
  Step line (Nick 2026-11-14: report only what's wrong): `OK events: no red dot left` / `MANUAL red dots left: [...]`;
  the claims go to an indented `claimed: …` log line.
- **Unknown hub tab with a red dot** → the runner reports `MANUAL … unmapped tab <label>` (Golden Woods went
  uncollected on every account until 2026-11-03 because unknown tabs were invisible) → map it here + in `events()`.
- **Wish Festival:** Sign-In ≈ `(876,1500–1560)` → today's Claim `(862,1498)`; Gift `(270,1600–1660)` → Free Pack
  `(866,912)` ×2 (Limited: 2), close ✕ `(966,190)`. Treasure Vault = event-coin draws → skip.
- **7777 Draws:** daily Claim `(540,1606)` (collects 30 draws; shows a 30-hero-card result, cards flipping one by one for ~20 s, then **Confirm** `(540,1748)`; the runner polls ≤ 40 s; before Confirm it saves `7777_result.png` and OCRs the cards: a **red** card with a 20-fragment count = Mythic hero → `7777: MYTHIC hero (red, 20 fragments)` log line → dailies highlights, Nick 2026-11-23; 20 alone = any whole hero drawn — Kong's orange Legend was flagged 11-23) — then stop: **never Open All** / draw (Nick, 2026-10-28:
  collect only). Never "Again" / "claim one more time" — its red dot stays when all daily claims are ticked.
- **Match Event:** Heroic Trial sub-tab `(400,190)` and **Canyon Warrior** tab — free point milestones, Claim
  ≈ `(896,1024)`. The top Claim rolls to the next row after each claim: repeat while pixel `(820,1024)` is yellow
  (255,182,16), dismiss `(300,200)` between taps.
- **Weekly Event / Hero Recruit:** Pet Shop / Recruit Store sub-tab `(410,240)` → Free Benefits `(896,1024)`;
  weekly merchant free 200.
  **Artifact Wish** week (1st sub-tab; mapped on pawn2 2026-11-15): point milestones "Earn N Points in total", bar
  `X/N`, 5 reward rounds ("Current reward round: 1/5"). A reached row has no ✓ on its 3 reward icons (claimed rows
  do; locked rows look the same as reached ones — judge by `X ≥ N`) → tap its first icon (`(622,1612)` for the
  bottom row) → Congratulations → the round goes up and the bars restart. Free, collect-only. **Not scripted**: the
  runner only does the Wish Merchant Free Benefits, so a reached milestone shows as `MANUAL … weekly_event`.
- **Limited Recruitment** (cycle event, mapped on Tiger 2026-11-10; runner `limited_recruitment()`): hub tab
  "Limited Recruitment", 4 sub-tabs at y≈280: Limited Recruitment `(165)`, Hero Trial `(412)`, Training Program `(660)`,
  Limited Merchant `(908)`. **Hero Trial** = free, unlimited boss fight; daily chests (100k/200k/400k/600k/800k at
  x 280/452/624/796/968, y 1356, dot ≈36 px right-above) by single highest damage, reset 5 AM; Challenge `(540,1620)`
  (dot ≈ `(696,1572)` until fought) → lineup screen (preset filled) → Start `(540,1810)` → result → Confirm `(540,1226)`
  (Tiger: 324M, all 5 chests in one fight). **Limited Merchant**: Free Recruit Pack (10 tickets, Limited 1) → yellow Free.
  Never: Recruit 1/10 (spends the tickets — collect only), Training Program and the Merchant's $ packs.
- **6-floor event** (Nick's name, 2026-11-20; non-weekly; this time hub tab **"Joyful Holiday"**, 12 days, mapped on
  Cmajor 2026-11-20; runner `six_floor()`, tab OCR reads Joyful/Jovful/Jöyful → `^J\w{2,3}ful`). A list of 5 cards, opened
  by their title (+60 px): Wish Summon, Ruin Challenge, Holiday Exchange, then Sign In | Gift Box side by side. Each
  card's red dot sits on its top-right corner, ~62 px above the title. Every popup closes with ✕ `(978,192)`.
  - **Sign In** → "Sign-in Reward": 7+ day rows (Wish tokens, Paper Planes, 100 gems) → today's yellow **Claim** (from Day 6 its row is below the 5 visible ones: slow drag `540,1400 → 540,1000`, 1.6 s, first — Kong 2026-11-25);
    **Holiday Gift** chest top-left (dot ≈ `(370,330)`) → tap `(280,400)` → one-time **Free** pack (1000 gems, 8888
    ore, 10 Paper Planes, 1 potion), then the chest shows "Claimed".
  - **Gift Box** → "Holiday Pack": **Free Benefit Gift Box** yellow Claim (Limited 1, daily reset) → Sold Out. Never
    the $4.99 / $19.99 rows.
  - **Ruin Challenge** → "Challenge" popup, Stage N + reward (Wish token, Paper Plane, stars, gold). **Challenge**
    `(540,1616)` → lineup (empty on the first fight → Quick Deploy `(986,1800)`; kept after) → Start `(540,1810)` →
    Victory → next stage opens. Free, no tickets. 2026-11-20: stages 1–5 won (Cmajor), then "Stage Cleared" (no
    Challenge button) = done for now.
  - **Wish Summon** = Wish Lobby: pick a **Dream Hero** (Select Hero → grid of Mythic heroes → Save), then roll with
    Wish tokens (count top right; Cmajor 11 on day 1). Each wish = a reward; 60 wishes guarantee the Wish Hero (2.5%
    each); 0.1% Abyssal Queen – Moonlit Phantom skin. Its dot (on Select Hero) stays until a hero is picked.
    No tokens → gems: Wish x1 240, x10 2280. Rules (Description, read on Cmajor 2026-11-25): Paper Plane ×10 3%,
    ×5 5%, ×3 12% = 0.91 planes a wish (~9 per x10); the other 80% is materials / gems / the hero.
    **Not done** — Nick 2026-11-20: don't pick or roll yet.
  - **Holiday Exchange** = the 6 floors: Paper Planes (expire at the event end; Cmajor 18) buy one item; redeeming
    any item of a floor unlocks the next. Prices: F1 5/5/5 (2500 ore, 3000 stars, 250K gold), F2 15/12/15, F3
    28/30/25, F4 60/60/60, F5 70/80/75, F6 500/120/200. **Not done** — Nick 2026-11-20: leave for now (he decides).
  - The hub tab's dot stays while Wish Summon isn't picked → `events()` judges this tab by the 3 collect cards' dots
    (`six_floor <card> dot` in MANUAL), not the tab dot.
- **Tribe events** = the **3rd** right-column banner (under Match/Weekly Event and Storm Battlefield): Floating Realm,
  Tribe Clash or Crystal Throne — one at a time, never overlapping (Nick, 2026-11-07). Runner step `tribe_clash_packs` claims the
  Tribe Clash / Crystal Throne free pack; Floating Realm packs = `floating_realm_packs`.
- **Tribe Clash** banner `(880,624)` → Pack `(976–994,1630)` → Free `(866,934)` (20 gems, 1/day). Not on the **Claim day** (Fri of a Tribe Clash week): Pack doesn't open, the step skips by date without opening the event (Nick, 2026-11-13); Floating Realm packs only in its own week (no banner → skip). **Never its
  Treasures or "Enter"** (Nick, 2026-10-27). Its red dot can persist with nothing claimable.
- **Tribe Clash rules** (in-game ?, read on Cmajor 2026-11-10; nothing automated beyond Pack + Guess):
  - Cross-region; top 64 tribes by total power (sum of members' best-ever power) qualify, plus ≥ 2500 tribe medals in
    7 days. Every 2 weeks: Preparation Mon → Battle Tue/Wed/Thu 10:00–22:00 UTC (rounds 1–3) → Claim Fri. Roster and
    donations lock at 09:50 UTC on each battle day.
  - Rounds: Beginner → Intermediate → Advanced battlefield; each group's top-damage tribe advances. Tribe damage =
    member damage × (1 + remaining castle HP % × 1.5); after the castle falls, member damage stops counting. Points per
    group place (1st/2nd/3rd/4/5–6/7–9/10–16): Beginner 1200/1000/800/600/400/200/100, Intermediate ×1.4,
    Advanced 3550…1700. Tribe rank = points over 3 rounds.
  - Attacks use the **Arena defense lineup** automatically; damage = its attack power. 1 Stamina per attack (reset to 5
    each round, regenerates); then Siege Tokens (after 25 tokens in a round, each attack costs one more). One attack
    defeats ≤ 3 players. Each attack gives Treasure Keys → Chieftain's Treasure (9 layers × 9 cards, major prize moves
    you a layer down; keys are taken back for gold at the end). "Ashes of Ao" summons a Phoenix (damage capped at the
    target's remaining HP).
  - **Build** `(976,1480)` = Castle Construction (Lv 55, HP +216% on Peakaboo): Basic Donate costs 30 000 gold, EXP +2,
    5 a day, has a reward roll; Advanced Donate costs 1 item, unlimited. Tabs: Defense Members / Member Damage.
  - Personal reward = total damage over 3 rounds (> 0 needed); tribe and personal rewards come by mail 30 min after the end
    (don't leave the tribe). Guess opens before round 3. Packs are sold in Preparation and Battle only.
  - Allies (`accounts/allies.txt`) are never attacked. Map the target choice on the Enter screen before scripting attacks.
  - **Who is in which group:** Schedule → Group Details; the 64 tribes with their server numbers are in
    `docs/tc-tribes.md` (read 2026-11-26).
  - **Enter** `(540,1476)` (mapped on Cmajor 2026-11-10) → battle map: the group's castles, each `S<server> <tribe>` + rank
    badge + level + HP %; top left = our castle (HP, rank), "The top 8 tribes will advance this round"; Ranking / Battle
    Report / Guide / Summon Phoenix at the bottom. Tap a castle (≈150 px above its label) → attack screen: our lineup vs
    the target tribe's current defender, **Attack** `(540,1430)`, `Free Attempts: n/15` (+1/hour) under it → result
    "Congratulations, You dealt <our attack power> damage", Tap anywhere `(540,1700)` → back on the attack screen.
    At 0 free attempts the counter shows the Siege Token icon `held/cost` (Cmajor 8/1): not used without Nick's OK.
    Back `(92,1810)` ×2 → main.
  - **`D=<serial> scripts/tc.py`** (Nick 2026-11-10 "tc"; accounts = `scripts/accounts.py tc`): main → Enter → the first
    castle on screen that is not ours, not an ally and not Destroyed (Nick: no ranking, "just pick one"; the map is
    swiped around if none shows) → Attack until Free Attempts 0 → main → **Treasure** (`clash_treasure.py`, last step, Nick 2026-11-11) → main. Never Siege Tokens. Live on 7 accounts 11-10.
    **`scripts/tc.py <tribe>`** (Nick 2026-11-12 "tc olympus"): a castle whose label line has that name (allies still
    never); **not on the map → any castle that is not an ally** (Nick). Tiger / Boudior / Kratos are S221 Vie Gang (another
    group, no Olympus), the rest S201. Live 11-12: 9 accounts × 6 on S251 TheOlympus, Tiger + Boudior fell back to S126.
    **Scheduled:** `scripts/fr_all.sh` (launchd Wed/Thu/Fri 04:30 local = Tue/Wed/Thu 21:30 UTC) runs `tc.py` on every
    `tc` account in tc weeks and `realm.py` in fr weeks (alternating weekly, Nick 2026-11-10).
    **A target for the next scheduled round** (Nick 2026-11-26 "note for next tc schedule: use attacks on rogue"): the
    tribe name in `accounts/tc_next_target.txt` → that round runs `tc.py <tribe>` on every account, then the file is
    removed (one round only).
  - Possible daily step, not agreed: Basic Donate (gold).

## Floating Realm Guess

Nick names 3 tribes (1st, 2nd, 3rd; shorthand is fine: "ace purple kitchen" → ACE, PurpleGang, TheKitchen) — never pick
them yourself. **`D=<serial> scripts/realm_guess.py <1st> <2nd> <3rd>`** per account, in parallel, each in its own cwd
(exit 1 → `v_realm_guess.png` there). Mapped on pawn1 2026-11-05, ran on 8 accounts the same day.

- Entry: main-screen **Floating Realm** banner (polled 15 s, it loads late) → event screen; a **Match Result** ranking
  popup can sit over it (5 of 9 accounts) → "Tap anywhere to close" `(540,1486)` → **Guess** (dice, bottom right
  `(987,1826)`; the label OCRs at `(987,1876)`) → the same dialog as the Tribe Clash Guess: 3 banners (slot 1 red centre
  filled first, then 2 blue left, 3 purple right), tiles with the name under the icon, **Save** `(540,1656)`, ✕ `(974,224)`.
- The tile list **scrolls**: 16 tribes, 4 per row, row pitch ≈375 px. One slow swipe of 2 rows = one page (Nick
  2026-11-05: 2 rows at a time); the script scrolls to the top, then a page at a time, until the name shows.
- Existing guesses → cleared first by tapping their tiles in the list (Tribe Clash rule); the picked name must show
  in its banner band (y 280–760) before the next pick. Ends on the main screen.

## Tribe Clash Treasure (Chieftain's Treasure) — mapped on Kong 2026-11-11

**Script: `D=<serial> scripts/clash_treasure.py`** (main or Tribe Clash screen) — also the last step of `tc.py` (Nick 2026-11-11),
which backs out of the battle map only as far as the Tribe Clash screen for it (Enter + Guess on screen), not to main
and the banner again (Nick 2026-11-26).
Tribe Clash screen (main banner) → **Treasure** `(980,1300)` (red dot = keys to spend). Keys only, no gems.

- 9 chests per floor (3×3: x 230/540/850, y 830/1140/1450); counter at the bottom `keys/cost` (Floor N = N keys per chest,
  1 … 9 — APK table `siegeBoxCosts`; Floors 1–2 seen live; floor header "Floor N" at y≈525). One chest holds the **Grand Prize** ("Congratulations … grand prize",
  tap the top edge `(540,60)` to close); its slot then turns into a **portal**.
- **Take the portal as soon as it shows** (Nick 2026-11-11: "when found next floor, go to next floor"), leaving the
  floor's unopened chests — its Tip says they're lost (Confirm `(540,1160)`, tick "Do not remind me today" `(320,1340)`
  first). Every 9 floors = a cycle.
- Closed chest = orange lid `(x,y-60)` ≈ (255,130,90) + dark keyhole `(x,y-20)` ≈ (82,28,8); only those are tapped.
  Tapping an opened chest shows an item card → top edge `(540,60)` closes it — but with no popup open that tap closes
  the whole Treasure dialog. The reveal hides the key counter ~1 s and a reward toast covers the "Floor N" header: poll.

## Crystal Throne Guess

Finals only ("Remaining guessing time" under the dialog). Nick names 3 tribes (1st, 2nd, 3rd), never pick them yourself.
**`D=<serial> scripts/ct_guess.py <1st> <2nd> <3rd>`** per account, in parallel, each in its own cwd (exit 1 →
`v_ct_guess.png` there). Free, no gems. Mapped on Cmajor and live-tested on Kong on 2026-11-30, then ran on 15 accounts.

- Entry: main-screen **Crystal Throne** banner → hub bottom bar **Guessing** `(840,1820)` → the Tribe Clash Guess dialog
  (`clash_guess.pick`: clear, pick, Save `(540,1656)`, ✕ `(972,222)`); ends on the CT hub.
- Picks already saved as asked → closed as they are (`saved (already)`).

## Tribe Clash Guess

Schedule (Nick, 2026-11-07): same cycle as Floating Realm — every 2 weeks, Preparation Mon → Battle Tue/Wed/Thu →
Claim Fri. Alternate weeks to Floating Realm (logs: tc week of 10-26, fr week of 11-02 → tc 11-09, 11-23; fr 11-16, 11-30).
Crystal Throne (monthly, Saturdays) shows in the same main-screen banner slot.

Nick names 3 tribes each time (1st, 2nd, 3rd) — never pick them yourself. **`D=<serial> scripts/clash_guess.py <1st> <2nd> <3rd>`**
from the main screen or the Tribe Clash screen (names case/space-insensitive, e.g. `"dragon slayers" potato "purple gang"`).
Free, no gems. Only open while "Remaining guessing time" runs (on Battle days).

- Entry: main-screen **Tribe Clash** banner → **Guess** (dice, bottom right ≈ `(989,1825)`; the label still OCRs under the
  open dialog — a tap there closes it). Dialog: slots 2 / **1** / 3 left→middle→right (`(236,520)` `(538,490)` `(840,520)`),
  slot names OCR at y≈595; 8 tribe tiles (4×2), tap the icon ≈100 px above the name. A pick fills the selected slot
  and moves the selection 1→2→3. **Save** `(540,1656)` (green once all 3 are set; OCR can't read it), no toast →
  close ✕ `(972,222)` (no reopen check, Nick 2026-10-29). Exit 1 → `v_clash_guess.png`.
- **Guesses already there → clear them and start from scratch** (Nick, 2026-10-29): tap the picked tile _in the list_
  to remove it (tapping the slot does nothing). The script does this.
- **No unguessing:** clearing all 3 slots + Save does not stick — reopen shows the old picks (Kong 2026-10-29).
- **Scrolling list** (Nick 2026-11-05, shared with the Floating Realm Guess): a tribe not on screen → the script scrolls
  to the top, then one page = 2 rows per held 2 s drag (row pitch ≈375 px) until it shows. Tribe Clash 2026-11-26: 16 tribes,
  Mystic on page 2; a drag must **start inside the list** (y 850–1450) — from y 700 or 1550 the list doesn't move.
  Picks can only be replaced with 3 new ones.

## Daily Mission (claim all + activity chests) — Nick, 2026-10-27/28

Last step of `/catch-up` (then a final Fishing order claim). **Only if there's a red dot** (Nick, 2026-10-28):
no red dot on the side-menu icon / **Mission** entry → skip, nothing to claim.
**Verified on Kong 2026-10-28 (`daily.py … daily_mission`):** menu dot ≈ `(1040,1580)`; tap the Mission **icon** ≈ `(820,1380)`
— its label doesn't react; top Claim ≈ `(860,672)`; reachable chests glow (above labels at y≈510); dismiss on the
title `(540,240)` — `(540,120)` is outside the dialog and closes it; Weekly tab dot ≈ `(976,1630)`; Daily opens selected.

1. Main screen → list icon with red dot near the Tribe-chat strip ≈ `(990,1630)` → side menu (Settings, Notice,
   E-mail, Lobby, Grocery, **Mission**, Friends, Backpack) → **Mission** ≈ `(800,1360)`. Close ✕ `(972,238)`.
   Tabs at the bottom of the popup: **Daily** ≈ `(297,1693)`, **Weekly** ≈ `(779,1693)` (estimated from a
   screenshot, verify on first use); a red dot on a tab's top-right corner = something to claim there.
2. Do **both tabs, always** (Daily, then Weekly) — never gate the Weekly tab on its red dot: the daily chest reward popup
   dims the tab bar and the dot with it, which skipped the Weekly tab on every account on 2026-11-04 (Nick found 4
   unclaimed rows on Aminor). Close every "Tap anywhere to close" popup before tapping a tab. On each:
   - Tap **one** yellow **Claim** row — it claims all rows (confirmed on 5 accounts).
     Never tap **GO** (it navigates to the mission, e.g. Grocery diamond purchase / Statue upgrade).
   - **Never scroll**: claimable rows always sort to the top. Top row is GO / grey ✓ → that list is done.
   - Top bar activity chests (Daily: **40 / 80 / 120 / 160** points; Weekly: **45 / 90 / 135 / 180**): tap **one**
     reachable (glowing, no ✓) chest — it claims all reachable ones; dismiss the reward. All ✓ = done.
3. **Evidence before leaving** (`daily_mission` does it): no yellow Claim in the top row of either tab and **no red dot on
   either tab** — the selected tab hides its own dot, so read Daily's dot from the Weekly tab, switch, read Weekly's
   (≈ `(972,1636)`). A dot left → MANUAL with a screenshot, not OK. Report per tab each chest still unclaimable and the points.

**The 18 daily rows** (10 points each; 160 = 16 rows) — every row is scripted except **Upgrade Statue** and **Purchase
with Diamonds in Grocery** (Nick, 2026-11-03), so a full runner pass must reach **160**; anything less = a step failed
or was skipped → find it. Rows → step: Stage → `stage`; Leveled-up any Hero + Enhanced Equipment → `hero`; Speed
Patrol + Claimed Patrol Rewards ×2 → `patrol` / `patrol_claim`; Recruitment ×2 + Artifact Wishing → `recruit`; Land
of Trials → `trials`; Match Challenges ×3 → `arena`; Tribe Trial → `tribe`; Canyon Clash → `canyon` (closed Mon
daytime); Won 1 wave at Secret Sanctuary → `sanctuary`; Synthesized Runes → `rune`; 10 Bread in Fishing → `fishing`;
Gate of Darkness → `gate`; Challenged the Tower → `tower` (incl. the chest-level Claim Reward).

## Weekly Missions (Sunday pass) — mapped on Kong 2026-11-08, device coords

`weekly_skip_until: YYYY-MM-DD` in an account file = both Sunday steps (`weekly_review`, `weekly`) say `SKIP weekly off until …` before that game day (Pawn II until 2026-12-07 — Nick 2026-12-05); the Daily Mission step still claims its Weekly tab.

The Mission popup's **Weekly** tab (same popup as Daily Mission, tab `(778,1688)`): 22 rows × 10 points, chests 45 / 90 /
135 / 180. `accounts/weekly.yaml` = Nick's list, priority top-down, `do: false` = never. Rows 7–22 are the daily routine
scaled up; the four rows nothing else produces:

1. **Level Up Honor 2 time(s)** — ☰ `(994,1625)` → **Lobby** (icon left of the "Lobby" label, ≈ `(800,1020)`; find the
   label by OCR like Mission) → _Team Lobby_, **Honor Bonus** block: "Judge" Level 171/200, progress 0/100, each
   **Upgrade** `(380,1808)` costs **15 000 gold + 1 medal** (blue icon; Kong 9132k gold, 1297 medals), **Upgrade Lv.1**
   `(724,1808)` = the bulk version (never, it spends the lot). `?` `(100,1144)` = stat list only. Open: whether one Upgrade
   tap = 1 "time" (likely) — read the row before/after on first use.
2. **Upgrade Statue 5 time(s)** — bottom bar **Hero** `(274,1780)` → **Statue** tab `(635,1848)` → **Level Up** `(540,1589)`
   while the _Power Required_ bar is full (Kong 248509/149931 = one level available; the bar refills from hero battle power
   growth). **Full = the bar's colour, never its numbers** (Nick 2026-11-22): right end `(950,1468)` yellow/orange =
   full, dark blue `(49,57,90)` = not; Vision garbles the numbers (`7/6224`, `\` for `/`) and stopped 3 of 5 accounts short. No gold/gem icon on the screen. **Bless** `(835,604)` = Statue Blessings (`do: false`), Bonus `(989,419)`,
   Constellation `(116,1111)` — leave alone.
3. **Consumed 50 Lucky Star(s) in Fishing** — Lucky Star is a **bait**: Fishing `(624,1780)` → **Bait** `(986,1459)` → 2×4 grid
   (row y 1120 / 1340, x 198 / 426 / 654 / 908): tile 3 = **Lucky Star** `(654,1120)` (Kong 1474; bonus Scavenge 51.2 % +
   Mastery 51.2 %, Shrimp Bait = Mastery 128 %) → **Swap** `(539,1557)` → the fishing screen shows the bait count next to Auto.
   Auto fishing then consumes one per cast (1 bread each, bread 100 cap) → 50 casts = the row. Never buy bait (Shop: 5 for
   40 gems). **Scripts never swap the bait** (Nick, 2026-11-29): this row is Nick's, by hand — a needed row = `MANUAL`.
4. **Draw Treasure 10 time(s)** — Recruit `(96,1810)` → **Treasure** tab by its icon `(976,1800)` (the label `(974,1856)` does
   nothing) → _Treasure Blind Box_: **Draw x1** `(330,1220)` = **2000 Lucky Coins**, **Draw x10** `(770,1220)` = 18 800;
   balance top-left (Kong 93 640), points `130/150` → a random Mythic Treasure. Lucky Coins only (no gems). Open: whether
   Draw x10 counts 10 for the row — check the row before/after on first use; the balance must cover the price on screen.

**Sunday catch-up: `weekly_review` runs FIRST** (Nick, 2026-11-08: "review the weekly missions first"; Sunday = the **game day**, which runs until 12:00 local Monday — `daily.py` checks `GAME_DAY.weekday()`, not the clock, since the 06:30 Monday catch-up of 2026-11-09): reads the Weekly tab and decides whether the Lucky Star row is needed — Nick 2026-11-16: read only **missions still needed** (`(180 − points) / 10`) and **which rows are still doable** → stars only when the doable rows fall short by exactly the Lucky Star row (doable < needed ≤ doable + 1). Stars that can't reach 180 are a waste: 160/170 open no chest (45/90/135/180) — Kratos/pawn1 150 on 11-15. **Once the dailies' `weekly` step ran that game day, its leftover rows don't count** (no catch-up step does them; Nick 2026-11-16) → stars whenever the row is open and points < 180. The decision is the day's plan (`/tmp/miniheroes-state/<acct>-<game day>.weekly_plan`: `stars` / `nostars`). **`stars` → that day's fishing steps skip (`MANUAL`) and leave the fishing to Nick** (Nick, 2026-11-29: no bait swaps by scripts). The evening `weekly` step reports the row `MANUAL` if the account is still under 180 after its other actions and claims.

**Runner step `weekly`** (Sundays only, after `daily_mission`, in the Mission popup that step leaves open — one visit for read, claims and the points re-read, closed only to go and do a row, Nick 2026-11-26; alone: `daily.py <acct> weekly`): reads the Weekly tab (points + every row), then walks `accounts/weekly.yaml` top-down while under 180: **Draw x10** (Lucky Coins on screen ≥ price), **Honor Upgrade** ×need (gold + medal on screen ≥ cost), **Artifact Wishes** (Free + star Wishes, never the 280-gem button — the row has no daily cap, Nick 2026-11-08); then the Daily Mission claims; still under 180 → **Statue Level Up** (last resort) and claim again; the **Lucky Star** row still open → `MANUAL`, left for Nick (no bait swap, 2026-11-29). Rows the daily steps produce (Sanctuary, Canyon, Gate, …) are daily-capped → listed as `short`. First live run 2026-11-08: Kong 170 → 180 (Treasure x10, Honor ×2), Cmajor 170 (only Lucky Stars 0/50 left).

Skipped by Nick (`do: false`): Advanced Recruitment ×30, Purchase with Diamonds in Grocery ×5, Statue Blessings, Ascend ×5.

## Pet Arena (join + Auto Deploy)

**Only open Mon, Tue, Wed** — skip on other days. Run it first in the dailies. **Scripted: `daily.py <acct> pet_arena`**
(2026-11-02; checks/sets sprites + order + check boxes, `per_pet` → MANUAL); steps below = its fallback.
Added by Nick 2026-10-26. Strategy per account (`missions.pet_arena`): **all accounts Random Selection, 2 sprites; Kong 1 sprite** (Nick, 2026-11-18; 1 sprite from 11-11, 2 sprites from 11-03 — before that
High to Low / 4 except Cmajor). The game's own default is 4 / High to Low, so each account's first run changes both dropdowns once.

- **Be fast, touch only what's wrong** (Nick, 2026-11-03): the arena is busy right after the reset. 4 sprites / High to
  Low is the game's default and it keeps the dialog settings — if the dialog already shows the expected values, don't
  open a dropdown, just Start. **No free attempts left** ("Not enough free deployment attempts" after Start, or "attempts
  used up" on Join) **= done for the day**, however it got done. The top-left ticket counter is NOT the free attempts
  (it read 0 on accounts that could still Start).
- **A game restart cancels Auto Deploy** (Nick, 2026-12-02): after any reload on Mon–Wed (`boot.sh`, a runner's relaunch after a
  stuck ad / crash) join and start Auto Deploy again at once: `daily.py <acct> --force pet_arena` (`--force`: `pet_arena` is a
  once-a-day step). Also when the run itself was told to skip Pet Arena.
- **Reading the arena** (traced 2026-11-03): pool = "Participating Pet: N/64" → N < 64 = open (decide on the count —
  the "X has deployed Y" ticker often hides the "Auto Deploy" label); a fight = only the "N Arena" header + a bar.
  Back from the pool goes straight to the Join screen (no dialog); only a fight asks "Exit this match?".
  A fight can start between Join and the Auto Deploy tap → the dialog never opens → exit, Join again.
  Don't re-tap Join while the arena loads: the spot lands on the pool's big **Deploy** button (manual deploy panel).
- The sprites value is a lone digit: OCR misses it on some frames — read the settled dialog, retry on an enlarged crop.
- **Manual deploy** (Nick, 2026-11-11: Auto Deploy says no free attempts but the day isn't at +40 — Knight I/Chien Than/bishop1/pawn1
  +39, Knight II +38): the pool's big **Deploy** `(540,1640)` → panel of own pets. Free attempts are **per pet**: a card with
  **Free Attempts: N** under it deploys free (they sort first); the others show a ticket `1/0` — never those, never the
  ticket **+** (buys). Tap the card (green frame = selected, one at a time) → **Deploy** `(540,1806)` → the card gets a ✓,
  "Available for deployment this round: k/4" (our own pets this round) goes +1 — not the pool count, others deploy too.
  `pet_check` → `pet_manual()` does it when Auto Deploy is out of attempts. The deployments count only rises when the round ends.
- **Cap 64 pets per arena** (Nick, 2026-11-02): at 64/64 the fight starts and you can't deploy until it ends —
  back arrow → "Exit this match?" Confirm ends it sooner, then Join again.
- The **"Champion" popup** ("Result of this round" / "Match Details") is the round result, not last season's: it pops
  after every round, so don't wait around in the arena — Start, then leave. Auto Deploy keeps running off-screen.
- Dropdowns open upward: sprites `(700,454)` → options 1–4 at y≈136/212/286/360; order `(700,620)` → High to Low /
  Low to High / Random Selection at y≈398/474/541 (x≈700). Check boxes `(898, 620/900/1210/1376)`.

1. Main screen → event hub `(896,340)` (the banner rotates; any banner opens the hub) → bottom tab **Pet Arena** —
   find it by label: the tabs shift with the events (≈`(310,1840)` on 2026-11-03), and its red dot hides "Pet" from
   OCR, so match "Arena" → **Join** `(540,1528)`. _Champion_ round popup ✕ `(972,548)` — it reopens a few s later,
   so open Auto Deploy right after closing it.
2. **Auto Deploy** `(956,1640)` → _Auto Deploy_ dialog:
   - **Deployed Sprite per Battle** = config `sprites` (4).
   - Strategy `stamina_order`: tick **Deploy by Stamina Order** (right checkbox) and set its dropdown to
     config `order` (**High to Low**; options High to Low / Low to High / Random Selection). The per-pet
     rows (Pet 1–4 rarity + stamina) stay unticked.
   - Strategy `per_pet`: untick the stamina row, tick the Pet 1–4 block, and set each Pet row's rarity +
     stamina dropdowns from config `pets` (only the first `sprites` rows are used). E.g. Cmajor: 2 sprites,
     Pet 1 = Eternal + Highest Stamina, Pet 2 = Eternal + Lowest Stamina.
   - Keep **Auto-Stop when free attempts are used up** ✓ and **If available slots < set amount…** ✓.
3. **Start** `(540,1570)` → "Auto Deploying" shows. Leave it running. Never buy attempts. Dialog ✕ `(938,282)`;
   back from the pool → Join screen; from a fight → "Exit this match?" → Confirm `(760,1162)`.

## Canyon Clash (Tribe group)

Added by Nick 2026-10-26; mapped on Cmajor via ADB (device coords).

**Season: opens Monday 17:00, closes the next Monday 06:00** (in-game rules: Monday 10:00 → Sunday 23:00 UTC). So Tue–Sun it's part of the normal dailies; on
**Monday** it's closed until 17:00 — do it in a separate run after 17:00 instead
(e.g. `/catch-up`, which does Storm + Canyon). If it's locked on screen ("Tribe Clash: Unlocks in …"), skip.
The main-screen "Tribe Clash" banner countdown is not Canyon's — check inside the Tribe screen.
**Monday morning (truce, 06:00–17:00) — leftover Points Rewards** (Nick, 2026-11-30): a tier the season's last spot reached
after the last claim stays on the Tribe screen's Canyon Clash card: gift icon `(948,1168)` with a red dot → the same Points Reward
panel → Claim Reward while lit → ✕ `(972,240)`. `daily.py`'s `canyon` step does it in that window (Kong 82,479: 80k tier claimed by hand 11-30).

Entry: main screen → **Tribe** `(448,1780)` → **Canyon Clash** card `(540,1090)` → vertical map (scroll with
`input swipe 540 1500 540 600 600`). Header shows your current spot ("Unoccupied" or e.g. "Silver Battlefield",
Occ. Time, Occ. Gains) and **Attempts N** (5 on Cmajor; never tap `+`, buys more).

Map, top → bottom: player-held spots (green dome = shield), then **Gold Sentinel** spots (white/gold platforms,
~60K CP NPCs), then **Silver Sentinel** spots (purple platforms = the "purple 9/m" spots: 9/min + 1 medal/h,
~41–44K CP NPCs). Glory spots are presumably above/among the top ones. Truly **empty** platforms (no occupant at
all) also appear — just below the Gold rows, in the Silver Sentinel rows, next to your own spot — prefer those
first; otherwise a Sentinel-held spot (no player) counts as free — beat it to take it. Occupant names: **blue**
name background = tribe member, **purple** = not in our tribe; your own spot shows a **green** name. A Sentinel's plate is slate `(64,64,144)` and its CP has no `k` (`57918`) — not a tribemate (Tiger 2026-11-25).

**Empty or non-tribe, both fine** (Nick, 2026-11-23 — replaces 2026-11-16's "empty first, attack only when nothing is empty"): take the
first spot by the day's rule that is empty (occupy) or held by a Sentinel / non-tribe player (attack) — no hunt for an empty one.
Silver (purple-platform) spots: consider **only the first 10** from the top (Nick, 2026-10-26) — ignore
silver spots further down. Spots change while you scroll and fill within seconds when several workers run —
re-screenshot before tapping and re-check the popup's name before confirming.

Empty platform: tap it (wait for map scroll inertia to stop first, or the tap misses) → popup "About to occupy
the empty <Type> Battlefield — costs no challenge attempts" → **Occupy** `(744,1340)` → wait ~3–5 s: if you already held a spot, a _Resource_ popup ("you left the old
Battlefield", gains from it) appears → **Confirm** `(540,1460)`. Moving to an empty spot is free, so it's fine to
move later — but pick the empty spot first anyway (saves an attempt).
**Read the popup text before confirming:** "About to challenge <Tribe> <name>'s …" means it isn't empty — if it's
your own tribe, **Cancel** (Chien Than 2026-10-28: a platform looked empty but was tribemate B.VN.'s). Spots can
also fill between screenshot and tap (another helper of ours — Knight II/Kong raced for one — or an NPC Sentinel).
The map opens scrolled to your current area.

Taking a spot: tap the spot → popup "<Type> Battlefield", Occ. Gains, "Use 1 challenge attempt" → **Challenge**
`(742,1334)` (Cancel `(336,1334)`) → lineup (top 5 pre-selected, keep) → **Start** `(540,1808)` → battle ~10–45 s
(poll; it may return straight to the map with no Victory screen — check the header) → _Victory_ → tap the TOP `(540,150)` — never `(540,1500)`: it hits the map behind and chained 4 extra Sentinel fights, all 5 attempts gone (Kong 2026-11-02); confirm Attempts −1 exactly.
After Occupy/Victory the header can keep showing the old spot — back out to Tribe and re-enter to confirm
(your name in green on the new platform).

**`scripts/canyon.py <account>`** (runner step `canyon`, 2026-10-28) does this for EMPTY platforms: disc with no name label, popup text "occupy the empty" checked before Occupy, waits for map inertia. No empty spot → exit 2 → helper (attack choice: a Sentinel, else a non-tribe player).
**Take a new spot every run, even if you already hold one** (Nick, 2026-10-27) — a held spot doesn't count as
done. Pick by the rules below; done once the header shows the newly taken spot. Never spend gems on attempts.

- **Empty or non-tribe, whichever comes first** (Nick, 2026-11-23; was 2026-11-16's empty first): an empty platform,
  a Sentinel or a player who isn't in our tribe are all fine to take. Never a tribemate (blue
  name) or one of Nick's own accounts — Cancel on the popup. Nothing attackable → skip and report.
- **Mon–Thu** (not on a `highest` account — see below)**:** take a **purple (9/m) spot**. Prefer an **empty** one, else beat a Silver Sentinel.
- **Fri–Sun** (Friday too since Nick 2026-11-08, was Sat–Sun)**:** take a **Glory** or **Gold** spot if one is empty or Sentinel-held, else a **purple/silver** one
  (empty first, else a Silver Sentinel).
- **Purple enough → purple only** (Nick, 2026-11-21 — every day; **not on a `highest` account**, Nick 2026-11-25: those keep the
  highest rule below whatever their points; matters most Fri–Sun): if **points + 9 × minutes left to the season end (Sunday 23:00 UTC = Monday 06:00 local) × 22/24 ≥ 80,000** (a spot is held ~22 h a day: 8 h occupations, runs in between — Nick 2026-11-21), take a
  **purple (9/m)** spot, never Gold/Glory — empty first, else a Silver Sentinel, else a non-tribe player on a purple spot.
  Already at 80k counts too. Points = the Rewards panel number; `canyon.py` reads it only when the answer is used —
  Fri–Sun before choosing, Mon–Thu only when no empty spot was taken (for the MANUAL line) — so a weekday Occupy opens
  the Rewards panel once, for the claim (Nick 2026-11-26) — and logs
  `points N, M min to season end -> purple enough|purple not enough`. Not enough (or unreadable) → the rules above/below.
- Never spend gems.
- **`canyon_clash: highest`** in the account file (Tiger, Kratos, Boudior, Kong II — Nick 2026-11-19, was `highest_free`)
  replaces the day rules above, **"prefer empty" and "purple enough"** (Nick 2026-11-25), every day: take the **topmost spot on the map** (Glory > Gold >
  Silver) that **isn't a tribemate's** — empty → occupy, Sentinel or any other player → attack. Only skip tribemates (blue
  name) and Nick's own accounts (Cancel on the popup, next one down). Still a new spot every run, even when the held one
  is the top (occupation ends after 8 h — Nick 2026-11-16; **ALWAYS**, Nick 2026-12-01: a spot held across the daily reset
  leaves the Daily Mission row "Occupied the Canyon Clash" at 0/1 → no 160 chest — Tiger kept Glory 12-01, stuck at 150). `canyon.py` does it (Nick 2026-11-24, was a helper every
  run): top-down, past every **blue** (tribemate) and **green** (own account) name plate, it occupies the first empty
  Glory / Gold / purple platform (empty Glory = orange orb, `GLORY` colour, since 2026-12-01). A plate of any other colour above that platform, or nothing empty → exit 2 → MANUAL → the
  helper attacks (Kratos helper 2026-11-19 took an empty Silver under Gold Sentinels: wrong).

**Occupation lasts 8h** ("Collect Time 08:00:00"), then ends on its own: on the next visit a _Resource_ popup
shows the gains → **Confirm** `(540,1460)` → dismiss `(540,1210)`; header shows "Unoccupied" → take a spot again.
Swipe slowly (`540 700 → 540 1500`, 1500 ms) to come back up; fast swipes fling far.
2026-10-29: a fast swipe (600 ms) on the map once kicked Cmajor back to the main screen — scroll down slowly too
(`540 1500 → 540 700`, 1500 ms). Leave the map with the back arrow `(92,1810)` only: taps a little higher hit the
left icon column (**Lineup** opens the Defense Lineup — bishop1, nothing saved). Empty purple spots can appear minutes
after `canyon.py` found none (7 accounts, 2026-10-29: the helpers all found empty Silver spots right below the
tribemate rows) — the helper re-checks for empty ones before beating a Sentinel. Cause (2026-11-26, Gambler / Kong /
bishop1: 9 empty discs seen, none taken): our accounts scan the same map at the same moment, the first ones there take
the empties, and the spots they leave only show on a later scan → `canyon.py` scans once more in the same visit when
it saw empties but took none (`N empty platforms seen, none could be taken … scanning once more`).

**Points Reward** (runner: end of step `canyon`, same visit): left-side **Rewards** `(88,745)` — always open it, no red-dot gate
(2026-11-05: the run saw no dot at 13:27, four accounts had a claimable tier by 17:00 — points accrue with occupation time) →
**Claim Reward** `(540,1618)` while its button is yellow (grey = no tier reached, free either way) → dismiss `(540,1880)` → close ✕ `(972,240)`.
The runner logs `points N, claimed xK`.

Tribe chat pinned notice (Peakaboo, 2026-10-27): "Canyon: Move to 8/m if you reached 80k early. Dont attack
people not 80k yet." — the first half is the "Purple enough" rule above (Nick 2026-11-21); the second isn't a rule yet.

- **Points Rewards** `(88,745)` (left HUD with Records / Rank / Lineup — fixed while the map scrolls) → **Claim Reward**,
  repeat while its button is yellow → ✕ `(972,240)`. Do it **after** occupying: the new spot earns the points (Nick, 2026-11-04).

## Ancient Ruins (Adventure)

Runner step `ruins` in the dailies (after `gate`) and the catch-up (after `canyon`) — Nick, 2026-11-26. Goal: **finish the
floors as fast as possible**. **`D=<serial> scripts/ruins.py [account]`** from the main screen; last line
`ruins done: N finished, <why it stopped>`; exit 1 → `v_ruins.png`, finish by hand. Learned on Cmajor, Tiger, Pawn II,
Knight I, Knight II 2026-11-26.

- **Diamonds (Nick, 2026-11-26): only for Search, at most 50 per search.** Never the stamina offer ("Stamina depleted" on
  a floor / "Tip" on a monster's lineup: "Spend 200 diamonds to purchase 5 stamina points?" → ✕ `(938,636)`, never Confirm).
- Entry: main → Adventure `(100,1460)` → Ancient Ruins **GO**. A ruin in progress opens its floor directly; else the hub:
  stamina top left (max 30, +1 per 30 min), a bar `n/50`, the found ruin in the crystal ball, **Explore** `(944,1810)`,
  **Search** `(540,1810)` (only tapped with an empty ball, "Go search a ruin"): the first each day is free (plain
  button), then the button shows `<diamonds>/<price>` (`15108/50` = 50 diamonds; reset 05:00). Walked by hand 2026-12-01
  (Gambler helper): `3966/50` on the button → one tap on Search, no confirm dialog → the new ruin opens → diamonds
  3966 → 3916. The script taps it since (`PAID_WALKED = True`, `search: PAID 50 diamonds` in the log).
- 3 sizes — Small, Medium, Large (Nick: the same, just bigger) — and a theme per ruin (Clearwater Spring green, Frozen
  Cliff blue, Dragonbone Desert, Mystic Beach …). Every one seen sits on the same hex grid: 11 rows ≈126.6 px apart (row 0 =
  the start's row, y 1600), tiles 170 px apart (x 210…890 on even rows, 130…980 on odd ones); small ruins leave the top
  rows empty. Start = bottom centre `(548,1600)`. The script reads tiles by brightness, not by theme colour.
- A ruin = 3 floors. The floor's **door** (floors 1–2) or **Ultimate Chest** (floor 3) shows as a faint icon from the start
  → shortest tile path to it. Tap a bright tile (next to an explored one) = explore, **1 stamina**. It can hold:
  - nothing, or a reward — tap it once more to collect, free (Amethyst, Fane Map Shard, art box, Gold, Diamond x20, roast
    chicken = Stamina +1); its "Congratulations" toast covers a row of tiles for ~2 s;
  - a **roadblock** (wooden spikes): the stamina is spent, the tile can't be walked → go round (its neighbours do explore;
    a tap on it does nothing);
  - a **monster**: the bright tiles around it carry a red ✕ and can't be explored. Tap it → lineup screen → **Battle**
    (2 stamina, the lineup as it stands) → Victory → tap to close → the monster and its ✕ are gone. The script fights one
    when it stands on the tile just explored or when there's no path without it; a lost fight = exit 1;
  - a task NPC — not met by the script yet (one character stood by a floor 3 chest on Cmajor, untouched).
- **Cards** (bottom row; Nick 2026-11-26: use them). **Fireball** `(540,1780)`: "Instantly removes the selected
  roadblock, usable only in this exploration"; **Lightning** `(706,1780)`: "Instantly eliminates the selected monster, …".
  Tap the card → the screen dims and the card opens enlarged with its name over the bottom centre (x 380–712, y 1440+: a
  tile under it can't be tapped) → tap the roadblock / monster → gone, no stamina, the count at the card's bottom right
  drops by 1 (Fireball: bishop1; Lightning: Kratos, both by a helper 2026-11-26). Counts differ per account (Kong II held
  Fireball 3, bishop1 Lightning 2); a card at **0 keeps its colour** — only the digit tells, and a card at 0 was never
  tapped (unknown: a purchase offer?) → the script reads the digit (4× crop) and never taps a card without a count ≥ 1
  read. A card can also lie on a tile as a pickup; a third slot (left) holds quest items (a wizard hat), not used.
  **`ruins.py` rule:** Fireball on the roadblock whose removal shortens the way to the door / chest (or is the only way
  through); Lightning on the monster in the way; a ruin's last card of a kind waits for a saving of ≥ 2 tiles until
  floor 3 (it may be the only way through a wall). No Lightning → the monster is fought only when the detour costs more
  than the fight's 2 stamina, or there's no other way. Monsters not in the way are left alone.
- Tile colours differ per theme, unexplored / explorable: Clearwater `(41,69,41)` / `(107,169,99)`, Frozen Cliff
  `(25,49,74)` / `(66,116,178)`, Amethyst Cavern `(16,24,41)` / `(49,61,99)`, Divine Battleground `(33,32,41)` /
  `(90,77,107)`; explored ground `(41,45,41)` everywhere. The first version's fixed thresholds read the last two themes
  as nothing → `no door / chest icon found` / `no path` on Kong, Kong II, Tiger, Kratos, bishop1 in the 11-26 dailies
  (fixed the same day: two brightness regimes; a roadblock = ≥ 36 of 81 wood-coloured dots on its tile).
- A floor already explored by hand: the **lit door** (dark gate, yellow arrow up — the way in, at the start, has a blue
  arrow down) is found by its arrow and tapped. A floor 3 whose chests are already lit (red beams also mark plain reward
  chests) → the script can't tell the Ultimate Chest → exit 1, by hand.
- **Mysterious Cave** (a purple portal on a tile leads into it): **collect everything in it, then leave** (Nick,
  2026-11-27). Its board is 3-4-5-4-3 tiles (170 px apart, rows 127 px apart from y 686); each item (pink crystal =
  Amethyst) is collected by a tap on its tile, free; the portal back stands on the centre tile `(538,940)` — not
  `(540,1168)`, the bottom row's middle tile (Kratos 11-27: the script tapped that for 26 min). `collect_cave()` taps the
  18 tiles left to right, top to bottom, then the portal; the cave stays open from the floor's portal tile (empty after). **Goblin
  Merchant's cave** (Knight I 2026-12-02): he fills the middle, no loot, the portal stands in the bottom row `(540,1150)`; a tap on
  him opens his shop (65–1800 gems → never). `goblin_cave()` sees the violet portal there → only the portal is tapped.
  **Special Event** popup (an NPC's request, e.g. Wizard's Request: find its hat on a floor → reward; tabs Wizard's
  Request / Goblin Merchant): ✕ `(988,240)`; the script closes it and goes on (from bishop1's helper screenshots,
  2026-11-26 — not yet met by the new script).
- A new floor shows its name banner ("<Ruin> / Floor N") across rows 4–6 for ~2 s: nothing is read under it.
- Door: its tile costs 1 stamina to light up, a 2nd tap enters the next floor (no dialog). Floor 3: the lit Ultimate
  Chest → "End this exploration?" **Exit** | Continue → Exit → Rewards Overview → tap the bottom `(540,1880)` → hub. Then
  the script searches the next ruin and goes on until the stamina is out; the ruin keeps its state for the next run.
- Back arrow `(92,1810)`: lineup → floor → **main** screen (the hub's goes to main too, not the Adventure panel). The
  bottom-right **Exploration Assistant** `(944,1810)` on a floor opens a menu (Benefit / Special Event / Ruins Shop).
- Stamina seen: Small ruin ≈ 27 (Cmajor, by hand, 5 roadblocks); Tiger's Frozen Cliff 13 for floor 2 alone.
- Not known yet: what a tap on a card at 0 does, which lit chest is the Ultimate Chest, NPC quest rewards, a Medium ruin, the Search price after 50, the Ruins Shop, the hub's Benefit, what the `n/50`
  bar gives, whether rewards left on a floor are lost at Exit.

## Poseidon's Ruins (Tribe, 3 attacks)

Added by Nick 2026-10-26; mapped on pawn1 via ADB (device coords). Skill: `miniheroes-poseidon`.
**Script:** `scripts/poseidon.py <serial>...` does all of this, accounts in parallel (per-ship locks). By hand only on its exit 1.

1. Main screen → **Tribe** `(448,1780)` (first tap right after the main screen appears may be ignored — retry once)
   → **Poseidon's Ruins** card `(540,1440)` (red dot = attempts left; "In Battle: hh:mm:ss") → Loading ~3 s →
   battle map, **Enemies** tab selected (Allies/Enemies at the bottom).
2. Header: **Attack Attempts N** top-left (3/day on pawn1) — the number is the pill right of the label; the green
   **Battling: hh:mm:ss** timer sits on the same row (OCR'd it as the count when the lone "0" was missed, 2026-11-04).
   Ignore Report / Rewards / Contribute.
3. Enemy ships in rows of 3, sorted by CP high → low (big ships first, rowboats at the bottom). Each shows
   name + CP and 3 hearts: **red** = alive, **grey + fire** = sunk. Scroll with `input swipe 540 1500 540 700 800`
   (~3 swipes reach the bottom). Sunk ships move down the list after a fight.
4. Pick the **lowest-CP ship with a red heart** → tap the ship → _Plunder_ popup ("Consume 1 attempt") →
   **Attack** `(742,1336)` (Cancel `(336,1336)`) → lineup pre-selected (top 5, keep) → **Start** `(540,1808)`
   → fight ~8 s → _Victory_ → tap `(540,1700)`. Back on the map: attempts −1, target −1 heart.
5. Repeat on the same target until attempts = 0; if it sinks or is being attacked, take the next-lowest
   ship with red hearts. Tribemates attack live — hearts change between screenshot and tap; the Plunder popup
   shows the current hearts, so re-check there.
6. Back `(92,1810)` → Tribe screen. Red dot on the card gone = attempts used.

**Registration phase** (Tiger/Kratos/Boudior 2026-11-15, Sunday 20:50): the card opens a "Registrating hh:mm:ss"
countdown with "Match Found" + **Deploy** (defence lineup, locked when registration ends) instead of the map — no
battle, no Attack Attempts. `poseidon.py` backs out to main and exits 0; never tap Deploy (not in scope).

**Being attacked**: **crossed swords** over the ship in the list; tapping it shows a toast "This player is being
challenged" (vi: "Người chơi này đang bị khiêu chiến") instead of Plunder.
If the target sinks while you're on the lineup, **Start does nothing** — back `(84,1810)`, no attempt is lost,
pick the next ship. Lineup cards can render black for a moment; Start still works.

## Storm Battlefield (right after Pet Arena)

**One account per server block at a time** (Nick, 2026-11-02): s201–210 (Aminor, Cmajor, pawn1, bishop1) and
s211–220 (Knight I, Knight II, Chien Than, Kong) can be matched against each other — never overlap their Storm runs.
`daily.py` step `storm` holds a per-block lock (`storm_block()`, from `server:` in the yaml); a helper running
`storm.py` by hand must wait until no other account of its block is in Storm.

Added by Nick 2026-10-26; mapped on Cmajor via ADB (device coords). Free tickets only.

**Season: opens Monday 17:00, closes Sunday 06:00** (in-game rules: Monday 10:00 → Saturday 23:00 UTC; read
2026-11-20). Mon 17:00 → Sat: part of the normal dailies. Sun 06:00 → Mon 17:00: closed — skip it.

1. Main screen → **2nd event card** (top right, y≈480). It rotates every few seconds (Storm Battlefield /
   Dragon Temple…); swiping it doesn't work. Pixel `(760,450)` gold ≈ `(230,150,66)` = Storm showing (use y=450
   for `--until`; at y=460 it reads darker), blue = other event; then tap `(880,480)` — tapping while another
   card shows usually still opens the event screen on the Storm tab. Event tabs at the bottom.
   **New season (Mon 17:00): the card opens "Welcome to Storm Battlefield! Please deploy your Heroes"** — Deploy
   `(540,1223)` → Quick Deploy `(984,1800)` → Save `(540,1808)` → back `(88,1812)` → **Start** `(540,1219)` → arena
   (`daily.storm_welcome()`, 2026-11-02: every account failed "arena did not open" before it).
   **Monday ≥ 17:00 with the game already running since before 17:00: restart the game first**
   (`am force-stop com.and.brawlen.web` + relaunch) — otherwise the Storm card never shows (Nick, 2026-10-26).
2. **Always start with a full lineup** — the previous run left only 1 hero (step 6). `scripts/storm.py` does
   this (and step 6) itself; the manual steps below are the fallback. First time (CP 0):
   **Deploy** `(540,1220)`; later runs: **Lineup** `(960,1600)` on the arena screen. Then **Quick Deploy**
   `(984,1800)` (top 5) → **Save** `(540,1808)` → back `(88,1812)` (→ **Start** `(540,1220)` if on the
   welcome screen). Verify the CP is the top-5 value before the first Start Match (helpers have skipped this
   and played with the 1-hero lineup).
3. Arena screen: tickets `N/5` at `(540,1428)`. **Start Match** `(540,1610)` → matches vary: some are instant (~5–8 s), close ones are
   real fights (~60–80 s) — poll until the arena screen is back → _Victory/Defeat_ → tap `(540,120)`. Repeat until 0/5.
4. **Free tickets — one visit of the + popup per run** (Nick, 2026-10-26). `scripts/storm.py` does steps 3–4: plays
   until 0, then (popup opens itself on Start Match at 0, or via **+**) taps the **left green button** until it's grey.
   Three looks: **Free** (pass accounts, instant), **Claim** with a camera icon
   (no pass → real video ad, Mintegral `MBRewardVideoActivity`), or grey "Chances: 0" = done. Never
   **Diamonds Redeem** (price varies per account: 30 / 50 / 150 gems). Ads: wait for the video to end (~35 s), then Android **Back** (`keyevent 4`) closes the end
   card and grants +1 — Back mid-video aborts with no reward (chance not used). Never tap the ad body/Install.
   Then close `(100,1150)`, play the new tickets; next time tickets hit 0 → close the popup and stop.
   Button state: sample `(260,1250)` — green (123,206,49) / grey (181,178,181). `(260,1274)` hits the "Free" text or
   the camera icon: that made storm.py miss the ad popup, "dismiss" it as a Victory and count fake 5 s matches.
5. **Rewards** `(96,880)` (left side) — runner: end of step `storm`, same visit (red dot box `(110,830)-(180,900)`; taps the Gold/Silver/Bronze icons, MANUAL if the dot stays) — if it has a red dot: _Rank Reward_ tab lists King/Glory/Gold/Silver/Bronze
   rows; tap a reached rank's highlighted item icon, not the row background (Bronze `(372,1404)`, Silver `(372,1180)`, Gold `(372,962)`) → claims the whole row (checkmarks) →
   dismiss `(540,1900)`. _Ranking Rewards_ tab = end-of-season table, nothing to claim. Close ✕ `(972,228)`;
   the red dot should be gone.
6. **At King rank: skip this step** — keep the full lineup (Nick, 2026-10-31). Below King: **Lineup** `(960,1600)` → quick-remove ↺ `(1006,1084)` (clears all) → tap only the **first** hero card
   `(140,1250)` (highest) → **Save** `(540,1808)` ("Successfully saved"). Done.

Tickets regen 1 per 2h (timer under the counter) — one can arrive right after storm.py stops.

**Open question (2026-10-27):** Aminor's Canyon spot showed 1043k CP = the 1-hero Storm lineup, while
tribemates' spots show 2.7–4.9M. If Canyon defence uses the Storm lineup, step 6 weakens it — ask Nick.

## Floating Realm (Tribe cross-server event, every 2 weeks) — learning, Kong 2026-11-03

Mapped on Kong via ADB (device coords). Skill: `miniheroes-realm`. **Script:** `scripts/realm.py <account>` does all
of this (untested end-to-end); by hand only on its exit 1.

**Banner zoom after the game opens** (Nick, 2026-12-04; Floating Realm and Tribe Clash): with an event like puzzle, wish
or treasure on (e.g. Autumn Quest), its banner first shows zoomed over all the banners with an **"✕ Auto-close N"**
countdown for 3–5 s, then goes back to normal → wait until "Auto-close" is gone before tapping the fr / tc banner
(`flow.tap_banner` polls it; its ✕ is never tapped — it can close under the tap).

Schedule: Preparation Mon → **Battle Tue/Wed/Thu 10:00–22:00** (server time = UTC) → Claim Fri. Battlefield
(declare war) opens 19:00. Stamina caps at 60 (regen +3 / ~15 min). It's reset to 30 at 05:00 Mon/Wed/Thu, so
stamina left over before a reset is lost.

1. Main screen → **Floating Realm** banner `(880,628)` (right column, under Dragon Temple; loads a few s late after a
   boot; if taps on it do nothing while other buttons work, restart the game — pawn1/Aminor 2026-11-03) → event screen
   (day tabs, **Target** `(976,1320)` = stamina-used milestones 50…4100, **Enter** `(540,1476)`).
   **Target Rewards** (red "!" on Target and on the main-screen banner = a milestone reached): green **Claim** at the
   row's right `(864,622)` for the top row → _Congratulations_ → close on its "Tap anywhere to close" text `(540,1208)`;
   a claimed row drops to the bottom. ✕ `(972,228)`. realm.py claims them after exploring (Nick, 2026-11-03).
   Bottom **Rewards** = ranking-prize Preview only (sent by email after the event), nothing to claim.
2. Explore screen, **before exploring** (Nick, 2026-11-04): bottom-bar **Lineup** `(533,1877)` → _Defense Lineup_ (same screen as Storm's: quick-remove ↺ `(1006,1084)` recalls all, CP badge `(540,194)` reads 0, **Quick Deploy** `(984,1800)` picks the 5 strongest, **Save** `(540,1808)`, back `(88,1812)`) — realm.py `defense_lineup()`; the first Attack's lineup screen gets the same ↺ + Quick Deploy. Skipped on accounts with `realm_lineup: keep` (Kong, Cmajor keep their own lineups).
   **Explore** `(540,1380)` (cost 1 on F1, 2 on F2, 3 on F3). A **1x** toggle `(340,1516)` appears left of
   Explore once enough stamina is spent (the 3× explore unlock; not used yet). **Skip** checkbox `(816,1532)` right of Explore: keep it
   ticked (green check) before exploring (Nick, 2026-11-03; it was off on Tiger); realm.py ticks it. Each explore = 1 event; the event's
   button sits at the same spot:
   - _Gold/Silver Treasure_ → **Claim** `(540,1380)` → "Tap anywhere to close" `(540,500)`. ~1,000–1,500 pts.
   - Monster (e.g. _Drift Ship_ ~1.5M CP vs our 6.75M) → dialog with **Crush** `(540,1264)` = instant win,
     ~1,100–1,200 pts + a beast core (CP grows during the run: 6752k → 6977k after 4).
   - Stronger monster (F2 _Veteran Pilot_ 2.3M, 4 skulls) → **Attack** `(540,1264)` → lineup screen (empty the
     first time: **Quick Deploy** `(984,1800)`, beast cores show in its CP) → **Start** `(540,1808)` → Victory
     ~2,700 pts → Confirm. F3: _Sky Overlord_ (monster, 2.8M, ~4,900 pts) and _Encounter Battle_ (a player
     from another tribe, 5–6.4M, ~5,100 pts), same Attack flow (Kong won all 4, 2026-11-03). **Always Attack, CP doesn't matter; Defeat → always Mark it for tribe assist (Nick).**
     _Defeat_ (Kong vs a 91M player on F3): still pays a little (3000 gold + 100 pts) and knocks their supply −5%;
     Confirm `(540,1454)` → the event dialog returns with **Mark** `(320,1264)` | **Bypass** `(760,1264)` → Mark →
     straight back to the explore screen (no confirm). Losing your own attack does **not** drop you a floor.
     **Another player beating you** (F3) pops _Encounter Battle_ "You were defeated by [player], lost one [core], and have
     been returned to the previous floor" with only **Confirm** `(538,1259)` (Chien Than 2026-11-03: Confirm ignored 8×
     = connection lost; a game restart cleared it, the account was back on F2). No X on the dialog: every event must be done before the next explore.
   - _Monster Lair_: stake one of your beast cores on a breakthrough (rows ~`(540,1064/1228/1392)`, Refuse last).
     **Failure keeps the core unchanged** and still pays ~2,600 pts → never Refuse. **Rule (Nick):** highest tier
     first, same tier ATK → DEF → HP. Tiers: blue 10y < purple 100y < orange 1ky < red (name unseen). Success =
     the core moves up a tier (Cmajor 1ky ATK → red, 2026-11-03); its result screen closes like the failed one.
     **Warehouse** `(988,1812)` lists the cores and the total ATK/DEF/HP bonus (exploration only).
   - **Taps ignored but the screen looks normal** (timers tick, stamina doesn't drop) = the game lost its
     connection to the account (Kong 2026-11-03, after a Lair) → stop and report, don't keep tapping.
3. Floors: F1 Nagrand Island → F2 Land of Blaze → F3 Floating Castle (players from other tribes; losing to one
   sends you back a floor). Points per event (APK tables `wtEvents` / `wtMonsterDetails`, 2026-11-25; the F1 values
   match the ones seen above): F1 1,000–1,500 for 1 stamina, F2 2,200–3,300 for 2, F3 4,100–6,000 for 3 — F3 pays
   about a third more per stamina than F1. Gate monsters: F1 Cloud Bandit (3★), F2 Veteran Pilot (4★).
   Map: **Next Area** `(924,320)` → tap the floor's Go → entry dialog:
   **kill 2 Cloud Bandits** _or_ **use a Floating Realm Treasure Map** (green Go `(844,1034)`). A "conditions
   met, proceed?" tip pops up as soon as you hold a map.
   Counts are read off the screen at each decision (map's top-left scroll counter = maps held, the dialog's
   "Kill X (k/2)"); nothing has to be remembered across a stop. The dialog's "(m/n)" shows all maps held (Knight II: 3), not capped, and n = maps the pass takes (1 into F2, 2 into F3 on any day — APK table `wtMaps`; Cmajor's Thu F3 dialog read "(5/2)" 2026-11-19 — realm.py uses a map only with ≥ n held). The floor card label
   (top right) updates a beat after the explore screen shows: wait for it, don't read it once.
   **Map strategy (Nick, 2026-11-03), any day.** One map item works on every floor:
   - **F1→F2:** 0/2 Cloud Bandits → use a map. 1/2 → hunt the 2nd bandit. Every round (day) restarts on F1, and
     knockbacks drop you to F2, never F1, so this costs at most 1 map per day (3 per event).
   - **F2→F3:** keep **5 maps for the last battle day (Thu)**. Tue/Wed climb by killing 2 Veteran Pilots. A map may be spent before Thu only if 5 would still be left, and only at 0 kills. At 1 kill, hunt
     the rest even then. **Thu:** maps for the pass held → use them, whatever the kill count (Nick, 2026-11-19: 2 climbs a day, 1 + 2×2 maps; no point saving stamina on the last day — Cmajor sat on F2 at 1/2 with 3–5 maps). The F1 rule stays as above.

4. **Pack** (event screen, right column `(980,1684)`; Mon–Thu, none in the truce) → _Daily Special_ list, each row
   "Limited to 1 purchases per day", button ~166 px below the row title, "Sold Out" once bought:
   Free Pack (20 gems) · **Support Pack** (4 stamina + 1000 coins, **80 gems**) · **Motivation Pack** (potion + 2 bags, **400 gems** on bishop1; all accounts but Chien Than/pawn1, Nick) ·
   **Value Pack $0.99** · **Joy Pack $4.99** · Deluxe $9.99 / Supreme $19.99 / King $49.99 (never). The $ buttons
   are paid in **Stargems** (the white currency next to the gems, top left). Runner step `floating_realm_packs` (dailies only, not the catch-up — Nick) buys the
   account's `floating_realm_packs` (Nick, 2026-11-03), reading the balances from crops of the counters (whole-screen
   OCR read Stargems "620" as "6201ng Realm"). Close ✕ `(972,228)`.
   Free Pack's button reads **Claim**; Support (80 gems) and Motivation (400 gems) buy straight away → reward popup →
   Sold Out. A **$ button opens a Tip "Pay with N Stargems … Cancel | Confirm"** ($0.99 = 60 Stargems) → Confirm →
   reward popup (bishop1, 2026-11-03). With a Google account signed in on the instance the buttons show **₫29,000 / ₫129,000**: the
   equivalents, same Tip (60 / 300 Stargems; walked on Cmajor 2026-12-02) → bought (Nick, 2026-12-02). All target packs are at the top (Nick): Free + Support on the first screen, then
   **one slow 2-row drag** (`drag(1400, 640)`) shows Motivation, Value and Joy together.
