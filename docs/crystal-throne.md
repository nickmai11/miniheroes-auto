# Crystal Throne (Tribe → Crystal Throne) — rules as shown in-game 2026-11-05

Read on Cmajor from the card's **?** (Tribe screen, scroll down, card below Poseidon's Ruins; `?` at device 744,96; the
rules popup scrolls ~300 px per page inside y 600–1420). Not automated: nothing in `daily.py` touches it.

## Schedule (UTC+7 = Nick's local)

- Monthly: 4 **Selection** rounds on Saturdays (11/7, 11/14, 11/21, 11/28), **Finals** Sun 11/29.
- Qualifying rounds: Saturday **20:00–20:40 UTC** = **Sun 03:00–03:40 local**; battlefield opens for defence setup at
  19:00 UTC = **Sun 02:00 local**. Finals: Sunday of week 4, same hours, across the 4 adjacent regions.
- The card's "Preparing" countdown ends at Saturday 05:00 UTC (12:00 local) — the game-day reset, not the battle.

## Participation

- Cross-region; regions older than 30 days; adjacent regions share a competition area.
- Tribe needs ≥ 5 members and 2500 tribe medals earned in 7 days (Peakaboo: 29/5, 12324/2500 on 11-05).
- Top 32 tribes by total power in the zone are picked automatically (elite group holds the top 16 by default). Tribe
  power = sum of every member's highest historical power.
- Joining a cross-server tribe already in the event locks you to it (or a local tribe) for 30 days; not allowed at all
  from Sat 20:00 to Sun 20:00 of the final week.

## Gameplay

- 8 tribes per match, each placed somewhere on the map.
- Structures: Main Base (durability 150, 10 pts), Watchtower (35, 30), Stronghold (50, 60), Fortress (70, 150) —
  durabilities read on the live map 2026-11-29 (the rules popup says 120 for the Main Base; the map and APK say 150).
- Each attack takes 1 durability; several tribes can hit one structure; the final blow captures it and earns the points.
- Main base protected 15 min after start; stronghold 20 min. Main base captured = whole tribe eliminated, points reset
  to 0. If the tribe holds other main bases it relocates and everyone gets **Displaced** (march time doubled until the
  original is retaken).
- Marching: only to own or adjacent bases, 10 s per hop; diamonds halve it (not below 10 s) — never spend.

## Battle

- Deployment lineup must be set, else the Arena defence lineup is used.
- Each hero has 100 energy; fights cost energy (winner loses less the bigger the power gap); the loser's heroes drop to
  1 energy and are out. Low energy lowers all stats.
- Revives: 5 free (60 s wait each) + 6 item revives (no wait; more in the finals); energy back to 100 after a revive;
  a short protection after respawn.
