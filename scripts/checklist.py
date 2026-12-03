#!/usr/bin/env python3
# Dailies checklist (Nick 2026-11-11): checklists/<game day>/<account>.md - grocery coins on top, then the open boxes
# (FAIL/MANUAL/never run/short), then the done ones (OK/SKIP); the Daily Mission 160 chest is one of the boxes.
# Rules (Nick 2026-11-11): Pet Arena done at +40 deployments that day (count from pet_check, any run), or once pets deployed
# after the count last changed (by hand, or an Auto Deploy restart) cover the missing ones - rounds count late; Sanctuary
# done only at floors 10/10; Events done only with no red dot left (the step reports them, Tribe Clash excepted);
# a "N/M done" / "forge N/M" short of M = open. A later no-op re-run line ("claimed nothing") keeps the earlier result.
# Source = logs/<game day>/<account>.log: dailies runs and targeted re-runs (`daily.py <acct> [--catch-up] <step>...`);
# full catch-up runs (`--catch-up`, no steps) are their own task - only their pet deployment count is used.
# daily.py calls this after every run.
# usage: scripts/checklist.py [<game day> [<account>...]]   (default: today's game day, every account with a log)
#        scripts/checklist.py --test
import datetime, fcntl, os, re, sys
os.environ.setdefault('D', '')
from daily import CATCHUP, GAME_DAY, ORDER, SHOP_TABS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
HEAD = re.compile(r'^(\d\d:\d\d):\d\d === \S+ \S+ daily\.py \S+ ?(.*?) \(serial')
LINE = re.compile(r'^\d\d:\d\d:\d\d (OK|SKIP|FAIL|MANUAL) (\w+)(?: \(\d+s\))?: (.*)')
DUNGEON = re.compile(r'^\d\d:\d\d:\d\d\s+(\w+): (\d+)/(\d+) done today')
PET = re.compile(r'pet deployments (\d+) \(yesterday (\d+), \+(\d+) today\)')
HAND = re.compile(r'pet: deployed by hand \(free attempt\) x(\d+)')
# request made: sent, or NOT SENT on the cooldown (Nick 2026-11-20: neither is reported); a fresh 6 h timer = sent just now
SENT = re.compile(r'request:? (sent\b|NOT SENT \(cooldown)|cooldown 0?(5:5\d|6:00):\d\d')
NOOP = re.compile(r'nothing|\(0 this run\)|after 0 crashes|no red dot|already on')


