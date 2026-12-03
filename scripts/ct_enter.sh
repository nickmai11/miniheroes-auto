#!/bin/bash
# Crystal Throne: put each instance on the battlefield, all in parallel - ct_nav.py reads every screen on the way
# (main -> Tribe -> Crystal Throne card -> Enter; also from a popup, the full map, Poseidon & co).
# usage: scripts/ct_enter.sh <serial>...   prints "<serial> on-battlefield" or "<serial> FAIL <path>" (screen in /tmp/ctnav_<port>.png)
HERE="$(cd "$(dirname "$0")" && pwd)"
one() { local r; r=$(D=$1 python3 "$HERE/ct_nav.py" 2>&1 | tail -1); case "$r" in OK*) echo "$1 on-battlefield";; *) echo "$1 FAIL ${r:0:160}";; esac; }
for s in "$@"; do one "$s" & done; wait