- Community guide (Nick, 2026-11-05: https://hackmd.io/@1khp-7TMSpWxNFF5QFSp5g/B1ft-MNI1l) repeats these rules and adds
  only generic tips (use the 15-min shield to grab nearby points, focus high-point structures); nothing on the map or UI.

## Scoring and rewards

- Tribe ranking by points (tie → higher total power; eliminated tribes rank by elimination time, earlier = lower).
  Only players who fought or were attacked get tribe rewards.
- Personal: 10 pts per player defeated, 1 pt per durability point hit; any points > 0 = personal reward. Both sent by
  mail after the match.
- Promotion: weeks 1–3, top 2 regular → elite, bottom 2 elite → regular (elite earns more event points). After week 4
  the 4 areas merge; top 8 → Champion Showdown, 9–16 Glory, 17–24 Gold.
- Guessing opens in the final stage: pick the top 3 of the 8 Champion tribes; rewards by mail.

## Seen in-game 2026-11-08 (first qualifier, Cmajor 02:30–02:40 local)

- The card says "Not Open / Preparing" until 03:00, but the hub's **Enter** already opens the battlefield from at least
  02:30 — that is the setup window. Hub bottom bar: Rewards / Ranking / Groups / Guessing / Shop; battlefield bottom bar:
  Lineup / Battle Report / Contribution / Guide; minimap (device ~900,260) = full draggable map, back `92,1810`.
- Main base durability shows **150/150** (rules said 120). Peakaboo = Main Base 8, power rank 7, battlefield rank 4 at start.
- **Deployed Lineup was empty on Cmajor** (Lineup button red dot) → check it on every account before a match.
- Before the countdown ends the battlefield map ignores taps (own base and the highlighted adjacent hex both did
  nothing on 11-08) — the move popup can only be mapped once the match is live.
- Bases this week (same 15-node layout): top-left **150** PurpleGang · top **156** Second Phase · top-right **197** Natus
  Vincere · left **201 Peakaboo (H)** · right **54** Potato · bottom-left **175** TOXIC · bottom **221** Vie Gang ·
  bottom-right **245** ELITE.

## Operating rules for a live match (Nick, 2026-11-05)

Nick commands, Claude executes on all accounts in parallel — never picks targets itself.

- **Orders** come from Nick in the session (or Discord): target base + action (march / attack / station). Unknown map
  until the first battlefield; naming agreed during the Sun 02:00 setup window.
- **Free revives: automatically, as soon as available** (a per-account watcher during the match, no order needed).
- **Defeated** (Nick 2026-11-29): close the result popup, close the revive popup, go back and re-enter CT, wait for the
  free revive from there (big Revive reopens the popup when the cooldown is over), then resume the last order —
  `ct_revive.sh`.
- **Revive scrolls (item revives): only on Nick's order.**
- **Every move: one 20-diamond speed-up** (exactly one per march; tick "Don't show again" on its confirm popup if it
  appears). Note the rules: no speed-up is offered when the remaining march is ≤ 10 s, i.e. a single hop.
- Speed target: order typed → all accounts acting in ~10 s (script path, no screenshot reads in the loop).
- **Unresponsive account mid-match = maybe someone else logged in → leave it** (Nick 2026-11-29): no recovery, no
  relaunch, no more orders or revives on it; say which one once and keep the others going. Applies before the lag rule
  below.
- **Lag: resume, don't stall** (Nick 2026-11-22, note for the next match). CT is laggy (11-08: `screencap failed 3x`,
  `NO popup` on a Siege, accounts left on the wrong screen). An account whose order fails gets back to the battlefield
  by itself (full map / popup → back; out of CT → `ct_enter.sh`; game crashed → `boot.sh` + `ct_enter.sh`) and redoes
  that order once from there; still failing → report it to Nick at once and keep the other accounts going. Learn the
  lag states during the match and build the recovery into `ct_do.sh` / `ct_siege.py` as they show.

## Finals 2026-11-29 (setup window, read on Cmajor 02:40 local)