def parse(lines, catchup=False):
    """-> dict: res {step: (tag, text)}, chests, runs, pet (n, yesterday, +today) or None, dungeons {key: (done, total)}.
    catchup: the catch-up runs only (`--catch-up`, full or steps) - its own section in _highlights.md (Nick 2026-11-27)."""
    p = {'res': {}, 'chests': set(), 'runs': [], 'pet': None, 'dungeons': {}, 'sent': False, 'refill': 0, 'auto': False,
         'ended': True, 'mythic': 0}
    use = False
    for l in lines:
        if re.match(r'^\d\d:\d\d:\d\d LEFT FOR HELPER:', l): p['ended'] = True   # the runner's last line
        if h := HEAD.match(l):
            p['ended'] = False
            args = h.group(2).split(); steps = [a for a in args if not a.startswith('--')]
            use = '--catch-up' in args if catchup else '--catch-up' not in args or bool(steps)
            if use: p['runs'].append(f'{h.group(1)} {" ".join(steps) or "full"}' + (' (catch-up)' if '--catch-up' in args else ''))
            continue
        # Pet Arena (Nick 2026-11-11): the count rises only when a round ends, so pets deployed after it last changed -
        # by hand, or an Auto Deploy restart (not "already on") - count toward the missing ones
        if m := PET.search(l):
            if not p['pet'] or p['pet'][0] != int(m[1]): p['refill'], p['auto'] = 0, False
            p['pet'] = tuple(map(int, m.groups()))
        if m := HAND.search(l): p['refill'] += int(m[1])
        if re.search(r'(OK|MANUAL) pet_check.*Auto Deploying:', l): p['auto'] = True
        if m := re.search(r'7777: MYTHIC hero \(red, 20 fragments\) x(\d+)', l): p['mythic'] += int(m[1])   # any run; red card only (Nick 2026-11-23: the old '(20 fragments)' lines counted any whole hero)
        if SENT.search(l): p['sent'] = True                # tribe help request sent this game day, by any run
        # any line, a coordinator / helper one included (Gambler 2026-11-26: 160 chest ticked on screen, claimed outside the step -> stale highlight)
        if c := re.search(r'daily chests \[([^\]]*)\]', l): p['chests'] |= {int(x) for x in re.findall(r'\d+', c.group(1))}
        if not use: continue
        if m := DUNGEON.match(l): p['dungeons'][m.group(1)] = int(m.group(2)), int(m.group(3))
        m = LINE.match(l)
        if not m or 'already OK this game day' in m.group(3): continue   # that one points at an earlier OK
        tag, name, text = m.groups()
        if name == 'events' and tag == 'MANUAL' and (m2 := re.search(r'red dots left: \[(.*)\]', text)):   # Dragon Temple's dots
            keep = [d for d in re.findall(r"'([^']*)'", m2[1]) if not re.search(r'Dragon Temple|Unlocks in|^banner \d+h\s*\d+m$', d)]   # aren't reported (Nick 2026-11-29)
            tag, text = ('MANUAL', f'MANUAL red dots left: {keep}') if keep else ('OK', 'no red dot left')
        if tag == 'OK' and NOOP.search(text) and p['res'].get(name, ('',))[0] == 'OK': continue
        p['res'][name] = tag, text
    return p


def coins(text):
    """Grocery shop coins {shop: n}: the 'coins:' tail (since 11-11), else derived from the buy lines (balance read
    before a buy). Tribe + Realm left out (HIDE; Nick 2026-11-14: no need to report them)."""
    if m := re.search(r'coins: (.*)$', text):
        return {t: int(v) if v.isdigit() else v for t, v in re.findall(r'(\w+) (\S+)', m.group(1)) if t not in HIDE}
    got = {t: int(b) - int(pr) for t, pr, b in re.findall(r'(\w+) \d+ bought for (\d+) \(balance (\d+)\)', text)}
    got.update({t: int(b) for t, b in re.findall(r'(\w+) \d+ skipped: \d+ > balance (\d+)', text)})
    return {t: got[t] for t in SHOP_TABS if t in got and t not in HIDE}


HIGH = {'sanctuary': 10000, 'ruins': 3000, 'tundra': 12000}   # bold above these (Nick 2026-11-11, tundra added)
HIDE = ('tribe', 'realm')   # coins not reported (Nick 2026-11-14)


def table(head, body, right):
    """Markdown table padded the way prettier writes it; right[i] = right-aligned column."""
    w = [max(3, *(len(c) for c in col)) for col in zip(head, *body)]
    row = lambda r: '| ' + ' | '.join(c.rjust(n) if a else c.ljust(n) for c, n, a in zip(r, w, right)) + ' |'
    return [row(head), '| ' + ' | '.join('-' * (n - 1) + ':' if a else '-' * n for n, a in zip(w, right)) + ' |'] + [row(r) for r in body]


def coin_table(c):
    """One row, a column per shop, thousands separators, bold above HIGH."""
    if not c: return ['Not read.']
    cell = lambda t, v: (f'**{v:,}**' if v > HIGH.get(t, float('inf')) else f'{v:,}') if isinstance(v, int) else v
    return table([t.capitalize() for t in c], [[cell(t, v) for t, v in c.items()]], [True] * len(c))


def outstanding(c):
    """{shop: n} above HIGH."""
    return {t: v for t, v in c.items() if isinstance(v, int) and v > HIGH.get(t, float('inf'))}


def rows(p, day):
    """[(done, line)] - the Daily Mission chest, then one per step."""
    res = p['res']
    folded = {'pet_check', 'pet_count', 'tribe_chat', 'canyon'}   # shown in the pet_arena / tribe rows
    names = [n for n, _ in ORDER if n not in folded] + [n for n, _ in CATCHUP if n in res and n not in dict(ORDER) and n not in folded]
    rows = [(160 in p['chests'], f'**Daily Mission 160 chest** (claimed: {", ".join(map(str, sorted(p["chests"]))) or "none"})')]
    for n in names:
        tag, text = res.get(n, ('', 'not run'))
        if text.startswith('not in config'): continue
        if n == 'weekly' and not tag and datetime.date.fromisoformat(day).weekday() != 6: continue   # Sunday-only: no false open box when a step list left it out (Nick 2026-11-23)
        done = tag in ('OK', 'SKIP')
        if n == 'pet_arena' and tag != 'SKIP':
            if p['pet']:
                c, y, k = p['pet']; r = p['refill']; done = k + r >= 40 or p['auto']
                more = (f', +{r} by hand since' if r else '') + (', Auto Deploy restarted since' if p['auto'] else '')
                text = f'deployments {c}/{y + 40} (+{k} today{more}); {text}'
            else: done = False; text = f'deployments not read yet (dailies pet_count / catch-up pet_check); {text}'
        if n == 'tribe' and tag:                             # request + canyon, each from its latest attempt (catch-up re-runs too)
            # done = a spot was occupied (the Daily Mission row); "keeping the current Glory spot" isn't (Kratos 2026-11-13: 150, unflagged)
            canyon = 'occupied' in text or 'occupied' in res.get('canyon', ('', ''))[1]
            # only what's missing, no MANUAL tag; the request counts as made when sent or NOT SENT on the cooldown (Nick 2026-11-20)
            sent = p['sent']; done = sent and canyon
            miss = [m for m, ok in (('request not made', sent), ('canyon NOT done', canyon)) if not ok]
            detail = res['canyon'][1] if 'canyon' in res else re.sub(r' \(on Tribe chat;[^)]*\)', '', text).split('; ', 1)[-1]   # the canyon half of the tribe line
            text = f'{", ".join(miss) or "canyon done"}; {re.sub(r"MANUAL ", "", detail)}'
            tag = 'OK'
        if n == 'sanctuary':
            lost = re.search(r'floor (\d+) LOST', text)
            text = f'floors {10 if tag == "OK" else int(lost[1]) - 1 if lost else "?"}/10; {text}'
        if n == 'trials' and (short := [f'{k} {d}/{t}' for k, (d, t) in p['dungeons'].items() if d < t]):
            done = False; text = f'short: {", ".join(short)}; {text}'
        if any(int(a) < int(b) for a, b in re.findall(r'forge (\d+)/(\d+)', text)) and 'crystals' not in text: done = False   # out of crystals = all it could
        if n == 'grocery': text = re.sub(r',? ?coins: .*$', '', text)
        text = re.sub(r' \((screenshot |on Tribe chat;)[^)]*\)', '', re.sub(r'^(SKIP|MANUAL) ', '', text))[:240]
        rows.append((done, f'{n}: {"skipped, " if tag == "SKIP" else tag + " " if tag in ("FAIL", "MANUAL") else ""}{text}'))
    return rows


def render(acct, day, p):
    res, rows_ = p['res'], rows(p, day)
    todo, done = [t for d, t in rows_ if not d], [t for d, t in rows_ if d]
    weekday = datetime.date.fromisoformat(day).strftime('%a')
    return '\n'.join([f'# {acct} - dailies {day} ({weekday})', '',
                      '## Grocery coins', ''] + coin_table(coins(res.get('grocery', ('', ''))[1])) + ['',
                      f'{len(done)}/{len(rows_)} done. Runs: {", ".join(p["runs"])}. Source: `logs/{day}/{acct}.log`.', '',
                      f'## Not done ({len(todo)})', ''] + [f'- [ ] {t}' for t in todo]
                     + ['', f'## Done ({len(done)})', ''] + [f'- [x] {t}' for t in done]) + '\n'