- Main bases, clockwise from the top-left (= the game table's Base 1–8): **150** PurpleGang · **245** ELITE · **167**
  TheRookies · **252** †GOD† · **175** TOXIC · **201 Peakaboo (H, Base 6)** · **237** INVICTUS · **137** Anonymous.
- All 15 nodes of the game table are on the map under their table names; the centre column bottom → top reads
  Zangarmarsh → Icecrown Glacier → Crystal Throne → Borean Tundra → Lava Stronghold → 245 (fits the adjacency list).
  **Blaze Peak is not on the map** (❓ Nick: which node did he mean — Lava Stronghold?).
- The full map (minimap tap) shows only icons + base labels, no node names; node labels are read on the battlefield
  view. Deployed Lineup: battlefield **Lineup** `(540,1780)` (back is `92,1810`) → tap hero cards (row 1 at y 1260,
  x 136/336/536/736/936) → **Save** `(540,1808)`; ↺ `(1006,1082)` clears; no Quick Deploy on this screen.

- Live (11-29): **re-entering CT (back → Enter) centres the view on the account** — the way to find it before an order;
  the full map ignores taps. A main base is tapped via its `Main Base N` line (the `S237` line is too far below the
  building: `NO popup`). A revived account respawns at our base; its resume needs the target on screen.

## Map and target names (in-game terms — Nick 2026-11-22; replaces the A1–E3 grid of 2026-11-05)

Screenshot `docs/crystal-throne-map.png` (819×835; the coloured lines and digits on it are someone's annotations, not
game content — ignore them). Old A1–E3 / compass labels (2026-11-05): `docs/crystal-throne-names.png`, reference only.

- **Nodes are called by the start of their name, word by word** (Nick 2026-11-25; replaces the initials of 11-22):
  `grizzly` = Grizzly Hills, `under` = Undercity, `des` = Desolace, `zan` = Zangarmarsh, `blaze` = Blaze Peak, and
  `storm s` = Storm Stronghold / `storm p` = Storm Peaks. The names are in `docs/ct-nodes.txt` (`ct_siege.py` reads
  it; a known name is matched on screen by each word's first 3 letters, OCR garbles the ends). A start that fits two
  nodes (`storm`) is refused: `NO ambiguous`. Check: `scripts/ct_siege.py --check`. The list holds every node of the
  game's own node table (`apk-insights/mh-tables/castleMaps.json`) since 2026-11-25.
- **Next match, setup window: check the names against the map** — a name on the map that isn't in
  `docs/ct-nodes.txt` → add it, and tell Nick at once about any two names that start with the same word (he picks).
  Blaze Peak isn't in the game's table: see which node carries that name on the map.
- **Main bases are called by the server number shown on the map** ("Зона 201 Peakaboo" → `201`), never by tribe name
  or compass. `H` = our own base, whichever number it is that week (201 on 11-05).
- Node types (in-game): Watchtower 30 pts, Stronghold 60 pts, centre Fortress 150 pts.
- **Which node touches which** (game table `castleMaps`, 2026-11-25 — from the APK, not yet checked on a live map; a
  "Non-adjacent" popup = the target touches nothing we hold). `x,y` = the table's grid, x to the right, y **up**; it
  fits the base positions of the 11-05 map below.
  - Main Bases 1–8 run clockwise from the top-left, each touching one Watchtower only: Base 1 (6,23) → Undercity ·
    Base 2 (13,23) → Lava Stronghold · Base 3 (21,22) → Twilight Fortress · Base 4 (23,12) → Storm Stronghold ·
    Base 5 (20,5) → Elwynn Forest · Base 6 (13,4) → Zangarmarsh · Base 7 (6,5) → Desolace · Base 8 (3,15) → Storm Peaks
  - Watchtowers (10):
    - Lava Stronghold (14,20): Base 2, Grizzly Hills, Twilight Fortress, Undercity
    - Twilight Fortress (20,20): Base 3, Howling Fjord, Lava Stronghold, Storm Stronghold
    - Undercity (7,19): Base 1, Grizzly Hills, Lava Stronghold, Storm Peaks
    - Borean Tundra (14,17): Crystal Throne, Grizzly Hills, Howling Fjord
    - Storm Peaks (8,14): Base 8, Desolace, Dragonblight, Undercity
    - Storm Stronghold (20,14): Base 4, Elwynn Forest, Howling Fjord, Twilight Fortress
    - Icecrown Glacier (14,11): Crystal Throne, Dragonblight, Sholazar Basin
    - Desolace (8,8): Base 7, Dragonblight, Storm Peaks, Zangarmarsh
    - Zangarmarsh (14,8): Base 6, Desolace, Elwynn Forest, Sholazar Basin
    - Elwynn Forest (21,8): Base 5, Sholazar Basin, Storm Stronghold, Zangarmarsh
  - Strongholds (4):
    - Grizzly Hills (10,17): Borean Tundra, Dragonblight, Howling Fjord, Lava Stronghold, Undercity
    - Howling Fjord (18,17): Borean Tundra, Grizzly Hills, Sholazar Basin, Storm Stronghold, Twilight Fortress
    - Dragonblight (10,11): Desolace, Grizzly Hills, Icecrown Glacier, Sholazar Basin, Storm Peaks
    - Sholazar Basin (18,11): Dragonblight, Elwynn Forest, Howling Fjord, Icecrown Glacier, Zangarmarsh
  - Fortress: Crystal Throne (14,14): Borean Tundra, Icecrown Glacier — the only two ways in.

Main bases on the 11-05 map (image x,y): top-left 180,120 · top 415,105 · top-right 690,130 · left 80,375 ·
right 755,480 · bottom-left 180,745 · bottom 415,760 · bottom-right 655,745 (Peakaboo, 201). Pixel positions are for
calibrating the device tap table at the first battlefield (Sun 2026-11-08 02:00 local).

**Order grammar:** `<who> <action> <target>` — who = `all`, a group (`ct1`/`ct2`/`ct3`, `accounts/groups.yaml`) or account names; action = the in-game
button: `siege`, `attack`, `march`, `station`, or `revive` (scroll revive; free revives are automatic); target = a node
name or a base **server number** or `H`. Examples: `ct1 siege grizzly`, `all march storm s`, `kong tiger station H`,
`all revive`. Run: `CT_TOOL=ct_siege.py scripts/ct_do.sh <who> <node> <Siege|Attack|March|Station>` (a two-word node quoted:
`"storm s"`).

**Base numbers → positions (Nick, 2026-11-05):** at the start of each match Nick feeds the map; Claude must then resolve
every base number to its map position itself, before the first order — one OCR pass over the device map (the "Зона NNN"
/ zone label under each main base) builds the `number → x,y` table, so an order like `ct1 attack 150` needs no screenshot.
Nodes are fixed positions; only the 8 base numbers change per match. If a number can't be read, say so at once rather
than guess.

**Captured bases (Nick, 2026-11-05):** when a tribe takes another tribe's main base, its on-screen label becomes the
captor's zone line plus a second line, e.g. `150 PurpleGang` / `Base 2` (two lines under the base icon). Nick orders it
as `150 base 2` (also accepted as `150b2`); the OCR must match the number on the first line and the `Base N` on the
second, ignoring the tribe name. A tribe's original base is `150` (= Base 1, no second line).
The table must therefore map `<number> [base N]` → position: after any capture or Displaced relocation Nick says so
(or an order names a base not in the table) → one more OCR pass over the map before acting.

**Navigation (Nick 2026-11-29: accounts hung on the full map, wandered to Poseidon's Ruins):** every move between
screens goes through `scripts/ct_nav.py` — it names the screen (battlefield, hub, full map, node / queue / ranking
popup, defeat, Tribe, Poseidon & other events, main), takes the one step that fits and re-reads; `--center` re-enters
so the view is on the account. Never a blind back + Enter (back from the hub leaves CT, and the Enter spot on the Tribe
screen is the Poseidon card). `ct_siege.py` refuses to act off the battlefield (`NO screen`). `scripts/ct_keep.sh
[minutes]` = the corrector for a live match: any account on a stray screen is put back at once, one idle at our base
gets the current order (`/tmp/ct_order`: target / action / drag); accounts an order is driving are left alone 15 s.

**Scripts (2026-11-08):** `scripts/ct_enter.sh <serial>...` = main → Tribe → Crystal Throne → Enter on every instance in
parallel; `scripts/ct_do.sh <ct1|ct2|ct3|all|name,name> [tap.py args]` = the same taps on every account of a group in
parallel (`CT_TOOL=ct_tap.py` for OCR text taps: `ct_do.sh ct1 '^Lineup$' 80,1810`), serial map in `/tmp/ct_serials.txt`
(`<group> <account> <serial>`, groups `ct1..3` in `accounts/groups.yaml`). Every call is logged to the account's log.
Still unmapped (taps are dead before the countdown ends): the node popup with March / Attack / Station, the 20-diamond
speed-up popup and its "Don't show again" tick — map them on one account in the first minute of the match. No revive
`scripts/ct_revive.sh [minutes]` = free-revive watcher on every account (~1 s polls: taps Free Revive through its 60 s
cooldown until it takes, reopens the popup if it was closed: big Revive button 840,1600 → our base 540,1280 → back + re-enter CT (Nick 2026-11-29; 2 re-entries without it → leave the account) — 11-08 Cris/PuPu/pawn1
sat defeated with it closed — stops at free `Times:0/5`; never Revive Now). Windows: layout 1 (plain `layout.js`, Nick 2026-11-29; was `LAYOUT=ct`).
taps (node positions on the device, the tap-on-base popup with March / Attack / Station, the 20-diamond speed-up popup
and its "Don't show again" tick) get mapped during the setup hour and written here.