EMOJI = {'running': '🏃', 'cancelled': '⛔', 'finished': '✅'}   # run status (Nick 2026-11-20)


def running(acct):
    """daily.py holds /tmp/miniheroes-state/<acct>.lock while it runs."""
    try:
        with open(f'/tmp/miniheroes-state/{acct}.lock', 'a') as f: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: return True
    except OSError: pass
    return False


def status(acct, p):
    """running / finished (its last run printed LEFT FOR HELPER) / cancelled (stopped before its end: killed, crashed)."""
    return 'running' if running(acct) else 'finished' if p['ended'] else 'cancelled'


def catchup_undone(p):
    """Catch-up steps whose latest result is FAIL / MANUAL (steps never run aren't listed: each account's list differs)."""
    return [f'{n}: {tag} ' + re.sub(r' \((screenshot |on Tribe chat;)[^)]*\)', '', re.sub(r'^(MANUAL) ', '', t)).split(';')[0][:160]
            for n, (tag, t) in p['res'].items() if tag in ('FAIL', 'MANUAL')]


def catchup_section(caccts, state=status):
    """'## Catch-up' block: run status + open steps per account that ran a catch-up this game day."""
    if not caccts: return []
    st = {a: state(a, p) for a, p in caccts}
    undone = sorted([(a, u) for a, p in caccts if (u := catchup_undone(p))], key=lambda x: -len(x[1]))
    out = ['', f'## Catch-up - undone ({len(undone)} of {len(caccts)} accounts)', '']
    out += [l for a, u in undone for l in [f'- {EMOJI[st[a]]} **{a}**'] + [f'  - {t}' for t in u]] or ['Nothing undone.']
    clean = [f'{EMOJI[st[a]]} **{a}**' for a, _ in caccts if a not in dict(undone)]
    if clean: out += ['', f'Nothing undone: {", ".join(clean)}']
    return out


def highlights(day, accts, state=status, caccts=()):
    """_highlights.md: run status per account (Nick 2026-11-20), each account's open boxes (up to the first ';'), then
    the coins above HIGH. accts = [(acct, p)]."""
    weekday = datetime.date.fromisoformat(day).strftime('%a')
    undone = [(a, [t.split(';')[0] for d, t in rows(p, day) if not d]) for a, p in accts]
    undone = sorted([(a, ts) for a, ts in undone if ts], key=lambda u: -len(u[1]))   # most issues first (Nick 2026-11-19)
    rich = [(a, outstanding(coins(p['res'].get('grocery', ('', ''))[1]))) for a, p in accts]
    rich = [(a, o) for a, o in rich if o]
    shops = [t for t in SHOP_TABS if any(t in o for _, o in rich)]
    st = {a: state(a, p) for a, p in accts}     # emoji beside each name (Nick 2026-11-20)
    who = lambda a: f'{EMOJI[st[a]]} **{a}**'
    out = [f'# Highlights - {day} ({weekday})', '', ' · '.join(f'{e} {k}' for k, e in EMOJI.items()), '',
           f'## Dailies - undone ({len(undone)} of {len(accts)} accounts)', '']
    mythic = [f'**{a}** x{p["mythic"]}' for a, p in accts if p['mythic']]   # 7777 daily claim drew a Mythic hero (Nick 2026-11-22)
    if mythic: out[4:4] = ['## 7777 Mythic hero (20 fragments)', '', ', '.join(mythic), '']
    if accts:
        out += [l for a, ts in undone for l in [f'- {who(a)}'] + [f'  - {t}' for t in ts]] or ['Nothing undone.']
        clean = [who(a) for a, _ in accts if a not in dict(undone)]
        if clean: out += ['', f'Nothing undone: {", ".join(clean)}']
    else: out += ['No dailies run yet.']
    out += catchup_section(caccts, state)
    out += ['', '## Outstanding coins', '', 'Above ' + ', '.join(f'{t} {v // 1000}k' for t, v in HIGH.items()) + '.', '']
    out += table(['Account'] + [t.capitalize() for t in shops], [[a] + [f'{o[t]:,}' if t in o else '' for t in shops] for a, o in rich],
                 [False] + [True] * len(shops)) if rich else ['None.']
    return '\n'.join(out) + '\n'


def day_accts(day):
    d = f'{ROOT}/logs/{day}'
    return sorted(f[:-4] for f in os.listdir(d) if f.endswith('.log')) if os.path.isdir(d) else []


def write(day, acct):
    log = f'{ROOT}/logs/{day}/{acct}.log'
    if not os.path.exists(log): return None
    p = parse(open(log))
    if not p['runs']: return None                        # no dailies that game day (catch-up only)
    out = f'{ROOT}/checklists/{day}/{acct}.md'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(render(acct, day, p))
    return out


def test():
    global running; running = lambda a: False   # live run locks (a catch-up running) made the status asserts fail
    log = ['12:18:24 === 2026-11-11 12:18:24 daily.py kong (serial 1)',
           '12:19:00 OK pet_arena (25s): Auto Deploying: 1 sprites, Random Selection',
           '12:20:00 FAIL fishing (75s): waited 8s (screenshot /tmp/x.png)', '12:21:00 OK fishing (40s): auto started',
           '12:22:00 OK shop (10s): claimed [\'Free Benefits\']', '12:23:00     gem_mine: 4/5 done today (4 this run, paid [80, 160])',
           '12:23:01     moonlight_temple: 3/3 done today (3 this run, paid [80])', '12:23:02 OK trials (99s): gem_mine: 4/5 done today',
           '12:24:00 OK sanctuary (15s): swept', '12:25:00 OK divine (60s): pickaxes 0, forge 4/7',
           '12:26:00 OK grocery (90s): done; sanctuary 12 bought for 10000 (balance 13251), ruins 1 skipped: 3000 > balance 806',
           '12:30:00 MANUAL tribe (143s): MANUAL tribe done, request NOT SENT (cooldown 00:12:13: sent < 6 h ago); MANUAL no empty platform', '12:31:00 FAIL home after gate: lost the main screen; stop',
           '12:35:00 MANUAL events (60s): MANUAL 7777 daily; red dots left: [\'weekly_event\']',
           '12:40:00 OK daily_mission (68s): [\'daily chests [40, 80, 120]\']',
           '20:00:00 === 2026-11-11 20:00:00 daily.py kong --catch-up (serial 1)', '20:01:00 OK arena (9s): from catch-up',
           '20:05:00     pet deployments 116 (yesterday 80, +36 today)',
           '20:53:20 === 2026-11-11 20:53:20 daily.py kong --catch-up canyon (serial 1)', '20:54:00 OK canyon (60s): occupied',
           '21:00:00 === 2026-11-11 21:00:00 daily.py kong shop daily_mission (serial 1)', '21:00:01 OK shop (5s): claimed nothing',
           '21:01:00 OK daily_mission (27s): [\'daily chests [160]\']']
    p = parse(log)
    assert p['runs'] == ['12:18 full', '20:53 canyon (catch-up)', '21:00 shop daily_mission'], p['runs']
    assert p['res']['shop'][1].startswith('claimed [') and 'arena' not in p['res'] and p['pet'] == (116, 80, 36), p
    md = render('kong', '2026-11-11', p)
    top, bottom = md.split('## Done')
    assert '| Sanctuary | Ruins |' in top and '|     3,251 |   806 |' in top, md
    assert coin_table({'sanctuary': 10001, 'ruins': 600, 'tundra': 12500})[2] == '| **10,001** |   600 | **12,500** |'
    assert coins('done, coins: sanctuary 3251 / tribe ? / ruins 806') == {'sanctuary': 3251, 'ruins': 806}
    for open_ in ('pet_arena: deployments 116/120 (+36 today)', 'trials: short: gem_mine 4/5', 'divine:',
                  'events: MANUAL', 'arena: not run'):
        assert f'- [ ] {open_}' in top, (open_, md)
    for ok in ('**Daily Mission 160 chest**', 'sanctuary: floors 10/10; swept', 'fishing: auto started', 'tribe: canyon done;'):
        assert f'- [x] {ok}' in bottom, (ok, md)
    assert 'home' not in md and '- [ ] weekly:' not in md, md   # Wed: no weekly row
    assert '- [ ] weekly: not run' in render('kong', '2026-11-15', p)   # Sunday: still listed
    assert parse(['2026-11-26 15:38:50 [coord] gambler: daily chests [40, 80, 120, 160] ticked on screen'])['chests'] == {40, 80, 120, 160}
    h = highlights('2026-11-11', [('kong', p), ('tiger', parse(log[:1] + ['12:26:00 OK grocery (9s): done, coins: sanctuary 900 / tribe 50000 / realm 50000 / tundra 22830']))])
    assert '- ⛔ **kong**\n  - pet_arena: deployments 116/120 (+36 today)\n' in h, h
    assert p['ended'] is False and parse(log[:2] + ['12:40:01 LEFT FOR HELPER: events'])['ended'] is True
    h2 = highlights('2026-11-11', [('kong', p), ('tiger', parse(log[:2] + ['12:40:01 LEFT FOR HELPER: ']))], state=lambda a, q: status(a, q) if a == 'tiger' else 'running')
    assert '- 🏃 **kong**\n' in h2 and '- ✅ **tiger**\n' in h2, h2
    assert '- ⛔ **kong**\n' in highlights('2026-11-11', [('kong', p)]), highlights('2026-11-11', [('kong', p)])
    assert '| tiger   | 22,830 |' in h and '| kong ' not in h, h
    h = highlights('2026-11-11', [('kong', p), ('z', parse(log[:1]))])
    assert h.index('**z**') < h.index('**kong**'), h   # most issues first
    q = parse(log[:1] + ['13:52:00     pet deployments 118 (yesterday 80, +38 today)',
                         '13:54:00     pet: deployed by hand (free attempt) x1, this round 1/4',
                         '13:58:00     pet deployments 118 (yesterday 80, +38 today)',
                         '13:59:00     pet: deployed by hand (free attempt) x1, this round 2/4', '13:59:30 OK pet_arena (9s): Auto Deploying: 1 sprites'])
    assert '- [x] pet_arena: deployments 118/120 (+38 today, +2 by hand since)' in render('knight2', '2026-11-11', q), render('knight2', '2026-11-11', q)
    q = parse(log[:1] + ['13:52:00     pet deployments 118 (yesterday 80, +38 today)', '13:54:00     pet: deployed by hand (free attempt) x1, this round 1/4',
                         '20:05:00     pet deployments 119 (yesterday 80, +39 today)', '20:05:30 OK pet_arena (9s): Auto Deploying: 1 sprites'])
    assert '- [ ] pet_arena: deployments 119/120 (+39 today)' in render('knight2', '2026-11-11', q)
    # dailies pet_count (Nick 2026-11-18): progress shown in the pet_arena row, no row of its own
    q = parse(log[:1] + ['12:00:30 OK pet_arena (9s): Auto Deploying: 4 sprites', '12:45:00     pet deployments 97 (yesterday 80, +17 today)',
                         '12:45:05 OK pet_count (15s): pet deployments 97/120 (+17 today, Auto Deploy running)'])
    r = render('knight2', '2026-11-11', q)
    assert '- [ ] pet_arena: deployments 97/120 (+17 today)' in r and 'pet_count' not in r, r
    q = parse(log[:1] + ['12:30:00 OK tribe (137s): tribe done, request sent (cooldown 05:59:59); keeping the current Glory spot: higher than any empty one (highest_free); rewards: points 37452, claimed x0'])
    assert '  - tribe: canyon NOT done\n' in highlights('2026-11-11', [('kratos', q)]), highlights('2026-11-11', [('kratos', q)])   # Kratos 2026-11-13
    dt = parse(log[:1] + ["12:40:00 MANUAL events (60s): MANUAL red dots left: ['banner Unlocks in 23h 10m', 'banner Dragon Temple']",
                          "12:41:00 MANUAL events (60s): MANUAL red dots left: ['banner Dragon Temple', 'banner 18h26m']"])
    assert dt['res']['events'] == ('OK', 'no red dot left'), dt['res']
    assert parse(log[:1] + ["12:40:00 MANUAL events (60s): MANUAL red dots left: ['banner 1d 15h', 'banner 18h23m']"])['res']['events'] == ('MANUAL', "MANUAL red dots left: ['banner 1d 15h']")
    assert parse(log[:1] + ["12:40:00 MANUAL events (60s): MANUAL red dots left: ['banner Dragon Temple']"])['res']['events'][0] == 'OK'
    q = parse(log[:1] + ['12:30:00 MANUAL tribe (90s): MANUAL tribe done, request NOT SENT (no cooldown timer after 2 taps); occupied x'])
    assert '  - tribe: request not made\n' in highlights('2026-11-11', [('q', q)]), highlights('2026-11-11', [('q', q)])
    h = highlights('2026-11-11', [('kong', p), ('tiger', parse(log[:1] + ['13:01:00     7777: MYTHIC hero (red, 20 fragments) x1 (7777_result.png)']))])
    assert '## 7777 Mythic hero (20 fragments)\n\n**tiger** x1\n' in h and '7777 Mythic' not in highlights('2026-11-11', [('kong', p)]), h
    c = parse(log, catchup=True)   # catch-up section (Nick 2026-11-27): only the --catch-up runs, latest result per step
    assert c['runs'] == ['20:00 full (catch-up)', '20:53 canyon (catch-up)'] and 'shop' not in c['res'], c
    c2 = parse(log[:13] + ['20:00:00 === 2026-11-11 20:00:00 daily.py kong --catch-up (serial 1)', '20:01:00 FAIL storm (9s): ad did not close',
                          '20:02:00 MANUAL canyon (5s): MANUAL no empty spot; x', '20:03:00 FAIL arena (5s): x', '20:04:00 OK arena (5s): tickets 0'], catchup=True)
    h = highlights('2026-11-11', [('kong', p)], caccts=[('kong', c2), ('tiger', c)])
    assert '## Catch-up - undone (1 of 2 accounts)\n\n- ⛔ **kong**\n  - storm: FAIL ad did not close\n  - canyon: MANUAL no empty spot\n' in h, h
    assert 'arena: FAIL' not in h.split('## Catch-up')[1] and 'Nothing undone: ⛔ **tiger**' in h, h
    assert 'No dailies run yet.' in highlights('2026-11-11', [], caccts=[('kong', c2)])
    print('ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']: test(); sys.exit()
    day = sys.argv[1] if len(sys.argv) > 1 else str(GAME_DAY)
    accts = sys.argv[2:] or day_accts(day)
    for a in accts:
        if p := write(day, a): print(f'checklist: {os.path.relpath(p, ROOT)}')
    logs = [(a, f'{ROOT}/logs/{day}/{a}.log') for a in day_accts(day)]
    accts = [(a, p) for a, log in logs if os.path.exists(log) and (p := parse(open(log)))['runs']]
    caccts = [(a, p) for a, log in logs if os.path.exists(log) and (p := parse(open(log), catchup=True))['runs']]
    if accts or caccts:
        os.makedirs(f'{ROOT}/checklists/{day}', exist_ok=True)
        open(f'{ROOT}/checklists/{day}/_highlights.md', 'w').write(highlights(day, accts, caccts=caccts))
